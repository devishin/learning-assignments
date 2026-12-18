"""Upload script to win3 and execute (local helper)."""
from __future__ import annotations

import sys
from pathlib import Path

import paramiko

ENV = Path(r"C:\Users\a.devishin\Cursor\secrets\vpn-servers.local.env")
ROOT = Path(__file__).resolve().parent


def main(argv: list[str]) -> int:
    script_name = argv[1]
    remote_path = f"/tmp/{Path(script_name).name}"
    body = (ROOT / script_name).read_text(encoding="utf-8")
    env = dict(
        line.strip().split("=", 1)
        for line in ENV.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#") and "=" in line
    )
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(
        env["TIMEWEB_WIN3_HOST"],
        username="root",
        password=env["TIMEWEB_WIN3_PASSWORD"],
        timeout=25,
    )
    sftp = c.open_sftp()
    with sftp.file(remote_path, "w") as f:
        f.write(body)
    sftp.chmod(remote_path, 0o755)
    sftp.close()
    _, stdout, stderr = c.exec_command(f"bash {remote_path}", timeout=300)
    out = (stdout.read() + stderr.read()).decode("utf-8", errors="replace")
    sys.stdout.write(out)
    c.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))