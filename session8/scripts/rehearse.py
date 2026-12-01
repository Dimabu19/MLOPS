"""Locally serve and smoke v1, v2, then v1 again on a loopback-only socket."""
import argparse
import fcntl
import os
import socket
import subprocess
import sys
from collections import deque
from pathlib import Path
from threading import Thread
from time import monotonic, sleep
from urllib.error import URLError
from urllib.request import urlopen

SESSION = Path(__file__).resolve().parents[1]


def run_release(version, port):
    subprocess.run([sys.executable, str(SESSION / "scripts/approve.py"), version], check=True)
    base = f"http://127.0.0.1:{port}"
    cmd = [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1",
           "--port", str(port), "--no-access-log"]
    proc = subprocess.Popen(cmd, cwd=SESSION / "app", stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    recent = deque(maxlen=20)
    reader = Thread(target=recent.extend, args=(proc.stdout,), daemon=True)
    reader.start()
    try:
        deadline = monotonic() + 30
        while proc.poll() is None and monotonic() < deadline:
            try:
                with urlopen(base + "/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except (URLError, TimeoutError):
                sleep(.15)
        else:
            raise RuntimeError("Local API failed to become healthy.\n" + "".join(recent))
        subprocess.run([sys.executable, str(SESSION / "scripts/smoke.py"),
                        base, "--version", version], check=True)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        reader.join(timeout=2)
        proc.stdout.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=18080)
    args = parser.parse_args()
    # Fail before changing the selected bundle if the rehearsal port is in use.
    with socket.socket() as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        probe.bind(("127.0.0.1", args.port))
    # Share the same classroom-checkout lock as the Docker build script.
    lock = os.open(SESSION / "app", os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        for name in ("v1", "v2", "v1"):
            print(f"Serving {name} over local HTTP", flush=True)
            run_release(name, args.port)
    finally:
        os.close(lock)
    print("Verified v1 → v2 → v1. The selected local bundle is v1.")


if __name__ == "__main__":
    main()
