"""Small inventory API with fictional data: standard library, SQLite, local use only."""
import json
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MAX_QUANTITY = 2 ** 63 - 1  # the largest integer SQLite stores


def create_server(database, port=0):
    """Return a server bound to the local machine; port 0 lets the system choose."""
    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute("CREATE TABLE IF NOT EXISTS items (sku TEXT PRIMARY KEY, quantity INTEGER NOT NULL)")

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, body):
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path != "/items":
                return self.reply(404, {"error": "not found"})
            with closing(sqlite3.connect(database)) as connection:
                rows = connection.execute("SELECT sku, quantity FROM items ORDER BY sku").fetchall()
            return self.reply(200, [{"sku": sku, "quantity": quantity} for sku, quantity in rows])

        def do_POST(self):
            # Read the body first: closing with unread data can reset the connection.
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            if self.path != "/items":
                return self.reply(404, {"error": "not found"})
            try:
                item = json.loads(raw)
                sku, quantity = item["sku"], item["quantity"]
            except (ValueError, KeyError, TypeError):
                return self.reply(422, {"error": "sku and quantity are required"})
            if not isinstance(sku, str) or not sku or type(quantity) is not int or not 0 <= quantity <= MAX_QUANTITY:
                return self.reply(422, {"error": "invalid sku or quantity"})
            try:
                with closing(sqlite3.connect(database)) as connection, connection:
                    connection.execute("INSERT INTO items VALUES (?, ?)", (sku, quantity))
            except sqlite3.IntegrityError:
                return self.reply(409, {"error": "sku already exists"})
            return self.reply(201, {"sku": sku, "quantity": quantity})

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
