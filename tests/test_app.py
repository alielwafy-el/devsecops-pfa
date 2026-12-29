import pytest

from main import create_app


@pytest.fixture
def client():
    app = create_app("sqlite:///:memory:")
    app.config["TESTING"] = True
    return app.test_client()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok"}


def test_create_and_list_note(client):
    r = client.post("/api/notes", json={"title": "Test", "content": "Hello"})
    assert r.status_code == 201
    notes = client.get("/api/notes").get_json()
    assert len(notes) == 1
    assert notes[0]["title"] == "Test"


def test_create_note_missing_fields(client):
    r = client.post("/api/notes", json={"title": "Sans contenu"})
    assert r.status_code == 400


def test_get_note_not_found(client):
    r = client.get("/api/notes/999")
    assert r.status_code == 404


def test_index_page(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "Mes notes" in r.get_data(as_text=True)


def test_search_normal(client):
    client.post("/api/notes", json={"title": "Public", "content": "a"})
    client.post("/api/notes", json={"title": "Secret RH", "content": "b"})
    r = client.get("/api/search", query_string={"q": "Public"})
    assert r.status_code == 200
    assert [n["title"] for n in r.get_json()] == ["Public"]


def test_search_sql_injection_blocked(client):
    client.post("/api/notes", json={"title": "Public", "content": "a"})
    client.post("/api/notes", json={"title": "Secret RH", "content": "b"})
    r = client.get("/api/search", query_string={"q": "' OR '1'='1"})
    assert r.status_code == 200
    assert r.get_json() == []


def test_security_headers(client):
    r = client.get("/")
    assert r.headers["X-Frame-Options"] == "DENY"
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert "frame-ancestors 'none'" in r.headers["Content-Security-Policy"]


def test_form_contains_csrf_token(client):
    r = client.get("/")
    assert 'name="csrf_token"' in r.get_data(as_text=True)


def test_form_without_csrf_token_rejected(client):
    r = client.post("/notes", data={"title": "Pirate", "content": "CSRF"})
    assert r.status_code == 400
