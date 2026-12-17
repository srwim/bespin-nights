import socket
import sys
import threading
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import core3_status_server as cs  # noqa: E402


class StatusServer(unittest.TestCase):
    def test_curve_stays_in_range(self):
        counts = [cs.population(t) for t in range(0, 86400 * 2, 300)]
        self.assertTrue(all(0 <= c <= cs.CAP for c in counts))
        self.assertGreater(max(counts) - min(counts), 50)  # a real day/night swing

    def test_peak_is_never_below_online(self):
        s = cs.status(cs.STARTED + 7200)
        self.assertGreaterEqual(s["peak"], s["online"])

    def test_answers_like_core3_and_hangs_up(self):
        cs.socketserver.ThreadingTCPServer.allow_reuse_address = True
        srv = cs.socketserver.ThreadingTCPServer(("127.0.0.1", 0), cs.Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            with socket.create_connection(srv.server_address, timeout=5) as c:
                chunks = []
                while chunk := c.recv(4096):
                    chunks.append(chunk)
        finally:
            srv.shutdown()
            srv.server_close()
        root = ET.fromstring(b"".join(chunks))
        self.assertEqual(root.findtext("name"), "Bespin Nights")
        self.assertEqual(root.findtext("status"), "up")
        online, peak = int(root.findtext("users/connected")), int(root.findtext("users/max"))
        self.assertGreaterEqual(peak, online)


if __name__ == "__main__":
    unittest.main()
