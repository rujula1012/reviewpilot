from app.config import (
    GITHUB_INSTALLATION_ID,
    GITHUB_REPOSITORY
)

from app.github import (
    get_installation_token,
    get_pull_request,
    get_pull_request_files
)

from app.diff import parse_added_lines
from app.review import review_diff


def review_pull_request(
    repository: str,
    pr_number: int,
    installation_id: int
) -> dict:

    # Verify repository authorization
    if repository != GITHUB_REPOSITORY:
        raise ValueError("Unauthorized repository")

    if installation_id != int(GITHUB_INSTALLATION_ID):
        raise ValueError("Unauthorized installation")

    token = get_installation_token(installation_id)

    # Fetch pull request details
    pr = get_pull_request(
        repository,
        pr_number,
        token
    )

    if pr["state"] != "open":
        raise ValueError("Pull request is not open")

    head_sha = pr["head"]["sha"]
    base_sha = pr["base"]["sha"]

    # Retrieve changed files
    files = get_pull_request_files(
        repository,
        pr_number,
        token
    )

    findings = []
    skipped_files = []
    reviewed_files = 0

    for file in files:

        filename = file["filename"]
        patch = file.get("patch")

        if not filename.endswith(".py"):
            skipped_files.append(filename)
            continue

        if not patch or file["status"] == "removed":
            skipped_files.append(filename)
            continue

        try:
            added_lines = parse_added_lines(patch)

            if len(added_lines) != file["additions"]:
                skipped_files.append(filename)
                continue

        except ValueError:
            skipped_files.append(filename)
            continue

        output = review_diff(patch)

        reviewed_files += 1

        for finding in output.findings:

            findings.append({
                "path": filename,
                **finding.model_dump()
            })

    # Confirm the PR did not change during analysis
    latest_pr = get_pull_request(
        repository,
        pr_number,
        token
    )

    if (
        latest_pr["state"] != "open"
        or latest_pr["head"]["sha"] != head_sha
        or latest_pr["base"]["sha"] != base_sha
    ):
        raise ValueError("Pull request changed during review")

    return {
        "repository": repository,
        "pr_number": pr_number,
        "commit_id": head_sha,
        "review_mode": "rules",
        "changed_files": pr["changed_files"],
        "reviewed_files": reviewed_files,
        "skipped_files": skipped_files,
        "partial_coverage": (
            bool(skipped_files)
            or len(files) != pr["changed_files"]
        ),
        "total_findings": len(findings),
        "findings": findings
    }