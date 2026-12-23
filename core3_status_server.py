#!/usr/bin/env python3
"""Stand-in for a Core3 (SWGEmu) status server, for testing the r/swg
population tracker and the SWG Unified Launchpad. It is not a game server.

Every TCP connection gets status XML in Core3's format, then the server hangs
up, which is what the tracker and the launcher read from a real Core3 server.
Player counts follow a sample daily curve.

    python core3_status_server.py                    # listen on 0.0.0.0:44455
    python core3_status_server.py --json status.json # also rewrite a status.json every minute
    python core3_status_server.py --once             # print one status document and exit

Standard library only; Python 3.9+.
"""
import argparse
import json
import math
import os
import socketserver
import threading
import time
from datetime import datetime, timezone

NAME = "Bespin Nights"
CAP = 3000
ACCOUNTS = 1420  # sample total of registered accounts
STARTED = time.time()


def population(now):
    """Sample curve: about 20 players at 10:00 UTC, about 110 at 02:00 UTC
    (US evening), plus a small deterministic wobble."""
    hour = (now / 3600) % 24
    base = 65 + 45 * math.cos((hour - 2) / 24 * 2 * math.pi)
    return max(0, round(base + 6 * math.sin(now / 420)))


def accounts(characters):
    """Sample ratio: some players have a second character online."""
    return round(characters * 0.6)


def peak_since_start(now):
    # ponytail: rescans the curve once a minute since start; a week is about
    # 10,000 evaluations per request. Keep a running max if it ever matters.
    return max(population(t) for t in range(int(STARTED), int(now) + 1, 60))


def status(now=None):
    now = time.time() if now is None else now
    return {"name": NAME, "online": population(now), "accounts": accounts(population(now)), "peak": peak_since_start(now),
            "cap": CAP, "uptime": int(now - STARTED),
            "updated": datetime.fromtimestamp(now, timezone.utc).isoformat(timespec="seconds")}


def status_doc(s):
    """What an owner's status.json should carry; the port only has characters."""
    return {"name": s["name"], "online": s["online"], "accounts": s["accounts"],
            "characters": s["online"], "peak": s["peak"], "engine": "Core3", "era": "Pre-CU",
            "simulated": True, "updated": s["updated"]}


def status_xml(s):
    return (
        '<?xml version="1.0" encoding="ISO-8859-1"?>\n'
        "<zoneServer>\n"
        f"<name>{s['name']}</name>\n"
        "<status>up</status>\n"
        "<users>\n"
        f"<connected>{s['online']}</connected>\n"
        f"<cap>{s['cap']}</cap>\n"
        f"<max>{s['peak']}</max>\n"
        f"<total>{ACCOUNTS}</total>\n"
        "<deleted>0</deleted>\n"
        "</users>\n"
        f"<uptime>{s['uptime']}</uptime>\n"
        f"<timestamp>{int(time.time() * 1000)}</timestamp>\n"
        "</zoneServer>\n"
    )


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.sendall(status_xml(status()).encode("latin-1"))


def write_json_forever(path):
    while True:
        doc = status_doc(status())
        tmp = f"{path}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(doc, f, indent=2)
        os.replace(tmp, path)  # readers never see a half-written file
        time.sleep(60)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=44455)
    ap.add_argument("--json", metavar="PATH", help="also keep a status.json current at PATH")
    ap.add_argument("--once", action="store_true", help="print one status document and exit")
    args = ap.parse_args()

    if args.once:
        print(status_xml(status()), end="")
        return
    if args.json:
        threading.Thread(target=write_json_forever, args=(args.json,), daemon=True).start()
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer((args.host, args.port), Handler) as srv:
        print(f"{NAME} status server on {args.host}:{args.port}")
        srv.serve_forever()


if __name__ == "__main__":
    main()
