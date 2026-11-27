"""Buka dashboard lokal dan jalankan pengukuran sampai terminal ditutup."""
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener

from monitor import main as monitor

ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
PORT = 8501
URL = f"http://{HOST}:{PORT}"


def wait_until_ready(server):
    opener = build_opener(ProxyHandler({}))
    deadline = time.monotonic() + 25
    while time.monotonic() < deadline and server.poll() is None:
        try:
            with opener.open(URL + "/_stcore/health", timeout=1) as response:
                if response.read(16) == b"ok":
                    return True
        except (URLError, OSError):
            time.sleep(0.3)
    return False


def main():
    with socket.socket() as sock:
        try:
            sock.bind((HOST, PORT))
        except OSError:
            print(f"Port {PORT} sedang dipakai. Tutup dashboard sebelumnya lalu coba lagi.")
            return 1

    server = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", str(ROOT / "app.py"),
         "--server.address", HOST, "--server.port", str(PORT),
         "--server.headless", "true", "--browser.gatherUsageStats", "false"],
        cwd=ROOT,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
    )
    try:
        if not wait_until_ready(server):
            print("Dashboard belum siap. Periksa pesan Streamlit di terminal.")
            return 1
        print(f"Buka dashboard di {URL}. Biarkan terminal terbuka saat memantau.")
        webbrowser.open(URL)
        monitor(keep_running=lambda: server.poll() is None)
        return 0 if server.poll() is None else 1
    except KeyboardInterrupt:
        return 0
    finally:
        if server.poll() is None:
            server.terminate()
            server.wait(timeout=5)


if __name__ == "__main__":
    sys.exit(main())
