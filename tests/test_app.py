import pytest

import app as app_module


@pytest.fixture
def client(tmp_path):
    app_module.app.config.update(TESTING=True, DATABASE=str(tmp_path / "test.db"))
    app_module.create_table()
    with app_module.app.test_client() as client:
        yield client


def add(client, title="Buy milk", description="2 litres"):
    return client.post("/add", data={"title": title, "description": description})


def test_index_empty(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"No tasks yet" in resp.data


def test_add_and_list(client):
    resp = add(client)
    assert resp.status_code == 302
    page = client.get("/").data
    assert b"Buy milk" in page and b"Pending" in page


def test_add_rejects_blank_title(client):
    resp = add(client, title="   ")
    assert resp.status_code == 400
    assert b"Title is required" in resp.data


def test_edit(client):
    add(client)
    resp = client.post("/edit/1", data={"title": "Buy bread", "description": ""})
    assert resp.status_code == 302
    assert b"Buy bread" in client.get("/").data


def test_edit_missing_task_is_404(client):
    assert client.get("/edit/999").status_code == 404
    assert client.post("/edit/999", data={"title": "x"}).status_code == 404


def test_complete_toggles(client):
    add(client)
    client.post("/complete/1")
    assert b"Completed" in client.get("/").data
    client.post("/complete/1")
    assert b"Pending" in client.get("/").data


def test_delete(client):
    add(client)
    client.post("/delete/1")
    assert b"Buy milk" not in client.get("/").data


def test_state_changes_require_post(client):
    add(client)
    assert client.get("/delete/1").status_code == 405
    assert client.get("/complete/1").status_code == 405
    assert b"Buy milk" in client.get("/").data


def test_html_is_escaped(client):
    add(client, title="<script>alert(1)</script>")
    assert b"<script>alert(1)</script>" not in client.get("/").data
