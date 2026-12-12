"""Copy only app sources from a checksummed upstream commit at build time."""
import hashlib
import io
from pathlib import Path
import tarfile
import urllib.request

COMMIT = "e08b53abb66553228fcc8f1f242acadd4130edc0"
DIGEST = "41692bae2ec4f7bb9d329f08bddfb87196f2784142e4db801fcbade466745b22"
url = f"https://codeload.github.com/aSauerwein/sheet-happens/tar.gz/{COMMIT}"
with urllib.request.urlopen(url, timeout=90) as response:
    payload = response.read(5000000)
if hashlib.sha256(payload).hexdigest() != DIGEST:
    raise SystemExit("Unexpected Sheet Happens source archive")
with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
    for name in ("app.py", "hp.py", "history.py", "index.html", "requirements.txt",
                 "probe/check.py", "docs/sheet-happens.png"):
        target = Path(name)
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(archive.extractfile(f"sheet-happens-{COMMIT}/{name}").read())
