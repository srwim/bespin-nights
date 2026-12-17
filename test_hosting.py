import tempfile
import unittest
from pathlib import Path
from hosting.check import check


class Preflight(unittest.TestCase):
    def test_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(len(check(tmp)), 3)

    def test_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"core3").touch(mode=0o755)
            (root/"scripts").mkdir()
            (root/"conf").mkdir()
            (root/"conf/config.lua").write_text('TrePath=".", TreFiles={"sample.tre", -- "ignored.tre"\n}')
            self.assertEqual(len(check(root)), 1)
            (root/"sample.tre").write_bytes(b"synthetic")
            self.assertEqual(check(root), [])
