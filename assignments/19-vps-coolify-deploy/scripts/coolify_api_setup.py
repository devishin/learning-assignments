"""Configure Coolify app + GitHub webhook via API."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

BASE = "http://185.200.196.103:8000/api/v1"
PROJECT = "virfnhr0m01lt2lijos7uo6z"
SERVER = "4kyuuby8oouhbr54cbadfwsi"
ENV = "e4dqot2fxamsyh1dl2ec3xjw"
WEBHOOK_SECRET = "hw-github-webhook-2026"
REPO = "devishin/learning-assignments"


def api(method: str, path: str, body: dict | None = None) -> dict | list:
    token = os.environ.get("COOLIFY_TOKEN", "")
    if not token:
        raise SystemExit("COOLIFY_TOKEN required")
    url = f"{BASE}{path}"
    data = None
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
    }
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        err = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {path} -> {exc.code}: {err}") from exc


def main() -> int:
    print("proxy -> none")
    print(api("PATCH", f"/servers/{SERVER}/proxy", {"proxy_type": "none"}))

    apps = api("GET", "/applications")
    for a in apps if isinstance(apps, list) else []:
        if a.get("name") == "homework-flask":
            app_uuid = a["uuid"]
            print("existing app", app_uuid)
            break
    else:
        body = {
            "project_uuid": PROJECT,
            "server_uuid": SERVER,
            "environment_uuid": ENV,
            "name": "homework-flask",
            "git_repository": f"https://github.com/{REPO}",
            "git_branch": "main",
            "build_pack": "dockerfile",
            "base_directory": "/assignments/18-flask-docker",
            "dockerfile_location": "/Dockerfile",
            "ports_exposes": "5000",
            "ports_mappings": "15000:5000",
            "is_auto_deploy_enabled": True,
            "is_force_https_enabled": False,
            "instant_deploy": True,
            "manual_webhook_secret_github": WEBHOOK_SECRET,
        }
        created = api("POST", "/applications/public", body)
        app_uuid = created["uuid"]
        print("created", app_uuid)

    print("deploy", app_uuid)
    print(api("POST", f"/deploy?uuid={app_uuid}&force=true"))

    for i in range(40):
        time.sleep(15)
        try:
            r = urllib.request.urlopen("http://185.200.196.103:15000/info", timeout=10)
            info = json.loads(r.read().decode())
            print("info", info)
            if info.get("version") == "1.1":
                break
        except Exception as exc:
            print("wait", i, exc)

    webhook_url = f"{BASE.replace('/api/v1', '')}/webhooks/github/events"
    print("github_webhook_url", webhook_url)
    gh_cmd = [
        "gh",
        "api",
        f"repos/{REPO}/hooks",
        "-X",
        "POST",
        "-f",
        f"config[url]={webhook_url}",
        "-f",
        "config[content_type]=json",
        "-f",
        f"config[secret]={WEBHOOK_SECRET}",
        "-F",
        "events[]=push",
    ]
    try:
        out = subprocess.run(gh_cmd, capture_output=True, text=True, timeout=60, check=True)
        print("github hook", out.stdout[:500])
    except Exception as exc:
        print("github hook failed", exc)

    # test autodeploy: bump patch in comment only via empty commit? push已有的 1.1 should deploy
    print(api("POST", f"/deploy?uuid={app_uuid}&force=false"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())