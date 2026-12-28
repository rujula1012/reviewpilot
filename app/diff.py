import re

HUNK_PATTERN = re.compile(
    r"^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@"
)


def parse_added_lines(patch: str | None) -> dict[int, str]:

    if not patch:
        return {}

    added_lines = {}
    new_line = None
    old_remaining = 0
    new_remaining = 0

    for line in patch.splitlines():

        match = HUNK_PATTERN.match(line)

        if match:
            if old_remaining or new_remaining:
                raise ValueError("Incomplete diff hunk")

            old_remaining = int(match.group(1) or 1)
            new_line = int(match.group(2))
            new_remaining = int(match.group(3) or 1)

            continue

        if new_line is None:
            raise ValueError("Invalid diff")

        if line.startswith("+"):
            added_lines[new_line] = line[1:]
            new_line += 1
            new_remaining -= 1

        elif line.startswith("-"):
            old_remaining -= 1

        elif line.startswith(" "):
            new_line += 1
            new_remaining -= 1
            old_remaining -= 1

        elif line == r"\ No newline at end of file":
            continue

        else:
            raise ValueError("Malformed diff")

        if old_remaining < 0 or new_remaining < 0:
            raise ValueError("Invalid diff line count")

    if old_remaining or new_remaining:
        raise ValueError("Incomplete diff")

    return added_lines