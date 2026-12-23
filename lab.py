"""Local Launchpad test origin. Only serves an explicit, in-memory allowlist."""
import argparse
import hashlib
import json
import math
import re
import socketserver
import threading
import time
from contextlib import ExitStack, contextmanager
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from core3_status_server import Handler as Status, status as reading, status_doc

LOCAL = "127.0.0.1"
ROOT = Path(__file__).resolve().parent
SITE = "https://arok.ai/bespin-nights/"
SERVERS = json.loads((ROOT/"servers.json").read_text(encoding="utf-8"))
SISTERS = [key for key in SERVERS if key != "bespin-nights"]


def sample(s, now=None):
    """The same daily curve as status.php, for the servers that aren't Core3."""
    now = int(time.time() if now is None else now) // 60 * 60

    def count(t):
        return round(s["mean"] + s["swing"] * math.cos((t % 86400 / 3600 - s["peakHour"]) * math.pi / 12)
                     + s["wobble"] * math.sin(t / 420))

    online, peak = count(now), max(count(now - i * 60) for i in range(1440))
    return dict(name=s["name"], engine=s["engine"], era=s["era"], simulated=True, online=online,
                accounts=round(online * s["accountRatio"]), characters=online, peak=peak,
                peakAccounts=round(peak * s["accountRatio"]), peakWindowHours=24,
                updated=datetime.fromtimestamp(now, timezone.utc).isoformat(timespec="seconds"))


class Probe(socketserver.BaseRequestHandler):
    def handle(self):
        # The launcher's liveness probe connects and closes without sending data.
        pass


class HTTP(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        item = self.server.routes.get(urlsplit(self.path).path)
        if item is None:
            self.send_error(404)
            return
        mime, data = item
        if callable(data):
            data = data()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)


def routes(origin, host, login, status, live, revision):
    server_id = "bespin-nights-private" if live else "bespin-nights-lab"
    name = "Bespin Nights (private)" if live else "Bespin Nights (simulated)"
    manifest = dict(manifestVersion=1, serverId=server_id, name=name,
                    description="Private server test" if live else "Fixture only. No game login.",
                    era="Pre-CU", engine="Core3", website="https://arok.ai/bespin-nights/", statusUrl=f"{host}:{status}" if live else origin+"/status.json",
                    login=dict(host=host, port=login),
                    client=dict(executable="SWGEmu.exe" if live else "BespinProbe.exe",
                                arguments="", allowMultiInstance=False),
                    auth=dict(mode="none", registerUrl="https://arok.ai/bespin-nights/#register"), bannerUrl=origin+"/banner.png",
                    files=dict(format="launchpad", baseUrl=origin+"/patch/",
                               fileManifestUrl=origin+"/files.json"))
    registry = dict(registryVersion=1, servers=[dict(serverId=server_id, name=name,
                    manifestUrl=origin+"/server.json", status="verified")])
    payload = f"Private Launchpad integration check {revision}\n".encode()
    file = dict(path="bespin-lab/check.txt", size=len(payload),
                sha256=hashlib.sha256(payload).hexdigest())
    docs = {"server.json": manifest, "files.json": {"files":[file]}, "registry.json": registry}
    result = {"/"+key: ("application/json", json.dumps(doc).encode()) for key,doc in docs.items()}
    if not live:
        # The card reads status.json (accounts and characters). The Core3 port still
        # listens for testing characters-only servers; /status-port says where.
        result["/status.json"] = ("application/json", lambda: json.dumps(status_doc(reading())).encode())
        result["/status-port"] = ("text/plain", f"{host}:{status}".encode())
        for key in SISTERS:
            s, base = SERVERS[key], f"{origin}/{key}"
            m = manifest | dict(serverId=key+"-lab", name=s["name"]+" (simulated)", era=s["era"], engine=s["engine"],
                                website=SITE+key+"/", statusUrl=base+"/status.json", bannerUrl=base+"/banner.png",
                                auth=dict(mode="none"))
            registry["servers"].append(dict(serverId=m["serverId"], name=m["name"],
                                            manifestUrl=base+"/server.json", status="verified"))
            result[f"/{key}/server.json"] = ("application/json", json.dumps(m).encode())
            result[f"/{key}/status.json"] = ("application/json", lambda s=s: json.dumps(sample(s)).encode())
            result[f"/{key}/banner.png"] = ("image/png", (ROOT/key/"banner.png").read_bytes())
        result["/registry.json"] = ("application/json", json.dumps(registry).encode())
    result["/patch/"+file["path"]] = ("text/plain", payload)
    result["/banner.png"] = ("image/png", (ROOT/"banner.png").read_bytes())
    return result


@contextmanager
def serve(port=8787, live=None, login=44453, status=44455, revision=1):
    with ExitStack() as stack:
        def start(server):
            stack.enter_context(server)
            thread = threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True)
            thread.start()
            stack.callback(thread.join)
            stack.callback(server.shutdown)
            return server.server_address[1]

        if live is None:
            login = start(socketserver.TCPServer((LOCAL, login), Probe))
            status = start(socketserver.TCPServer((LOCAL, status), Status))
        elif not re.fullmatch(r"[A-Za-z0-9-]+(?:[.][A-Za-z0-9-]+)+", live):
            raise ValueError("Use an IPv4 address or fully qualified DNS name")
        web = ThreadingHTTPServer((LOCAL, port), HTTP)
        origin = f"http://{LOCAL}:{web.server_port}"
        web.routes = routes(origin, live or LOCAL, login, status, live is not None, revision)
        start(web)
        yield origin


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--live", metavar="HOST", help="Use your own server. No simulated listeners.")
    p.add_argument("--revision", type=int, default=1)
    p.add_argument("--port", type=int, default=8787)
    p.add_argument("--login", type=int, default=44453)
    p.add_argument("--status", type=int, default=44455)
    args = p.parse_args()
    with serve(**vars(args)) as url:
        print("Add server:", url+"/server.json", flush=True)
        for key in () if args.live else SISTERS:
            print("Add server:", f"{url}/{key}/server.json", flush=True)
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
