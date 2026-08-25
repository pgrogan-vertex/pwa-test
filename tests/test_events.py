def test_fields_lists_configured_event_fields(auth_client):
    resp = auth_client.get("/api/events/fields")
    assert resp.status_code == 200
    keys = {f["key"] for f in resp.get_json()["fields"]}
    assert keys == {"title", "notes"}


def test_list_events_empty_initially(auth_client):
    resp = auth_client.get("/api/events")
    assert resp.status_code == 200
    assert resp.get_json() == {"events": []}


def test_save_then_list_reflects_it(auth_client):
    resp = auth_client.post(
        "/api/events", json={"metrics": {"title": "Dentist", "notes": "cleaning"}}
    )
    assert resp.status_code == 201
    event_id = resp.get_json()["id"]

    resp = auth_client.get("/api/events")
    events = resp.get_json()["events"]
    assert len(events) == 1
    assert events[0]["id"] == event_id
    assert events[0]["metrics"] == {"title": "Dentist", "notes": "cleaning"}
    assert events[0]["recorded_at"]


def test_save_allows_multiple_per_day(auth_client):
    auth_client.post("/api/events", json={"metrics": {"title": "First"}})
    auth_client.post("/api/events", json={"metrics": {"title": "Second"}})

    resp = auth_client.get("/api/events")
    titles = {e["metrics"]["title"] for e in resp.get_json()["events"]}
    assert titles == {"First", "Second"}


def test_save_rejects_empty_metrics(auth_client):
    resp = auth_client.post("/api/events", json={"metrics": {}})
    assert resp.status_code == 400


def test_save_rejects_unknown_field(auth_client):
    resp = auth_client.post("/api/events", json={"metrics": {"mood": "great"}})
    assert resp.status_code == 400


def test_save_rejects_wrong_type_for_text_field(auth_client):
    resp = auth_client.post("/api/events", json={"metrics": {"title": 123}})
    assert resp.status_code == 400


def test_events_endpoints_require_auth(client):
    assert client.get("/api/events/fields").status_code == 401
    assert client.get("/api/events").status_code == 401
    assert client.post("/api/events", json={"metrics": {"title": "x"}}).status_code == 401


def test_events_page_requires_auth(client):
    resp = client.get("/events")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_events_page_loads_when_authenticated(auth_client):
    resp = auth_client.get("/events")
    assert resp.status_code == 200
