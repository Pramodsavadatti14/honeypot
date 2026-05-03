# http_honeypot.py
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from datetime import datetime

DB = "honeypot_logs.db"


conn = sqlite3.connect(DB, check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    ip TEXT,
    method TEXT,
    path TEXT,
    user_agent TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS credentials (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    ip TEXT,
    path TEXT,
    username TEXT,
    password TEXT
)
""")

conn.commit()

LOGIN_PAGE = """
<html>
<head>
<title>Admin Login</title>
<style>
body{background:#111827;font-family:Arial}
.box{width:360px;margin:120px auto;background:white;padding:30px;border-radius:8px}
input,button{width:100%;padding:10px;margin:10px 0}
button{background:#2563eb;color:white;border:none}
</style>
</head>
<body>
<div class="box">
<h2>Admin Login</h2>
<form method="POST">
<input name="username" placeholder="Username" required>
<input name="password" type="password" placeholder="Password" required>
<button>Login</button>
</form>
</div>
</body>
</html>
"""

class HoneypotHandler(BaseHTTPRequestHandler):

    def log_req(self):
        cur.execute(
            "INSERT INTO requests VALUES (NULL,?,?,?,?,?)",
            (
                datetime.utcnow().isoformat(),
                self.client_address[0],
                self.command,
                self.path,
                self.headers.get("User-Agent", "")
            )
        )
        conn.commit()
        print("[REQUEST]", self.client_address[0], self.command, self.path)

    def do_GET(self):
        self.log_req()
        self.send_response(200)
        self.end_headers()
        self.wfile.write(LOGIN_PAGE.encode())

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode()
        self.log_req()

        data = dict(x.split("=") for x in body.split("&"))
        username = data.get("username", "")
        password = data.get("password", "")

        cur.execute(
            "INSERT INTO credentials VALUES (NULL,?,?,?,?,?)",
            (
                datetime.utcnow().isoformat(),
                self.client_address[0],
                self.path,
                username,
                password
            )
        )
        conn.commit()

        print("[CREDENTIAL]", username, password)

        self.send_response(401)
        self.end_headers()
        self.wfile.write(b"Invalid Login")

    def log_message(self, *args):
        return


print("🔥 Honeypot running at http://localhost:8080")
HTTPServer(("0.0.0.0", 8080), HoneypotHandler).serve_forever()
