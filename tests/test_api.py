import pytest
from fastapi.testclient import TestClient
from app.main import create_app

@pytest.fixture
def api(tmp_path): return TestClient(create_app(tmp_path / "t.db", key="", demo=True))
def add(api, text="how much would it cost to replace a water heater", **k):
    return api.post("/api/leads", json={"name": "Ana Lee", "text": text, "consent": True} | k).json()["id"]
def lead(api, i): return next(l for l in api.get("/api/state").json()["leads"] if l["id"] == i)
def steps(api, i): return [m["status"] for m in lead(api, i)["messages"]]

def test_nothing_is_sent_without_a_person(api):
    i = add(api); api.post("/api/skip", json={"hours": 700})
    assert steps(api, i) == ["draft"]

def test_follow_up_waits_then_asks_again(api):
    i = add(api); api.post(f"/api/leads/{i}/approve", json={})
    assert steps(api, i) == ["sent", "waiting"]
    api.post("/api/skip", json={"hours": 23}); assert steps(api, i) == ["sent", "waiting"]
    api.post("/api/skip", json={"hours": 2}); assert steps(api, i) == ["sent", "draft"]

@pytest.mark.parametrize("action", ["reply", "book"])
def test_follow_up_stops_when_the_customer_answers(api, action):
    i = add(api); api.post(f"/api/leads/{i}/approve", json={}); api.post(f"/api/leads/{i}/{action}")
    api.post("/api/skip", json={"hours": 700})
    assert steps(api, i) == ["sent", "cancelled"]
    assert api.post(f"/api/leads/{i}/approve", json={}).status_code == 409

def test_no_consent_means_one_message(api):
    i = add(api, consent=False); api.post(f"/api/leads/{i}/approve", json={})
    assert steps(api, i) == ["sent"]

def test_a_price_is_blocked_even_when_a_person_types_it(api):
    i = add(api); r = api.post(f"/api/leads/{i}/approve", json={"text": "It will be $300"})
    assert r.status_code == 422 and steps(api, i) == ["draft"]

def test_same_form_twice_is_one_enquiry(api):
    assert add(api, external_id="web-1") == add(api, external_id="web-1")
    assert len(api.get("/api/state").json()["leads"]) == 1

def test_sales_pitch_gets_no_answer(api):
    i = add(api, "boost your business with our seo services"); assert lead(api, i)["status"] == "filtered" and steps(api, i) == []

def test_an_unclear_message_still_gets_a_reply(api):
    i = add(api, "hello there fff"); assert lead(api, i)["reading"]["intent"] == "unclear" and steps(api, i) == ["draft"]

def test_sequence_ends(api):
    i = add(api)
    for _ in range(4): api.post(f"/api/leads/{i}/approve", json={}); api.post("/api/skip", json={"hours": 200})
    assert steps(api, i) == ["sent"] * 4 and lead(api, i)["status"] == "no_answer"

def test_key_is_required_outside_demo(tmp_path):
    with pytest.raises(RuntimeError): create_app(tmp_path / "a.db", key="", demo=False)
    c = TestClient(create_app(tmp_path / "b.db", key="k", demo=False))
    assert c.get("/api/state").status_code == 401 and c.get("/api/state", headers={"X-API-Key": "k"}).status_code == 200
    assert c.post("/api/skip", json={"hours": 1}, headers={"X-API-Key": "k"}).status_code in (404, 405)
