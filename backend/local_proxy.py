"""Loopback-only demo proxy: keeps AWS credentials out of the web browser."""
import argparse
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest
from botocore.httpsession import URLLib3Session

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--api-url", required=True)
parser.add_argument("--profile", default="warmconnect")
args = parser.parse_args()
endpoint = args.api_url.rstrip("/")
if not re.fullmatch(r"https://[a-z0-9]+\.execute-api\.ap-south-1\.amazonaws\.com", endpoint):
    parser.error("Expected an HTTPS Mumbai API Gateway endpoint")
session = boto3.Session(profile_name=args.profile, region_name="ap-south-1")
transport = URLLib3Session(timeout=15)
origin = "http://localhost:5173"
routes = {"/health": {"GET"}, "/dashboard": {"GET"},
          "/requests": {"GET", "POST"}, "/donations": {"GET", "POST"}, "/match": {"POST"}}


class Proxy(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # do not log donor/request data

    def send_json(self, status, message, payload=None):
        body = payload if payload is not None else json.dumps(
            {"success": False, "message": message, "data": None}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Vary", "Origin")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        return self.headers.get("Host") == "127.0.0.1:8787" and self.headers.get("Origin") == origin

    def do_OPTIONS(self):
        if not self.allowed() or self.path not in routes:
            return self.send_json(403, "Origin or path not allowed")
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def forward(self):
        if not self.allowed() or self.command not in routes.get(self.path, set()):
            return self.send_json(403, "Origin, path or method not allowed")
        try:
            body = None
            headers = {}
            if self.command == "POST":
                length = int(self.headers.get("Content-Length", "0"))
                if length < 1 or length > 12000:
                    return self.send_json(413, "Invalid body size")
                body = self.rfile.read(length)
                headers["Content-Type"] = "application/json"
            credentials = session.get_credentials()
            if credentials is None:
                return self.send_json(503, "AWS profile has no active credentials")
            request = AWSRequest(method=self.command, url=endpoint+self.path, data=body, headers=headers)
            SigV4Auth(credentials.get_frozen_credentials(), "execute-api", "ap-south-1").add_auth(request)
            response = transport.send(request.prepare())
            self.send_json(response.status_code, "", response.content)
        except Exception as exc:
            print("WarmConnect proxy error:", type(exc).__name__)
            self.send_json(502, "AWS request failed. Verify AWS login and profile.")

    do_GET = do_POST = forward


if __name__ == "__main__":
    print("WarmConnect private proxy running on http://127.0.0.1:8787")
    ThreadingHTTPServer(("127.0.0.1", 8787), Proxy).serve_forever()
