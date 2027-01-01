
from pydantic import ValidationError

from app.webhook_schemas import PullRequestWebhookPayload


valid_payload = {
    "action": "opened",
    "number": 1,
    "repository": {
        "full_name": "rujula1012/reviewpilot-testbed"
    },
    "installation": {
        "id": 12345
    }
}


# Test valid payload
payload = PullRequestWebhookPayload.model_validate(
    valid_payload
)

print("Valid payload accepted!")
print("Repository:", payload.repository.full_name)
print("Installation:", payload.installation.id)


# Test invalid payload
invalid_payload = {
    "action": "opened",
    "number": -1,
    "repository": {
        "full_name": "invalid"
    },
    "installation": {
        "id": -5
    }
}

try:
    PullRequestWebhookPayload.model_validate(
        invalid_payload
    )
    print("ERROR: Invalid payload was accepted!")

except ValidationError:
    print("Invalid payload rejected successfully!")
