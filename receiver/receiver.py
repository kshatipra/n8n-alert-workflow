"""Stands in for the phone of the person on call and for a mailbox. Prints what it gets."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

messages = {"on-call": [], "mailbox": []}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        place = self.path.strip("/")
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if place not in messages:
            self.answer(404, {"error": "unknown place"})
            return
        text = json.loads(body)["text"]
        messages[place].append(text)
        print(f"{place}: {text}", flush=True)
        self.answer(200, {"ok": True})

    def do_GET(self):
        self.answer(200, messages)

    def answer(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass  # the messages themselves are enough


if __name__ == "__main__":
    ThreadingHTTPServer(("", 8090), Handler).serve_forever()
