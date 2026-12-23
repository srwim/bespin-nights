import json
import shutil
import struct
import subprocess
import unittest
import urllib.request
from datetime import datetime
from pathlib import Path

from lab import SERVERS, SISTERS, sample, serve

ROOT = Path(__file__).resolve().parent


class Sites(unittest.TestCase):
    def test_curves_stay_positive_and_bounded(self):
        for s in SERVERS.values():
            for t in range(0, 86400, 600):
                d = sample(s, t)
                self.assertTrue(0 < d["accounts"] <= d["characters"] <= d["peak"])
                self.assertLessEqual(d["accounts"], d["peakAccounts"])

    def test_pages_and_art(self):
        rules = (ROOT/".htaccess").read_text()
        for key, s in SERVERS.items():
            folder = ROOT if key == "bespin-nights" else ROOT/key
            page = (folder/"index.html").read_text(encoding="utf-8")
            self.assertIn(f"<h1>{s['name']}</h1>", page)
            self.assertIn(f"{s['era']} · {s['engine']}", page)
            for other in SERVERS.values():
                self.assertIn(other["name"], page)  # links to the other two
            size = struct.unpack(">II", (folder/"banner.png").read_bytes()[16:24])
            self.assertEqual(size, (1200, 400))
            if key != "bespin-nights":
                self.assertIn(key, rules)

    def test_lab_lists_every_engine(self):
        with serve(0, login=0, status=0) as base:
            def read(url):
                with urllib.request.urlopen(url, timeout=4) as r:
                    return json.load(r)
            listed = [read(e["manifestUrl"]) for e in read(base+"/registry.json")["servers"]]
            self.assertEqual([m["engine"] for m in listed], [s["engine"] for s in SERVERS.values()])
            self.assertEqual(len({m["serverId"] for m in listed}), len(SERVERS))
            for m in listed[1:]:
                self.assertEqual(read(m["statusUrl"])["engine"], m["engine"])

    @unittest.skipUnless(shutil.which("php"), "PHP not installed")
    def test_php_matches_python(self):
        for key in SISTERS:
            doc = json.loads(subprocess.check_output(["php", str(ROOT/"status.php"), key]))
            self.assertEqual(doc, sample(SERVERS[key], datetime.fromisoformat(doc["updated"]).timestamp()))


if __name__ == "__main__":
    unittest.main()
