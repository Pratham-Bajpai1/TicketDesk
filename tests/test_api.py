from unittest.mock import MagicMock, patch

from app.db import get_db
from app.main import app


def _create_sample_ticket(client, **overrides):
    payload = {
        "title": "VPN connection fails on macOS",
        "description": "Unable to authenticate to corporate VPN after password reset.",
        "category": "Network",
        "priority": "HIGH",
    }
    payload.update(overrides)
    response = client.post("/api/tickets", json=payload)
    assert response.status_code == 201
    return response.json()


def test_health_endpoint(client):
    """Verify both health probe paths return 200 OK when DB is healthy."""
    for path in ("/health", "/api/health"):
        response = client.get(path)
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "healthy"
        assert body["database"] == "connected"


def test_health_endpoint_returns_500_on_db_error(client):
    """Verify health probe returns 500 when the database query raises."""
    broken_session = MagicMock()
    broken_session.execute.side_effect = RuntimeError("db unavailable")

    def override_broken_db():
        yield broken_session

    previous = app.dependency_overrides[get_db]
    app.dependency_overrides[get_db] = override_broken_db
    try:
        response = client.get("/api/health")
        assert response.status_code == 500
        assert response.json()["status"] == "unhealthy"
        assert response.json()["database"] == "disconnected"
    finally:
        app.dependency_overrides[get_db] = previous


def test_root_serves_frontend_spa(client):
    """Verify root endpoint serves the SPA HTML document."""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "TicketDesk" in response.text


def test_dashboard_stats(client):
    """Verify stats endpoint returns expected structure and accurate counts."""
    empty = client.get("/api/dashboard/stats")
    assert empty.status_code == 200
    empty_data = empty.json()
    assert empty_data["total_tickets"] == 0
    assert set(empty_data["by_status"].keys()) == {"OPEN", "IN_PROGRESS", "RESOLVED", "CLOSED"}
    assert set(empty_data["by_priority"].keys()) == {"LOW", "MEDIUM", "HIGH", "URGENT"}

    t1 = _create_sample_ticket(client, priority="HIGH", category="Network")
    _create_sample_ticket(client, title="Laptop battery swelling", priority="URGENT", category="Hardware")
    patch_resp = client.patch(f"/api/tickets/{t1['id']}/status", json={"status": "RESOLVED"})
    assert patch_resp.status_code == 200

    stats = client.get("/api/dashboard/stats")
    assert stats.status_code == 200
    data = stats.json()
    assert data["total_tickets"] == 2
    assert data["by_status"]["OPEN"] == 1
    assert data["by_status"]["RESOLVED"] == 1
    assert data["by_priority"]["HIGH"] == 1
    assert data["by_priority"]["URGENT"] == 1


def test_ticket_crud_and_filters(client):
    """Verify ticket creation, listing filters, detail fetch, and status transitions."""
    t_net = _create_sample_ticket(client, title="DNS timeout issue", category="Network", priority="HIGH")
    t_acc = _create_sample_ticket(client, title="SSO access request", category="Access", priority="LOW")

    assert t_net["status"] == "OPEN"

    all_tickets = client.get("/api/tickets")
    assert all_tickets.status_code == 200
    assert len(all_tickets.json()) == 2

    filtered = client.get("/api/tickets", params={"category": "Access", "priority": "LOW"})
    assert filtered.status_code == 200
    assert [t["id"] for t in filtered.json()] == [t_acc["id"]]

    updated = client.patch(f"/api/tickets/{t_net['id']}/status", json={"status": "IN_PROGRESS"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "IN_PROGRESS"

    detail = client.get(f"/api/tickets/{t_net['id']}")
    assert detail.status_code == 200
    detail_json = detail.json()
    assert detail_json["status"] == "IN_PROGRESS"
    assert detail_json["comments"] == []
    assert detail_json["attachments"] == []


def test_ticket_not_found_and_validation_errors(client):
    """Verify 404 responses for unknown ticket IDs and 422 on invalid payloads."""
    assert client.get("/api/tickets/does-not-exist").status_code == 404
    assert client.patch("/api/tickets/does-not-exist/status", json={"status": "CLOSED"}).status_code == 404

    invalid = client.post(
        "/api/tickets",
        json={"title": "x", "description": "no", "category": "Invalid", "priority": "HIGH"},
    )
    assert invalid.status_code == 422


def test_comments_workflow(client):
    """Verify creating and listing threaded comments for a ticket."""
    ticket = _create_sample_ticket(client)
    tid = ticket["id"]

    c1 = client.post(
        f"/api/tickets/{tid}/comments",
        json={"author": "Alice", "comment_text": "Investigating router logs."},
    )
    assert c1.status_code == 201
    c2 = client.post(
        f"/api/tickets/{tid}/comments",
        json={"author": "Bob", "comment_text": "Applied updated firewall rule."},
    )
    assert c2.status_code == 201

    listed = client.get(f"/api/tickets/{tid}/comments")
    assert listed.status_code == 200
    authors = [c["author"] for c in listed.json()]
    assert authors == ["Alice", "Bob"]

    assert client.get("/api/tickets/missing-id/comments").status_code == 404
    assert client.post(
        "/api/tickets/missing-id/comments",
        json={"author": "Alice", "comment_text": "Hello"},
    ).status_code == 404


def test_attachments_presign_and_list(client):
    """Verify both attachment presign and listing routes using a mocked S3 helper."""
    ticket = _create_sample_ticket(client)
    tid = ticket["id"]

    mock_url = "https://mock-bucket.s3.ap-southeast-1.amazonaws.com/presigned-put"
    with patch("app.routers.attachments.generate_presigned_upload_url", return_value=mock_url) as mock_presign:
        r1 = client.post(
            "/api/attachments/presigned-url",
            json={"ticket_id": tid, "filename": "error log.png", "content_type": "image/png"},
        )
        assert r1.status_code == 201
        d1 = r1.json()
        assert d1["presigned_url"] == mock_url
        assert d1["file_key"].startswith(f"attachments/{tid}/")
        assert d1["file_key"].endswith("error_log.png")

        r2 = client.post(
            f"/api/tickets/{tid}/attachments/presign",
            json={"filename": "trace.txt", "content_type": "text/plain"},
        )
        assert r2.status_code == 201
        assert mock_presign.call_count == 2

    for path in (f"/api/attachments/{tid}", f"/api/tickets/{tid}/attachments"):
        listed = client.get(path)
        assert listed.status_code == 200
        assert len(listed.json()) == 2

    missing = client.post(
        "/api/attachments/presigned-url",
        json={"ticket_id": "missing-id", "filename": "x.png", "content_type": "image/png"},
    )
    assert missing.status_code == 404
    assert client.get("/api/attachments/missing-id").status_code == 404
