#!/usr/bin/env python3
"""Simple HTTP server for ROS2 Nav Web UI — port 8080"""

import http.server
import socketserver
import os
import json
import urllib.parse
from pathlib import Path

PORT = 8080
WEB_DIR = Path(__file__).parent


class NavHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/pois.json':
            pois_file = WEB_DIR / 'pois.json'
            if pois_file.exists():
                data = pois_file.read_bytes()
            else:
                data = b'[]'
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', len(data))
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(data)
            return
        super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/pois.json':
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length)
            pois_file = WEB_DIR / 'pois.json'
            pois_file.write_bytes(body)
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(b'{"ok":true}')
            return
        self.send_response(404)
        self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def log_message(self, fmt, *args):
        pass  # suppress access logs


if __name__ == '__main__':
    os.chdir(WEB_DIR)
    with socketserver.TCPServer(('0.0.0.0', PORT), NavHandler) as httpd:
        httpd.allow_reuse_address = True
        print(f'ROS2 Nav Web UI serving at http://0.0.0.0:{PORT}')
        httpd.serve_forever()
