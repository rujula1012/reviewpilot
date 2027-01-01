
import json

from fastapi import FastAPI, Request, HTTPException
from pydantic import ValidationError

from app.security import verify_webhook_signature
from app.webhook_schemas import (
    PullRequestWebhookPayload,
    SUPPORTED_ACTIONS
)


MAX_WEBHOOK_BYTES = 1_000_000  # 1 MB


app = FastAPI(
    title="ReviewPilot API",
    description="Context-aware AI code review engine",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to ReviewPilot"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "reviewpilot"
    }


@app.post("/webhook")
async def github_webhook(request: Request):

    # 1. Check declared request size
    content_length = request.headers.get("content-length")

    if content_length is not None:
        try:
            declared_size = int(content_length)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid Content-Length"
            )

        if declared_size < 0:
            raise HTTPException(
                status_code=400,
                detail="Invalid Content-Length"
            )

        if declared_size > MAX_WEBHOOK_BYTES:
            raise HTTPException(
                status_code=413,
                detail="Webhook payload too large"
            )

    # 2. Enforce actual request size while streaming
    body = bytearray()

    async for chunk in request.stream():
        body.extend(chunk)

        if len(body) > MAX_WEBHOOK_BYTES:
            raise HTTPException(
                status_code=413,
                detail="Webhook payload too large"
            )

    payload = bytes(body)

    # 3. Verify GitHub signature
    signature = request.headers.get(
        "X-Hub-Signature-256"
    )

    if not verify_webhook_signature(payload, signature):
        raise HTTPException(
            status_code=401,
            detail="Invalid webhook signature"
        )

    # 4. Check event type
    event = request.headers.get("X-GitHub-Event")

    if event != "pull_request":
        return {
            "status": "ignored",
            "event": event
        }

    # 5. Parse JSON safely
    try:
        data = json.loads(payload)

    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON payload"
        )

    # 6. Validate payload structure
    try:
        validated = PullRequestWebhookPayload.model_validate(
            data
        )

    except ValidationError:
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook payload"
        )

    # 7. Ignore unsupported actions
    if validated.action not in SUPPORTED_ACTIONS:
        return {
            "status": "ignored",
            "action": validated.action
        }

    # 8. Extract validated information
    repository = validated.repository.full_name
    pr_number = validated.number
    installation_id = validated.installation.id

    delivery_id = request.headers.get(
        "X-GitHub-Delivery"
    )

    print("Verified pull request webhook received")
    print(f"Action: {validated.action}")
    print(f"Delivery ID present: {bool(delivery_id)}")

    return {
        "status": "received",
        "event": event,
        "action": validated.action,
        "repository": repository,
        "pr_number": pr_number,
        "installation_id": installation_id
    }
