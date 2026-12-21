import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def ping_database(host):
    with socket.create_connection((host, 6379), timeout=3) as connection:
        connection.sendall(b"*1\r\n$4\r\nPING\r\n")
        with connection.makefile("rb") as stream:
            if stream.readline(128) != b"+PONG\r\n":
                raise OSError("Unexpected Redis response")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            self.reply(200, "ok")
        elif self.path == "/db":
            try:
                ping_database("lab-db.lab-network.svc.cluster.local.")
            except OSError as error:
                self.log_error("Database check failed: %s", error)
                self.reply(503, "database unavailable")
            else:
                self.reply(200, "PONG")
        else:
            self.send_error(404)

    def reply(self, status, message):
        body = (message + "\n").encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
