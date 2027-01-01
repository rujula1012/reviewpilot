
import json

from fastapi.testclient import TestClient

import app.main as main


client = TestClient(main.app)


def valid_payload():
    return {
        "action": "opened",
        "number": 1,
        "repository": {
            "full_name": "rujula1012/reviewpilot-testbed"
        },
        "installation": {
            "id": 12345
        }
    }


def test_invalid_signature():
    response = client.post(
        "/webhook",
        content=json.dumps(valid_payload()),
        headers={
            "X-Hub-Signature-256": "sha256=invalid",
            "X-GitHub-Event": "pull_request"
        }
    )

    assert response.status_code == 401


def test_oversized_payload():
    response = client.post(
        "/webhook",
        content=b"x" * (main.MAX_WEBHOOK_BYTES + 1),
        headers={
            "X-Hub-Signature-256": "sha256=invalid",
            "X-GitHub-Event": "pull_request"
        }
    )

    assert response.status_code == 413


def test_malformed_json(monkeypatch):
    monkeypatch.setattr(
        main,
        "verify_webhook_signature",
        lambda payload, signature: True
    )

    response = client.post(
        "/webhook",
        content=b"{invalid json",
        headers={
            "X-Hub-Signature-256": "sha256=test",
            "X-GitHub-Event": "pull_request"
        }
    )

    assert response.status_code == 400


def test_invalid_payload_structure(monkeypatch):
    monkeypatch.setattr(
        main,
        "verify_webhook_signature",
        lambda payload, signature: True
    )

    response = client.post(
        "/webhook",
        content=json.dumps({
            "action": "opened",
            "number": -1
        }),
        headers={
            "X-Hub-Signature-256": "sha256=test",
            "X-GitHub-Event": "pull_request"
        }
    )

    assert response.status_code == 400


def test_unsupported_event(monkeypatch):
    monkeypatch.setattr(
        main,
        "verify_webhook_signature",
        lambda payload, signature: True
    )

    response = client.post(
        "/webhook",
        content=b"{}",
        headers={
            "X-Hub-Signature-256": "sha256=test",
            "X-GitHub-Event": "push"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "ignored"
