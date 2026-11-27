"""Pengujian HTTP dan HTTPS melalui resolver jaringan laptop (IPv4)."""
import http.client
import socket
import ssl
import subprocess
import sys

DNS_TIMEOUT = 1.4
HTTP_TIMEOUT = 1.2
PORTAL_HOST = "www.msftconnecttest.com"
PORTAL_PATH = "/connecttest.txt"
PORTAL_BODY = b"Microsoft Connect Test"
WEB_TARGETS = (
    ("www.gstatic.com", "/generate_204"),
    ("one.one.one.one", "/cdn-cgi/trace"),
)
TLS_CONTEXT = ssl.create_default_context()


def resolve_ipv4(host):
    # Pakai resolver Windows yang juga digunakan aplikasi biasa. Proses terpisah
    # memberi batas waktu tanpa menahan siklus saat resolver macet.
    code = "import socket, sys; print(socket.gethostbyname(sys.argv[1]))"
    try:
        result = subprocess.run(
            [sys.executable, "-c", code, host], capture_output=True, text=True,
            timeout=DNS_TIMEOUT, creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except subprocess.TimeoutExpired:
        return "DNS_FAILED", None
    except OSError:
        return "PROBE_ERROR", None
    if result.returncode == 0:
        return "OK", result.stdout.strip()
    if "socket.gaierror" in result.stderr:
        return "DNS_FAILED", None
    return "PROBE_ERROR", None


def request_probe(host, path, *, secure):
    status, address = resolve_ipv4(host)
    if status != "OK":
        return status, None

    port = 443 if secure else 80
    try:
        with socket.create_connection((address, port), timeout=HTTP_TIMEOUT) as sock:
            if secure:
                with TLS_CONTEXT.wrap_socket(sock, server_hostname=host) as tls:
                    return read_response(tls, host, path)
            return read_response(sock, host, path)
    except ssl.SSLError:
        return "TLS_FAILED", None
    except (OSError, http.client.HTTPException):
        return "WEB_FAILED", None


def read_response(sock, host, path):
    connection = http.client.HTTPConnection(host)
    connection.sock = sock
    try:
        connection.request("GET", path, headers={"Connection": "close"})
        with connection.getresponse() as response:
            return response.status, response.read(512)
    finally:
        connection.close()


def check_portal():
    status, body = request_probe(PORTAL_HOST, PORTAL_PATH, secure=False)
    if status == 200 and body.strip() == PORTAL_BODY:
        return "OK"
    if status == 511 or status in (301, 302, 303, 307, 308):
        return "HTTP_REDIRECT"
    if status == 200:
        return "HTTP_ALTERED"
    return f"HTTP_{status}" if isinstance(status, int) else status


def check_https(host, path):
    status, body = request_probe(host, path, secure=True)
    if path == "/generate_204" and status == 204:
        return "OK"
    if path == "/cdn-cgi/trace" and status == 200 and b"\nip=" in body:
        return "OK"
    return f"HTTP_{status}" if isinstance(status, int) else status
