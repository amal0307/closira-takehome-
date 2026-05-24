def test_health_returns_200_with_expected_keys(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    for key in ("status", "database", "redis", "version"):
        assert key in body


def test_root_returns_metadata(client):
    response = client.get("/")
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Closira API"
    assert "/docs" in body["docs"]


def test_create_enquiry_returns_202_with_id(client):
    response = client.post("/enquiry", json={
        "customer_name": "Test User",
        "channel": "whatsapp",
        "message": "Hi, I'd like to book a table",
    })
    assert response.status_code == 202
    body = response.json()
    assert body["id"].startswith("enq_")
    assert body["status"] == "new"
    assert "processing" in body["message"].lower()


def test_create_enquiry_422_on_bad_channel(client):
    response = client.post("/enquiry", json={
        "customer_name": "Test",
        "channel": "fax",
        "message": "hello",
    })
    assert response.status_code == 422
    assert response.json()["error"] == "validation_error"


def test_create_enquiry_422_on_missing_field(client):
    response = client.post("/enquiry", json={
        "customer_name": "Test",
        "channel": "email",
    })
    assert response.status_code == 422


def test_get_history_returns_full_thread(client):
    create_resp = client.post("/enquiry", json={
        "customer_name": "Sarah",
        "channel": "email",
        "message": "How much for the premium package?",
    })
    enquiry_id = create_resp.json()["id"]

    history_resp = client.get(f"/enquiry/{enquiry_id}/history")
    assert history_resp.status_code == 200
    body = history_resp.json()
    assert body["id"] == enquiry_id
    assert body["customer_name"] == "Sarah"
    assert body["channel"] == "email"
    assert body["status"] == "new"  # worker is mocked, so status doesn't advance
    assert len(body["messages"]) == 1
    assert body["messages"][0]["sender"] == "customer"
    assert len(body["events"]) == 1
    assert body["events"][0]["event_type"] == "created"


def test_get_history_404_for_unknown_id(client):
    response = client.get("/enquiry/enq_doesnotexist/history")
    assert response.status_code == 404
    assert response.json()["error"] == "not_found"


def test_escalate_enquiry_updates_status_and_records_event(client):
    create_resp = client.post("/enquiry", json={
        "customer_name": "Angry Customer",
        "channel": "whatsapp",
        "message": "I want a refund right now",
    })
    enquiry_id = create_resp.json()["id"]

    escalate_resp = client.post(f"/enquiry/{enquiry_id}/escalate", json={
        "reason": "Customer demanded immediate refund",
    })
    assert escalate_resp.status_code == 200
    body = escalate_resp.json()
    assert body["status"] == "escalated"
    assert "refund" in body["escalation_reason"].lower()

    history = client.get(f"/enquiry/{enquiry_id}/history").json()
    assert history["status"] == "escalated"
    event_types = [e["event_type"] for e in history["events"]]
    assert "escalated" in event_types


def test_escalate_404_for_unknown_id(client):
    response = client.post("/enquiry/enq_xxx/escalate", json={"reason": "test"})
    assert response.status_code == 404


def test_schedule_followup_creates_record_and_event(client):
    create_resp = client.post("/enquiry", json={
        "customer_name": "Test",
        "channel": "email",
        "message": "Just checking pricing",
    })
    enquiry_id = create_resp.json()["id"]

    fup_resp = client.post(f"/enquiry/{enquiry_id}/followup", json={
        "delay_minutes": 30,
        "message_template": "Hi {customer_name}, following up!",
    })
    assert fup_resp.status_code == 201
    body = fup_resp.json()
    assert body["enquiry_id"] == enquiry_id
    assert body["status"] == "pending"
    assert body["message_template"] == "Hi {customer_name}, following up!"

    history = client.get(f"/enquiry/{enquiry_id}/history").json()
    assert len(history["follow_ups"]) == 1
    event_types = [e["event_type"] for e in history["events"]]
    assert "follow_up_scheduled" in event_types


def test_followup_422_on_negative_delay(client):
    create_resp = client.post("/enquiry", json={
        "customer_name": "Test",
        "channel": "call",
        "message": "Test message",
    })
    enquiry_id = create_resp.json()["id"]

    response = client.post(f"/enquiry/{enquiry_id}/followup", json={
        "delay_minutes": -5,
    })
    assert response.status_code == 422


def test_followup_404_for_unknown_id(client):
    response = client.post("/enquiry/enq_xxx/followup", json={"delay_minutes": 10})
    assert response.status_code == 404