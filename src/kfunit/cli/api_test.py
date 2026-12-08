import argparse
import json
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "http://127.0.0.1:5000"


def _request(base_url: str, method: str, path: str, body: dict | None = None) -> None:
    url = f"{base_url}{path}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")

    try:
        with urllib.request.urlopen(req) as resp:
            status = resp.status
            payload = resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        status = e.code
        payload = e.read().decode("utf-8")

    print(f"{method} {url} -> {status}")
    try:
        print(json.dumps(json.loads(payload), indent=2, ensure_ascii=False))
    except json.JSONDecodeError:
        print(payload)


def main():
    parser = argparse.ArgumentParser(description="Exercise the KF unit HTTP API for testing/debugging.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help=f"Base URL of the Flask server (default: {DEFAULT_BASE_URL}).")

    subparsers = parser.add_subparsers(dest="command", required=True, help="Endpoint to call.")

    subparsers.add_parser("mola-down", help="POST /api/mola/down")
    subparsers.add_parser("mola-up", help="POST /api/mola/up")
    subparsers.add_parser("mola-home", help="POST /api/mola/home")
    subparsers.add_parser("mola-zshake", help="POST /api/mola/zshake")

    cli_parser = subparsers.add_parser("cli", help="POST /api/cli")
    cli_parser.add_argument("args", nargs="+", help="Arguments to forward to the kfunit CLI.")

    subparsers.add_parser("devices", help="GET /api/ctx/devices")
    subparsers.add_parser("cook-page", help="GET /api/ctx/cook-page")

    get_parser = subparsers.add_parser("get", help="POST /api/ctx/get")
    get_parser.add_argument("path", help="Dotted attribute path, e.g. cook_page.progress")

    set_parser = subparsers.add_parser("set", help="POST /api/ctx/set")
    set_parser.add_argument("path", help="Dotted attribute path, e.g. cook_page.progress")
    set_parser.add_argument("value", help="New value (parsed as JSON if possible, else kept as string).")

    ns = parser.parse_args()

    if ns.command == "mola-down":
        _request(ns.base_url, "POST", "/api/mola/down")
    elif ns.command == "mola-up":
        _request(ns.base_url, "POST", "/api/mola/up")
    elif ns.command == "mola-home":
        _request(ns.base_url, "POST", "/api/mola/home")
    elif ns.command == "mola-zshake":
        _request(ns.base_url, "POST", "/api/mola/zshake")
    elif ns.command == "cli":
        _request(ns.base_url, "POST", "/api/cli", {"args": ns.args})
    elif ns.command == "devices":
        _request(ns.base_url, "GET", "/api/ctx/devices")
    elif ns.command == "cook-page":
        _request(ns.base_url, "GET", "/api/ctx/cook-page")
    elif ns.command == "get":
        _request(ns.base_url, "POST", "/api/ctx/get", {"path": ns.path})
    elif ns.command == "set":
        try:
            value = json.loads(ns.value)
        except json.JSONDecodeError:
            value = ns.value
        _request(ns.base_url, "POST", "/api/ctx/set", {"path": ns.path, "value": value})


if __name__ == "__main__":
    main()
