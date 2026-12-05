#!/usr/bin/env python3
"""Local dev server for WebcamShare.

    python3 serve.py          HTTPS on 0.0.0.0:8737 (self-signed cert)
    python3 serve.py --http   plain HTTP (camera only works on localhost)
    python3 serve.py 9001     custom port

HTTPS is the default because browsers only allow camera access in a secure
context: http://localhost works, http://192.168.x.x does not.
"""
import http.server
import os
import socket
import ssl
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CERT_DIR = os.path.join(ROOT, ".cert")
CERT = os.path.join(CERT_DIR, "cert.pem")
KEY = os.path.join(CERT_DIR, "key.pem")

args = sys.argv[1:]
use_https = "--http" not in args
port = next((int(a) for a in args if a.isdigit()), 8737)


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))  # no packets sent; just picks the LAN interface
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def ensure_cert(ip):
    if os.path.exists(CERT) and os.path.exists(KEY):
        return
    os.makedirs(CERT_DIR, exist_ok=True)
    subprocess.run(
        ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "365",
         "-keyout", KEY, "-out", CERT, "-subj", "/CN=webcamshare.local",
         "-addext", f"subjectAltName=DNS:localhost,IP:127.0.0.1,IP:{ip}"],
        check=True, capture_output=True,
    )


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


ip = lan_ip()
server = http.server.ThreadingHTTPServer(("0.0.0.0", port), Handler)
if use_https:
    ensure_cert(ip)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(CERT, KEY)
    server.socket = ctx.wrap_socket(server.socket, server_side=True)

scheme = "https" if use_https else "http"
print(f"Local:   {scheme}://localhost:{port}/")
print(f"Network: {scheme}://{ip}:{port}/")
if use_https:
    print("Self-signed cert: accept the browser warning once per device.")
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass
