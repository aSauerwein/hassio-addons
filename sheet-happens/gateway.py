"""Expose only the app routes to Supervisor. Never forward HA credentials."""
import os
import re

from flask import Flask, Response, abort, request
import requests

server = os.getenv("SHEET_SERVER")
if server:
    app = Flask(__name__, static_folder=None)
    app.config["MAX_CONTENT_LENGTH"] = 30 * 1024**2

    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>", methods=["GET", "POST"])
    def proxy(path):
        headers = {}
        params = {}
        if request.method == "POST":
            if path not in ("scan", "print") or request.headers.get("X-Printer") != "1":
                abort(403)
            headers["X-Printer"] = "1"
            if path == "print":
                headers["Content-Type"] = "application/pdf"
            else:
                params["source"] = request.args.get("source", "Platen")
        elif path not in ("", "logo.png", "status", "history") and not re.fullmatch("history/[0-9a-f]{32}", path):
            abort(404)
        try:
            result = requests.request(request.method, f"{server}/{path}", params=params,
                                      data=request.get_data(), headers=headers,
                                      allow_redirects=False, timeout=(6, 510))
        except requests.RequestException:
            return "Sheet Happens server unavailable. Check the URL and network.", 502
        if 300 <= result.status_code < 400:
            return "Set server_url to the final URL without a redirect.", 502
        allowed = ("Content-Type", "Content-Disposition", "Cache-Control", "X-History-Error")
        return Response(result.content, status=result.status_code,
                        headers={k: result.headers[k] for k in allowed if k in result.headers})
else:
    from app import app


@app.before_request
def ingress_only():
    if request.remote_addr != "172.30.32.2":
        abort(403)
