from flask import Flask, request, render_template_string
import hashlib
import sqlite3
from pathlib import Path

app = Flask(__name__)
DB = Path('/app/data/ctf.db')

USERS = [
    ('alice', 'caffelatte'),
    ('bob', 'rete2026'),
    ('carol', 'password123'),
    ('admin', 'flag{union_select_exfiltration}'),
]


def initialize_db():
    DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as conn:
        conn.execute('CREATE TABLE IF NOT EXISTS users (username TEXT, password_hash TEXT)')
        if conn.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 0:
            conn.executemany(
                'INSERT INTO users VALUES (?, ?)',
                [(name, hashlib.sha256(password.encode()).hexdigest()) for name, password in USERS],
            )


@app.get('/')
def index():
    q = request.args.get('q', '')
    rows = []
    error = ''
    if q:
        # INTENTIONALLY VULNERABLE: training challenge, do not expose to the Internet.
        sql = f"SELECT username, password_hash FROM users WHERE username = '{q}'"
        try:
            with sqlite3.connect(DB) as conn:
                rows = conn.execute(sql).fetchall()
        except sqlite3.Error as exc:
            error = str(exc)
    return render_template_string('''<!doctype html>
<html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Directory aziendale</title>
<style>body{font:16px system-ui;max-width:850px;margin:3rem auto;padding:0 1rem;background:#101820;color:#e8eef2}input,button{padding:.65rem}input{width:min(28rem,70%)}table{border-collapse:collapse;margin-top:1.5rem;width:100%}td,th{padding:.65rem;text-align:left;border-bottom:1px solid #53616b;overflow-wrap:anywhere}.hint{color:#aab8c2}code{color:#9ee493}</style>
<h1>Directory aziendale</h1><p>Cerca un utente per nome.</p>
<form><input name="q" value="{{ q }}" placeholder="username"><button>Cerca</button></form>
{% if error %}<p>Errore SQL: <code>{{ error }}</code></p>{% endif %}
{% if rows %}<table><tr><th>Utente</th><th>Hash SHA-256</th></tr>{% for name, digest in rows %}<tr><td>{{ name }}</td><td><code>{{ digest }}</code></td></tr>{% endfor %}</table>{% endif %}
<p class="hint">CTF didattica: i dati sono fittizi. Trova il modo di consultare la tabella completa.</p>
</html>''', q=q, rows=rows, error=error)


initialize_db()
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
