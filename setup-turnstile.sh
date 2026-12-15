#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 - <<'PY'
from getpass import getpass
from pathlib import Path
import os
import re
import tempfile

path = Path(".env")
lines = path.read_text().splitlines() if path.exists() else []
secret = getpass("Cloudflare Turnstile Secret Key (skryté): ").strip()
if not re.fullmatch(r"[a-zA-Z0-9_-]{20,128}", secret) or secret == "0x4AAAAAAGwqVG8ZYTD7AP8v":
    raise SystemExit("Skontrolujte Secret Key. Súbor .env ostal bez zmeny.")
lines = [line for line in lines if not line.startswith("TURNSTILE_SECRET_KEY=")]
lines.append("TURNSTILE_SECRET_KEY=" + secret)
with tempfile.NamedTemporaryFile(mode="w", dir=".", prefix=".env.", delete=False) as tmp:
    tmp.write("\n".join(lines) + "\n")
os.replace(tmp.name, path)
PY
sudo docker compose up -d --build --wait audio-studio
sudo docker compose exec -T audio-studio python test_api.py --live
