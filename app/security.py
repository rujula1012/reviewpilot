
import hashlib
import hmac

from app.config import GITHUB_WEBHOOK_SECRET


def verify_webhook_signature(
    payload: bytes,
    signature: str | None
) -> bool:

    if not signature or not GITHUB_WEBHOOK_SECRET:
        return False

    expected_signature = "sha256=" + hmac.new(
        key=GITHUB_WEBHOOK_SECRET.encode("utf-8"),
        msg=payload,
        digestmod=hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(
        expected_signature,
        signature
    )
