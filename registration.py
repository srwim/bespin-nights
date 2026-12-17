"""Publish a link only to a configured, operator-hosted HTTPS signup page."""
import html
import re
from urllib.parse import urlsplit


def render(page, url):
    if not url:
        return page
    target = urlsplit(url)
    if (not re.fullmatch(r"https://[A-Za-z0-9.-]+/[A-Za-z0-9_./~-]*", url)
            or not target.hostname or "." not in target.hostname
            or target.hostname.endswith(".") or ".." in url):
        raise ValueError("Registration requires an HTTPS host and path without credentials or query")
    start = page.index('<p>', page.index('id="register"'))
    end = page.index('</section>', start)
    return (page[:start] + '<p>Sign up on ' + html.escape(target.hostname)
            + ' to join the private playtest. Use the same account in the game.</p></div>\n'
            + '<a rel="noreferrer" href="' + html.escape(url, quote=True)
            + '">Create account</a>\n' + page[end:])
