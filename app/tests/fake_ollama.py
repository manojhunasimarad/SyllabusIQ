"""Stands in for Ollama. Speaks the same protocol, so that tests need no model. It proves nothing about answer quality."""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

GB = 10**9


class FakeOllama:
    def __init__(self):
        self.models = [{"name": "qwen3.5:2b-q4_K_M", "digest": "a", "size": int(1.9 * GB), "can": ["completion", "vision", "thinking"]},
                       {"name": "nomic-embed-text:latest", "digest": "b", "size": int(0.27 * GB), "can": ["embedding"]}]
        self.reply = lambda body: "The closest point is the projection [1]. Here $x^2$ matters.\n\n## Beyond the book\nThink of a shadow."
        self.fail = None             # (status, message) or a function of the request
        self.delay = 0               # seconds before the first word
        self.pace = 0                # seconds between words
        self.loaded = []
        self.asked = []              # every chat request
        self.written = 0             # words sent for the last request
        self.finished = None
        fake = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_):
                pass

            def send(self, data, status=200):
                raw = json.dumps(data).encode()
                self.send_response(status)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self):
                if self.path == "/api/version":
                    return self.send({"version": "0.40.23"})
                if self.path == "/api/tags":
                    return self.send({"models": [{k: v for k, v in m.items() if k != "can"} for m in fake.models]})
                if self.path == "/api/ps":
                    return self.send({"models": fake.loaded})
                self.send({"error": "not found"}, 404)

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path == "/api/show":
                    m = next((m for m in fake.models if m["name"] == body["model"]), None)
                    return self.send({"capabilities": m["can"]}) if m else self.send({"error": "model not found"}, 404)
                if self.path == "/api/generate":
                    fake.loaded = []
                    return self.send({"done": True})
                fake.asked.append(body)
                fake.written, fake.finished = 0, None
                bad = fake.fail(body) if callable(fake.fail) else fake.fail
                if bad:
                    return self.send({"error": bad[1]}, bad[0])
                time.sleep(fake.delay)
                fake.loaded = [{"name": body["model"], "size": 2 * GB, "size_vram": 0 if body["options"].get("num_gpu") == 0 else 2 * GB}]
                self.send_response(200)
                self.send_header("Transfer-Encoding", "chunked")
                self.end_headers()

                def line(d):
                    raw = json.dumps(d).encode() + b"\n"
                    self.wfile.write(b"%x\r\n%s\r\n" % (len(raw), raw))
                    self.wfile.flush()
                try:
                    words = fake.reply(body).split(" ")
                    for n, w in enumerate(words):
                        line({"message": {"role": "assistant", "content": (" " if n else "") + w}, "done": False})
                        fake.written += 1
                        time.sleep(fake.pace)
                    line({"message": {"role": "assistant", "content": ""}, "done": True, "done_reason": "stop", "eval_count": len(words), "eval_duration": 10**9, "prompt_eval_count": 900})
                    self.wfile.write(b"0\r\n\r\n")
                    fake.finished = True
                except OSError:
                    fake.finished = False
                    self.close_connection = True

        class Quiet(ThreadingHTTPServer):
            daemon_threads = True

            def handle_error(self, *_):
                pass

        self.server = Quiet(("127.0.0.1", 0), Handler)
        self.port = self.server.server_port
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()
