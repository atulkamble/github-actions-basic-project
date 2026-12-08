from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def add(a, b):
    return a + b


class WebApp(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return

        body = f"2 + 3 = {add(2, 3)}\n".encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 8000), WebApp) as server:
        server.serve_forever()
