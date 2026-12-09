"""Flask + MySQL example for PyNode: the data lives on the host, not on the phone.

The phone reaches the PC's MySQL through `adb reverse tcp:3306 tcp:3306`
(127.0.0.1:3306 on the phone = the PC's MySQL). Connection settings come from
pynode.json (env). Every visit to / writes a row into the `visits` table.
"""
import os

import pymysql
from flask import Flask, jsonify, render_template_string

from pynode import node

app = Flask(__name__)

PAGE = """<!doctype html><meta charset="utf-8"><title>{{ info.node }}</title>
<h1>Flask + MySQL on {{ info.node }}</h1>
<p>{{ total }} visits stored in the host database — <a href="/api">JSON</a></p>
<table border="1" cellpadding="4">
<tr><th>#</th><th>Phone</th><th>Date</th></tr>
{% for v in last %}<tr><td>{{ v.id }}</td><td>{{ v.node }}</td><td>{{ v.at }}</td></tr>{% endfor %}
</table>"""


def db():
    return pymysql.connect(
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("DB_PORT", 3306)),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
        connect_timeout=3,
    )


_table_ok = False


def ensure_table(c):
    """Create the table on the first request, not at import time: the app starts even
    when the database is not reachable yet (e.g. phone rebooted before `adb reverse`)."""
    global _table_ok
    if not _table_ok:
        c.execute("""CREATE TABLE IF NOT EXISTS visits (
            id INT AUTO_INCREMENT PRIMARY KEY,
            node VARCHAR(64) NOT NULL,
            at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        _table_ok = True


@app.errorhandler(pymysql.err.OperationalError)
def db_unreachable(e):
    return jsonify({"node": node.NAME, "error": "database unreachable (adb reverse tcp:3306 tcp:3306 ?)",
                    "detail": str(e)}), 503


@app.route("/")
def index():
    with db() as conn, conn.cursor() as c:
        ensure_table(c)
        c.execute("INSERT INTO visits (node) VALUES (%s)", (node.NAME,))
        c.execute("SELECT COUNT(*) AS n FROM visits")
        total = c.fetchone()["n"]
        c.execute("SELECT id, node, at FROM visits ORDER BY id DESC LIMIT 10")
        last = c.fetchall()
    return render_template_string(PAGE, info=node.info(), total=total, last=last)


@app.route("/api")
def api():
    with db() as conn, conn.cursor() as c:
        ensure_table(c)
        c.execute("SELECT node, COUNT(*) AS n FROM visits GROUP BY node")
        per_node = {r["node"]: r["n"] for r in c.fetchall()}
    return jsonify({**node.info("/api"), "visits_per_node": per_node})
