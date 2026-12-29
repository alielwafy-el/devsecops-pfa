import os
import secrets

from flask import Flask, jsonify, redirect, render_template_string, request, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
csrf = CSRFProtect()

# En-tetes de securite ajoutes a CHAQUE reponse (corrections suite au rapport ZAP)
SECURITY_HEADERS = {
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Content-Security-Policy": (
        "default-src 'self'; frame-ancestors 'none'; "
        "form-action 'self'; base-uri 'self'"
    ),
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Referrer-Policy": "no-referrer",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Embedder-Policy": "require-corp",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Cache-Control": "no-store",
}


class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)

    def to_dict(self):
        return {"id": self.id, "title": self.title, "content": self.content}


PAGE = """
<!doctype html>
<html lang="fr">
<head><meta charset="utf-8"><title>Notes DevSecOps</title></head>
<body>
  <h1>Mes notes</h1>
  <form method="post" action="/notes">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
    <input name="title" placeholder="Titre" required>
    <input name="content" placeholder="Contenu" required>
    <button type="submit">Ajouter</button>
  </form>
  <ul>
  {% for n in notes %}
    <li><b>{{ n.title }}</b> : {{ n.content }}</li>
  {% else %}
    <li>Aucune note</li>
  {% endfor %}
  </ul>
</body>
</html>
"""


def create_app(database_url=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        database_url or os.environ.get("DATABASE_URL", "sqlite:///notes.db")
    )
    # Cle secrete : fournie par l'environnement, sinon generee au hasard au demarrage
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    db.init_app(app)
    csrf.init_app(app)
    with app.app_context():
        db.create_all()

    @app.after_request
    def add_security_headers(response):
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        return response

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.get("/")
    def index():
        return render_template_string(PAGE, notes=Note.query.all())

    @app.post("/notes")
    def add_note_form():
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        if title and content:
            db.session.add(Note(title=title, content=content))
            db.session.commit()
        return redirect(url_for("index"))

    @app.get("/api/notes")
    def list_notes():
        return jsonify([n.to_dict() for n in Note.query.all()])

    # API JSON sans cookie ni session : le CSRF ne s'applique pas (exception documentee)
    @app.post("/api/notes")
    @csrf.exempt
    def create_note():
        data = request.get_json(silent=True) or {}
        title, content = data.get("title"), data.get("content")
        if not title or not content:
            return jsonify(error="title et content sont obligatoires"), 400
        note = Note(title=title, content=content)
        db.session.add(note)
        db.session.commit()
        return jsonify(note.to_dict()), 201

    @app.get("/api/notes/<int:note_id>")
    def get_note(note_id):
        note = db.session.get(Note, note_id)
        if note is None:
            return jsonify(error="note introuvable"), 404
        return jsonify(note.to_dict())

    @app.get("/api/search")
    def search():
        q = request.args.get("q", "")
        # Requete parametree via l'ORM (pas d'injection SQL possible)
        notes = Note.query.filter(Note.title.contains(q, autoescape=True)).all()
        return jsonify([n.to_dict() for n in notes])

    return app
