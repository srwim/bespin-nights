import unittest
from pathlib import Path
from registration import render


class Registration(unittest.TestCase):
    page = Path(__file__).with_name("index.html").read_text(encoding="utf-8")

    def test_closed(self):
        closed = render(self.page, "")
        self.assertIn("Registration closed", closed)
        self.assertNotIn("<input", closed)
        self.assertNotIn("Create account", closed)

    def test_open(self):
        live = render(self.page, "https://accounts.example.org/signup")
        self.assertIn('href="https://accounts.example.org/signup"',live)
        self.assertNotIn("Registration closed",live)
        self.assertNotIn("<input",live)

    def test_invalid_destination(self):
        for url in ["http://game.example/signup","https://a@b.example/x","javascript:alert(1)",
                    'https://accounts.example.org/signup?token=private','https://site.example/"><script>']:
            with self.assertRaises(ValueError):
                render(self.page,url)
