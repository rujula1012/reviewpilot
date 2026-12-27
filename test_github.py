
from app.github import (
    get_installation_token,
    get_pull_request,
    get_pull_request_files
)

from app.config import GITHUB_INSTALLATION_ID


def main():

    installation_id = int(GITHUB_INSTALLATION_ID)

    repository = "rujula1012/reviewpilot-testbed"
    pr_number = 1

    token = get_installation_token(installation_id)

    print("Authentication successful!")

    pr = get_pull_request(
        repository,
        pr_number,
        token
    )

    print("\n--- Pull Request Details ---")

    print("Title:", pr["title"])
    print("Author:", pr["user"]["login"])
    print("State:", pr["state"])
    print("Description:", pr["body"])
    print("Source branch:", pr["head"]["ref"])
    print("Target branch:", pr["base"]["ref"])
    print("Changed files:", pr["changed_files"])
    print("Additions:", pr["additions"])
    print("Deletions:", pr["deletions"])

    files = get_pull_request_files(
        repository,
        pr_number,
        token
    )

    print("\n--- Changed Files ---")

    for file in files:

        print("\n" + "=" * 50)

        print("Filename:", file["filename"])
        print("Status:", file["status"])
        print("Additions:", file["additions"])
        print("Deletions:", file["deletions"])
        print("Total changes:", file["changes"])

        print("\nCode Diff:")

        print(
            file.get("patch", "No patch available")
        )

    print("\nTotal files retrieved:", len(files))


if __name__ == "__main__":
    main()
