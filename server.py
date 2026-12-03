"""Serve the landing pages and persist waitlist submissions before sending email."""

import json
import os
import re
import smtplib
import sqlite3
import ssl
import threading
from contextlib import closing
from email.message import EmailMessage
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATE = Path(os.getenv("CHAMAOBRA_STATE_DIR", Path.home() / ".local/state/chamaobra")).resolve()
RECIPIENT = "kgkdigitalsolutions@gmail.com"
SMTP_HOST = os.getenv("CHAMAOBRA_SMTP_HOST", "smtp-relay.brevo.com")
SMTP_USER = os.getenv("CHAMAOBRA_SMTP_USER")
SMTP_PASSWORD = os.getenv("CHAMAOBRA_SMTP_PASSWORD")
SMTP_FROM = os.getenv("CHAMAOBRA_SMTP_FROM")


def database():
    return sqlite3.connect(STATE / "waitlist.sqlite3")


def send_pending():
    while True:
        with closing(database()) as db:
            pending = db.execute(
                "SELECT id, email, perfil, escolha FROM leads WHERE sent = 0 ORDER BY id LIMIT 20"
            ).fetchall()
            for lead_id, email, perfil, escolha in pending:
                message = EmailMessage()
                message["From"] = SMTP_FROM
                message["To"] = RECIPIENT
                message["Subject"] = f"ChamaObra | Cadastro de {perfil}"
                message.set_content(f"E-mail: {email}\nPerfil: {perfil}\nOpção: {escolha or 'Não informada'}")
                try:
                    with smtplib.SMTP_SSL(SMTP_HOST, int(os.getenv("CHAMAOBRA_SMTP_PORT", "465")), timeout=10, context=ssl.create_default_context()) as smtp:
                        smtp.login(SMTP_USER, SMTP_PASSWORD)
                        smtp.send_message(message)
                except (OSError, smtplib.SMTPException) as exc:
                    print(f"Entrega pendente: {type(exc).__name__}", flush=True)
                    break
                with db:
                    db.execute("UPDATE leads SET sent = 1 WHERE id = ?", (lead_id,))
        notice.wait(10)
        notice.clear()


class Handler(SimpleHTTPRequestHandler):
    def respond(self, status, message):
        data = json.dumps({"message": message}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/api/lista-espera":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 4096 or self.headers.get_content_type() != "application/json":
                raise ValueError
            data = json.loads(self.rfile.read(size))
            perfil = data["perfil"]
            field = {"cliente": "servico", "prestador": "especialidade"}[perfil]
            email = data["email"].strip()
            escolha = data.get(field, "").strip()
            if len(email) > 254 or len(escolha) > 100 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
                raise ValueError
        except (ValueError, KeyError, TypeError, AttributeError):
            self.respond(400, "Confira seu e-mail e tente novamente.")
            return
        try:
            with closing(database()) as db, db:
                db.execute(
                    "INSERT OR IGNORE INTO leads (email, perfil, escolha) VALUES (?, ?, ?)",
                    (email, perfil, escolha),
                )
        except sqlite3.Error:
            self.respond(503, "Não foi possível salvar agora. Tente novamente.")
            return
        notice.set()
        self.respond(200, "Inscrição confirmada! Você entrou na lista de acesso antecipado.")


notice = threading.Event()

if __name__ == "__main__":
    if STATE.is_relative_to(ROOT):
        raise SystemExit("CHAMAOBRA_STATE_DIR deve ficar fora da pasta pública.")
    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    with closing(database()) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY, email TEXT NOT NULL COLLATE NOCASE,
            perfil TEXT NOT NULL, escolha TEXT NOT NULL,
            sent INTEGER NOT NULL DEFAULT 0, UNIQUE(email, perfil)
        )""")
    if SMTP_HOST and SMTP_USER and SMTP_PASSWORD and SMTP_FROM:
        threading.Thread(target=send_pending, daemon=True).start()
    else:
        print("SMTP não configurado. As inscrições serão salvas para envio posterior.", flush=True)
    address = os.getenv("CHAMAOBRA_BIND", "127.0.0.1")
    port = int(os.getenv("CHAMAOBRA_PORT", "5500"))
    ThreadingHTTPServer((address, port), partial(Handler, directory=ROOT)).serve_forever()
