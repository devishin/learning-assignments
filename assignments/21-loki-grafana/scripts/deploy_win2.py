"""Upload assignment stack to win2 and docker compose up (local helper)."""
from __future__ import annotations

import io
import sys
import tarfile
from pathlib import Path

import paramiko
import socks

ROOT = Path(__file__).resolve().parents[1]
ENV = Path(r"C:\Users\a.devishin\Cursor\secrets\vpn-servers.local.env")
REMOTE_DIR = "/home/admin5/loki-grafana-hw"
GRAFANA_PASSWORD = "LearningLoki2026!"


def load_env() -> dict[str, str]:
    return dict(
        line.strip().split("=", 1)
        for line in ENV.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#") and "=" in line
    )


def connect_win2(env: dict[str, str]) -> paramiko.SSHClient:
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
    return c


def make_tarball() -> bytes:
    buf = io.BytesIO()
    skip = {"scripts", ".env"}
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for path in ROOT.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(ROOT)
            if rel.parts and rel.parts[0] in skip:
                continue
            if rel.name.startswith(".env"):
                continue
            tar.add(path, arcname=str(rel).replace("\\", "/"))
    return buf.getvalue()


def run(c: paramiko.SSHClient, cmd: str, timeout: int = 900) -> str:
    _, stdout, stderr = c.exec_command(cmd, timeout=timeout)
    out = (stdout.read() + stderr.read()).decode("utf-8", errors="replace")
    print(out, end="")
    return out


def sudo_run(c: paramiko.SSHClient, cmd: str, password: str, timeout: int = 900) -> str:
    wrapped = f"sudo -S -p '' bash -lc {repr(cmd)}"
    stdin, stdout, stderr = c.exec_command(wrapped, timeout=timeout, get_pty=True)
    stdin.write(password + "\n")
    stdin.flush()
    stdin.channel.shutdown_write()
    out = (stdout.read() + stderr.read()).decode("utf-8", errors="replace")
    print(out, end="")
    return out


def main() -> int:
    env = load_env()
    c = connect_win2(env)
    data = make_tarball()
    run(c, f"mkdir -p {REMOTE_DIR}")
    sftp = c.open_sftp()
    remote_tar = f"{REMOTE_DIR}/bundle.tar.gz"
    with sftp.file(remote_tar, "wb") as f:
        f.write(data)
    sftp.close()

    run(
        c,
        f"cd {REMOTE_DIR} && tar -xzf bundle.tar.gz && rm -f bundle.tar.gz",
    )
    pw = env["TIMEWEB_WIN2_PASSWORD"]
    sudo_run(
        c,
        f"cd {REMOTE_DIR} && "
        f"printf 'GRAFANA_ADMIN_PASSWORD={GRAFANA_PASSWORD}\\n' > .env && "
        "docker compose down 2>/dev/null; "
        "docker compose up -d --build",
        pw,
        timeout=1200,
    )
    sudo_run(c, f"cd {REMOTE_DIR} && docker compose ps", pw)
    run(c, "ss -lnt | grep ':3000' || true")
    c.close()
    host = env["TIMEWEB_WIN2_HOST"]
    print(f"\n--- Grafana: http://{host}:3000  admin / {GRAFANA_PASSWORD} ---")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())