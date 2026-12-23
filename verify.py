"""Check a fresh status document on stdin."""
import json
import sys
import time
from datetime import datetime

s = json.load(sys.stdin)
assert s["name"] == "Bespin Nights" and s["simulated"] is True
assert s["engine"] == "Core3" and s["peakWindowHours"] == 24
assert type(s["online"]) is int and type(s["peak"]) is int
assert type(s["accounts"]) is int and s["characters"] == s["online"]
assert 0 <= s["accounts"] <= s["characters"] <= s["peak"] <= 116
assert type(s["peakAccounts"]) is int and s["accounts"] <= s["peakAccounts"] <= s["peak"]
assert -30 <= time.time() - datetime.fromisoformat(s["updated"]).timestamp() < 180
print("Verified simulated population and timestamp.")
