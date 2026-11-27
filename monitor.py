import errno
import ipaddress
import msvcrt
import os
import re
import socket
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from database import DB_PATH, init_db, insert_ping_log
from diagnostics import ERROR, NO_REPLY, OK, SEND_FAILED, classify_sample
from web_probes import WEB_TARGETS, check_https, check_portal

ROUTER_IP = os.environ.get("WIFI_LOG_ROUTER", "172.16.10.1")
INTERNET_TARGET = "1.1.1.1"
BACKUP_TARGET = "8.8.8.8"
INTERVAL_DETIK = 5
PING_TIMEOUT_MS = 1200
RTT_PATTERN = re.compile(r"(?:time|waktu)\s*([=<])\s*(\d+)\s*ms", re.I)
ROUTE_PATTERN = re.compile(
    r"^[ \t]*(\d+(?:\.\d+){3})[ \t]+(\d+(?:\.\d+){3})[ \t]+"
    r"(\S+)[ \t]+(\d+(?:\.\d+){3})[ \t]+(\d+)[ \t]*$", re.M,
)
NO_ROUTE = {errno.ENETDOWN, errno.ENETUNREACH, errno.EHOSTUNREACH, 10050, 10051, 10065}


def command_output(arguments, timeout):
    return subprocess.run(
        arguments, capture_output=True, text=True, errors="replace",
        timeout=timeout, creationflags=subprocess.CREATE_NO_WINDOW,
    )


def check_route():
    try:
        result = command_output(["route", "print", "-4"], timeout=2)
    except (OSError, subprocess.TimeoutExpired):
        return ERROR
    if result.returncode != 0:
        return ERROR

    return interpret_routes(result.stdout)


def interpret_routes(output):
    routes = [
        (ipaddress.IPv4Network((destination, mask), strict=False), gateway, interface, int(metric))
        for destination, mask, gateway, interface, metric in ROUTE_PATTERN.findall(output)
    ]
    if not routes:
        return ERROR
    kos_route_present = any(gateway == ROUTER_IP for _, gateway, _, _ in routes)
    ip_targets = (INTERNET_TARGET, BACKUP_TARGET)
    for target in ip_targets:
        address = ipaddress.IPv4Address(target)
        matching = [(net.prefixlen, -metric, gateway, interface)
                    for net, gateway, interface, metric in routes if address in net]
        if not matching:
            return "NO_NETWORK"
        best = max(matching)
        gateways = {(gateway, interface) for prefix, metric, gateway, interface in matching
                    if (prefix, metric) == best[:2]}
        if len(gateways) != 1:
            return ERROR
        if best[2] != ROUTER_IP:
            return "ALTERNATE_ROUTE" if kos_route_present else "OTHER_NETWORK"
    return OK


def ping_host(host):
    try:
        result = command_output(
            ["ping", "-4", "-n", "1", "-w", str(PING_TIMEOUT_MS), host], timeout=2.5
        )
    except (OSError, subprocess.TimeoutExpired):
        return ERROR, None

    output = result.stdout.lower()
    reply = next((line for line in output.splitlines() if "ttl=" in line), None)
    if reply:
        match = RTT_PATTERN.search(reply)
        if not match:
            return OK, None
        # Windows melaporkan waktu di bawah 1 ms sebagai '<1ms'.
        return OK, 0.5 if match[1] == "<" else float(match[2])
    if any(term in output for term in (
        "general failure", "transmit failed", "destination host unreachable",
        "destination net unreachable", "host tujuan tidak dapat dijangkau",
    )):
        return SEND_FAILED, None
    if "request timed out" in output or "permintaan habis" in output:
        return NO_REPLY, None
    return ERROR, None


def probe_tcp():
    try:
        with socket.create_connection((INTERNET_TARGET, 443), timeout=1.2):
            return OK
    except (TimeoutError, ConnectionRefusedError):
        return NO_REPLY
    except OSError as exc:
        if exc.errno in NO_ROUTE or getattr(exc, "winerror", None) in NO_ROUTE:
            return SEND_FAILED
        return ERROR


def measure(pool):
    route = check_route()
    if route in {"NO_NETWORK", ERROR}:
        return {"status": classify_sample(route, None, None, None, None, None, None, None),
                "route_result": route, "router_ping": None, "internet_ping": None}

    router = pool.submit(ping_host, ROUTER_IP) if route != "OTHER_NETWORK" else None
    pings = [pool.submit(ping_host, target) for target in (INTERNET_TARGET, BACKUP_TARGET)]
    tcp = pool.submit(probe_tcp)
    portal = pool.submit(check_portal)
    web_checks = [pool.submit(check_https, host, path) for host, path in WEB_TARGETS]
    router_result, router_rtt = router.result() if router else (None, None)
    (primary_result, primary_rtt), (backup_result, backup_rtt) = [
        job.result() for job in pings
    ]
    tcp_result = tcp.result()
    portal_result = portal.result()
    web_a, web_b = (job.result() for job in web_checks)

    return {
        "status": classify_sample(route, router_result, primary_result, backup_result,
                                  tcp_result, portal_result, web_a, web_b),
        "route_result": route,
        "router_result": router_result,
        "router_ping": router_rtt,
        "internet_result": primary_result,
        "internet_ping": primary_rtt,
        "backup_result": backup_result,
        "backup_ping": backup_rtt,
        "tcp_result": tcp_result,
        "portal_result": portal_result,
        "web_a_result": web_a,
        "web_b_result": web_b,
    }


def main(keep_running=lambda: True):
    init_db()
    lock_path = Path(DB_PATH).with_suffix(".lock")
    with lock_path.open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            print("Pemantau sudah berjalan untuk database ini.")
            return
        with ThreadPoolExecutor(max_workers=7) as pool:
            try:
                while keep_running():
                    next_start = time.monotonic() + INTERVAL_DETIK
                    sampled_at = datetime.now().isoformat(sep=" ", timespec="seconds")
                    sample = measure(pool)
                    insert_ping_log(timestamp=sampled_at, **sample)
                    print(f"[{sampled_at}] {sample['status']}", flush=True)
                    time.sleep(max(0, next_start - time.monotonic()))
            except KeyboardInterrupt:
                print("\nPemantauan dihentikan. Data tersimpan.")


if __name__ == "__main__":
    main()
