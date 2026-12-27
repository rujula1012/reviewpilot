
from fastapi import FastAPI, Request, HTTPException

from app.security import verify_webhook_signature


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

    payload = await request.body()

    signature = request.headers.get(
        "X-Hub-Signature-256"
    )

    if not verify_webhook_signature(payload, signature):
        raise HTTPException(
            status_code=401,
            detail="Invalid webhook signature"
        )

    event = request.headers.get("X-GitHub-Event")

    data = await request.json()

    if event != "pull_request":
        return {
            "status": "ignored",
            "event": event
        }

    action = data.get("action")

    if action not in ["opened", "synchronize", "reopened"]:
        return {
            "status": "ignored",
            "action": action
        }

    repository = data["repository"]["full_name"]
    pr_number = data["number"]
    installation_id = data["installation"]["id"]

    print(f"Event: {event}")
    print(f"Action: {action}")
    print(f"Repository: {repository}")
    print(f"PR Number: {pr_number}")
    print(f"Installation ID: {installation_id}")

    return {
        "status": "received",
        "event": event,
        "action": action,
        "repository": repository,
        "pr_number": pr_number
    }
