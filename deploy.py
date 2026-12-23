"""Deploy only public assets to the dedicated Bespin Nights FTPS account."""
from ftplib import FTP_TLS
import os
import ssl
from io import BytesIO
from pathlib import Path
from registration import render

page = render(Path("index.html").read_text(encoding="utf-8"),
              os.getenv("REGISTRATION_URL", "").strip()).encode("utf-8")

art = ("hero.png", "banner.png", "banner@2x.png")
folders = ("echo-drift", "wroshyr-hollow")  # sister test servers
files = (*art, "site.css", "status.js", "servers.json",
         *(f"{folder}/{name}" for folder in folders for name in (*art, "index.html")),
         "status.php", ".htaccess", "index.html")
host = os.environ["FTP_SERVER"].strip().rstrip(".")
if not host or ":" in host or "/" in host:
    raise ValueError("FTP_SERVER must contain only a hostname. Set FTP_PORT separately.")
if "." not in host:
    raise ValueError("FTP_SERVER is a short name. Use the full DNS name from the hosting account.")
port = int(os.getenv("FTP_PORT") or "21")
if not 1 <= port <= 65535:
    raise ValueError("FTP_PORT must be between 1 and 65535.")
print("Using explicit FTPS with the", "default port" if port == 21 else "configured custom port")
with FTP_TLS(context=ssl.create_default_context(), timeout=30) as ftp:
    ftp.connect(host, port)
    # cPanel's FTP alias routes to the account IP. Both TLS channels
    # authenticate the hosting server's certificate name.
    ftp.host = os.getenv("FTP_TLS_NAME") or host
    ftp.login(os.environ["FTP_USERNAME"], os.environ["FTP_PASSWORD"])
    ftp.prot_p()
    existing = {name.rsplit("/", 1)[-1] for name in ftp.nlst()}
    unknown = existing - set(files) - set(folders) - {".", "..", ".ftpquota", ".well-known", "cgi-bin", "status.json"}
    if unknown:
        raise RuntimeError("Unexpected files in the FTP home. Check the account directory.")
    for name in ("index.html", ".htaccess", "status.php"):
        if name in existing:
            data = bytearray()
            ftp.retrbinary("RETR " + name, data.extend)
            if b"Bespin Nights" not in data and not (name == ".htaccess" and b"status.php" in data):
                raise RuntimeError("Unrecognized existing " + name + ". Stopping before upload.")
    for folder in folders:
        if folder not in existing:
            ftp.mkd(folder)
    for name in files:
        with (BytesIO(page) if name == "index.html" else open(name, "rb")) as source:
            ftp.storbinary("STOR " + name, source)
        print("Uploaded", name)
