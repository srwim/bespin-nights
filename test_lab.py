import hashlib
import json
import socket
import unittest
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from lab import serve


def read(url):
    with urllib.request.urlopen(url, timeout=4) as response:
        return response.read()


class TestLab(unittest.TestCase):
    def test_discovery_patch_and_status(self):
        with serve(0, login=0, status=0) as base:
            entry = json.loads(read(base+"/registry.json"))["servers"][0]
            m = json.loads(read(entry["manifestUrl"]))
            self.assertEqual(m["auth"]["registerUrl"],"https://arok.ai/bespin-nights/#register")
            self.assertEqual(m["serverId"], entry["serverId"])
            with socket.create_connection((m["login"]["host"],m["login"]["port"]), 3):
                pass
            s = json.loads(read(m["statusUrl"]))
            self.assertTrue(0 < s["accounts"] <= s["characters"] <= 116)
            self.assertEqual(s["characters"], s["online"])
            self.assertTrue(s["simulated"])
            host, port = read(base+"/status-port").decode().split(":")
            with socket.create_connection((host,int(port)), 3) as conn:
                with conn.makefile("rb") as stream:
                    count = ET.parse(stream).findtext("users/connected")
            self.assertTrue(0 <= int(count) <= 116)
            f = json.loads(read(m["files"]["fileManifestUrl"]))["files"][0]
            payload = read(m["files"]["baseUrl"]+f["path"])
            self.assertEqual(len(payload), f["size"])
            self.assertEqual(hashlib.sha256(payload).hexdigest(), f["sha256"])
            self.assertNotIn(".exe", f["path"])
            with self.assertRaises(urllib.error.HTTPError) as error:
                read(base+"/.env")
            self.assertEqual(error.exception.code,404)

    def test_real_mode_preserves_destination(self):
        with serve(0, live="game.example.org") as base:
            m = json.loads(read(base+"/server.json"))
            self.assertEqual(m["statusUrl"],"game.example.org:44455")
            self.assertEqual(m["login"]["host"],"game.example.org")
            self.assertNotIn("lab",m["serverId"])
            with self.assertRaises(urllib.error.HTTPError):
                read(base+"/status.json")  # no simulated counts for a real server

    def test_update(self):
        hashes = []
        for revision in (1,2):
            with serve(0,login=0,status=0,revision=revision) as base:
                hashes.append(json.loads(read(base+"/files.json"))["files"][0]["sha256"])
        self.assertNotEqual(*hashes)
