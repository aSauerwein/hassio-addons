"""Read Supervisor options before dropping privileges and starting the app."""
import hashlib
import io
import ipaddress
import json
import os
from pathlib import Path
import platform
import tarfile
from urllib.parse import urlsplit
import urllib.request


def drivers():
    arch = {"x86_64": "x86_64", "aarch64": "arm64"}[platform.machine()]
    url = "https://www.openprinting.org/download/printdriver/auxfiles/HP/plugins/hplip-3.22.10-plugin.run"
    with urllib.request.urlopen(url, timeout=100) as response:
        payload = response.read(12000000)
    if hashlib.sha256(payload).hexdigest() != "bb9648ea0626a9b3cfa29e260348d5d617f328c55b66eda346384c04f4740b1f":
        raise SystemExit("Unexpected HP archive digest")
    root = Path("/tmp/hp")
    root.mkdir(exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(payload[-11479272:]), mode="r:gz") as archive:
        for lib in ("hbpl1", "bb_soapht"):
            (root / f"{lib}.so").write_bytes(archive.extractfile(f"./{lib}-{arch}.so").read())
        (root / "license.txt").write_bytes(archive.extractfile("./license.txt").read())
    (root / "hplip.state").write_text("[plugin]\ninstalled=1\neula=1\nversion=3.22.10\n")


def configure(options):
    mode = options["mode"]
    if mode == "server":
        url = options.get("server_url", "").strip().rstrip("/")
        parsed = urlsplit(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.query or parsed.fragment:
            raise SystemExit("Set server_url to the base URL of your Sheet Happens server.")
        os.environ["SHEET_SERVER"] = url
        return
    if mode not in ("generic", "hp_m127fn"):
        raise SystemExit("Unknown connection mode")
    os.environ["PRINTER_IP"] = str(ipaddress.IPv4Address(options.get("printer_ip", "")))
    if mode == "hp_m127fn":
        if options.get("accept_hp_license") is not True:
            raise SystemExit("Read HP's license and enable accept_hp_license to use the M127fn backend.")
        os.environ["HP_M127FN"] = "1"
    if options.get("scan_history"):
        path = Path("/data/history")
        path.mkdir(mode=0o700, exist_ok=True)
        os.chown(path, 65534, 65534)
        os.environ["SCAN_HISTORY_DIR"] = str(path)


if __name__ == "__main__":
    configure(json.loads(Path("/data/options.json").read_text()))
    os.setgroups([])
    os.setgid(65534)
    os.setuid(65534)
    if os.getenv("HP_M127FN"):
        drivers()
    os.execvp("gunicorn", ["gunicorn", "--bind=0.0.0.0:8080", "--workers=1",
                           "--threads=4", "--timeout=540", "gateway:app"])
