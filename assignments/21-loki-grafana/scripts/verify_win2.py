"""Quick remote checks: Loki labels + log-generator logs."""
from __future__ import annotations

import sys
from pathlib import Path

import paramiko
import socks

ENV = Path(r"C:\Users\a.devishin\Cursor\secrets\vpn-servers.local.env")
REMOTE_DIR = "/home/admin5/loki-grafana-hw"


def main() -> int:
    env = dict(
        line.strip().split("=", 1)
        for line in ENV.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#") and "=" in line
    )
    host = env["TIMEWEB_WIN2_HOST"]
    sock = socks.socksocket()
    sock.set_proxy(socks.SOCKS5, "127.0.0.1", 10808)
    sock.settimeout(30)
    sock.connect((host, 22))
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(
        host,
        username=env["TIMEWEB_WIN2_USER"],
        password=env["TIMEWEB_WIN2_PASSWORD"],
        sock=sock,
        timeout=30,
        allow_agent=False,
        look_for_keys=False,
    )
    pw = env["TIMEWEB_WIN2_PASSWORD"]
    cmd = (
        f"cd {REMOTE_DIR} && "
        "curl -s http://127.0.0.1:3100/loki/api/v1/labels && echo && "
        "docker compose logs --tail=3 log-generator"
    )
    wrapped = f"sudo -S -p '' bash -lc {repr(cmd)}"
    stdin, stdout, stderr = c.exec_command(wrapped, timeout=60, get_pty=True)
    stdin.write(pw + "\n")
    stdin.flush()
    stdin.channel.shutdown_write()
    sys.stdout.write((stdout.read() + stderr.read()).decode("utf-8", errors="replace"))
    c.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())