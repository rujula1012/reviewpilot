import re

from app.diff import parse_added_lines
from app.schemas import Finding, ReviewOutput


def validate_findings(
    output: ReviewOutput,
    patch: str,
    evidence_ids: set[str] | None = None
) -> ReviewOutput:

    added_lines = parse_added_lines(patch)
    allowed_evidence = evidence_ids or set()

    valid_findings = []
    seen_lines = set()

    for finding in output.findings:

        if finding.line not in added_lines:
            continue

        if not added_lines[finding.line].strip():
            continue

        if finding.line in seen_lines:
            continue

        if not set(finding.evidence_ids).issubset(
            allowed_evidence
        ):
            continue

        valid_findings.append(finding)
        seen_lines.add(finding.line)

    return ReviewOutput(findings=valid_findings)


def review_diff(patch: str) -> ReviewOutput:

    added_lines = parse_added_lines(patch)

    findings = []

    for line_number, code in added_lines.items():

        if re.search(
            r"\bsum\s*\(\s*(\w+)\s*\)"
            r"\s*/\s*len\s*\(\s*\1\s*\)",
            code
        ):

            findings.append(
                Finding(
                    line=line_number,
                    category="bug",
                    severity="medium",
                    title="Potential division by zero",
                    explanation=(
                        "If the collection is empty, "
                        "its length is zero and division "
                        "may raise a ZeroDivisionError."
                    ),
                    suggestion=(
                        "Check whether the collection "
                        "is empty before dividing."
                    ),
                    evidence_ids=[]
                )
            )

        if len(findings) >= 5:
            break

    output = ReviewOutput(findings=findings)

    return validate_findings(output, patch)