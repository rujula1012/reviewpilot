import httpx
import time
import jwt

from app.config import (
    GITHUB_APP_ID,
    GITHUB_PRIVATE_KEY_PATH
)


def generate_jwt() -> str:

    if not GITHUB_APP_ID or not GITHUB_PRIVATE_KEY_PATH:
        raise ValueError("GitHub App configuration is missing")

    with open(GITHUB_PRIVATE_KEY_PATH, "r") as file:
        private_key = file.read()

    current_time = int(time.time())

    payload = {
        "iat": current_time - 60,
        "exp": current_time + 540,
        "iss": GITHUB_APP_ID
    }

    token = jwt.encode(
        payload,
        private_key,
        algorithm="RS256"
    )

    return token


def get_installation_token(installation_id: int) -> str:

    jwt_token = generate_jwt()

    url = (
        f"https://api.github.com/app/installations/"
        f"{installation_id}/access_tokens"
    )

    headers = {
        "Authorization": f"Bearer {jwt_token}",
        "Accept": "application/vnd.github+json"
    }

    response = httpx.post(
        url,
        headers=headers,
        timeout=30.0
    )

    response.raise_for_status()

    data = response.json()

    return data["token"]


def get_pull_request(
    repository: str,
    pr_number: int,
    token: str
) -> dict:

    url = (
        f"https://api.github.com/repos/"
        f"{repository}/pulls/{pr_number}"
    )

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json"
    }

    response = httpx.get(
        url,
        headers=headers,
        timeout=30.0
    )

    response.raise_for_status()

    return response.json()

def get_pull_request_files(
    repository: str,
    pr_number: int,
    token: str
) -> list[dict]:

    url = (
        f"https://api.github.com/repos/"
        f"{repository}/pulls/{pr_number}/files"
    )

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json"
    }

    all_files = []
    page = 1

    with httpx.Client(
        headers=headers,
        timeout=30.0
    ) as client:

        while True:

            response = client.get(
                url,
                params={
                    "per_page": 100,
                    "page": page
                }
            )

            response.raise_for_status()

            files = response.json()

            all_files.extend(files)

            if len(files) < 100:
                break

            page += 1

    return all_files


def create_review_comment(
    repository: str,
    pr_number: int,
    token: str,
    commit_id: str,
    path: str,
    line: int,
    body: str,
    side: str = "RIGHT"
) -> dict:

    url = (
        f"https://api.github.com/repos/"
        f"{repository}/pulls/{pr_number}/comments"
    )

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json"
    }

    payload = {
        "body": body,
        "commit_id": commit_id,
        "path": path,
        "line": line,
        "side": side
    }

    response = httpx.post(
        url,
        headers=headers,
        json=payload,
        timeout=30.0
    )

    response.raise_for_status()

    return response.json()
