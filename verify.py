"""Check a fresh status document on stdin. Usage: verify.py [server-id]"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

servers = json.loads(Path(__file__).with_name("servers.json").read_text(encoding="utf-8"))
want = servers[sys.argv[1] if len(sys.argv) > 1 else "bespin-nights"]
s = json.load(sys.stdin)
assert s["name"] == want["name"] and s["simulated"] is True
assert s["engine"] == want["engine"] and s["era"] == want["era"] and s["peakWindowHours"] == 24
assert type(s["online"]) is int and type(s["peak"]) is int
assert type(s["accounts"]) is int and s["characters"] == s["online"]
assert 0 <= s["accounts"] <= s["characters"] <= s["peak"] <= want["mean"] + want["swing"] + want["wobble"]
assert type(s["peakAccounts"]) is int and s["accounts"] <= s["peakAccounts"] <= s["peak"]
assert -30 <= time.time() - datetime.fromisoformat(s["updated"]).timestamp() < 180
print("Verified simulated population and timestamp:", s["name"])
