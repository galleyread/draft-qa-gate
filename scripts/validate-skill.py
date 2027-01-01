#!/usr/bin/env python3
"""Check every skill in skills/ against the Agent Skills specification.

Spec: https://agentskills.io/specification
Usage: python3 scripts/validate-skill.py
Python 3 standard library only.

To avoid a YAML dependency, this reads the simple subset that SKILL.md uses:
one "key: value" per line, plus an indented map under "metadata". Anything else
is reported as an error.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
MAX_LINES = 500


def parse_value(raw, key, errors):
    """Return a string, or report syntax that a YAML parser could read differently."""
    raw = raw.strip()
    quoted = re.fullmatch(r'"([^"\\]*)"|\'([^\']*)\'', raw)
    if quoted:
        return quoted.group(1) if quoted.group(1) is not None else quoted.group(2)
    if re.match(r"[\[\]{}>|*&!%@`\"'#,?-]", raw) or ": " in raw or " #" in raw \
            or raw.endswith(":"):
        errors.append(f"{key}: put this value in quotes, or simplify it")
    elif re.fullmatch(r"(?i)true|false|yes|no|on|off|null|~|[-+.\d]+", raw):
        errors.append(f"{key}: put quotes around this value so YAML reads it as text")
    return raw


def parse_frontmatter(text, errors):
    match = re.match(r"---\n(.*?)\n---\n(.*)\Z", text, re.S)
    if not match:
        errors.append("must start with frontmatter between --- lines")
        return {}, ""
    fields, parent = {}, None
    for line in match.group(1).splitlines():
        if not line.strip():
            continue
        pair = re.fullmatch(r"( *)([A-Za-z][\w.-]*):(?: +(.*))?", line)
        if not pair:
            errors.append(f"can't read this frontmatter line: {line!r}")
            continue
        indent, key, raw = pair.groups()
        if indent:
            if parent != "metadata":
                errors.append(f"unexpected indentation: {line!r}")
            else:
                fields["metadata"][key] = parse_value(raw or "", key, errors)
            continue
        if key in fields:
            errors.append(f"{key} appears twice")
        parent = key
        if key == "metadata":
            fields[key] = {}
            if raw:
                errors.append("metadata must be an indented map")
        else:
            fields[key] = parse_value(raw or "", key, errors)
    return fields, match.group(2)


def validate(folder):
    path = folder / "SKILL.md"
    if not path.is_file():
        return ["SKILL.md is missing"]
    errors = []
    text = path.read_text(encoding="utf-8")
    fields, body = parse_frontmatter(text, errors)

    for key in sorted(set(fields) - FIELDS):
        errors.append(f"{key} is not a field in the specification")

    name = fields.get("name", "")
    if not 1 <= len(name) <= 64:
        errors.append("name must be 1 to 64 characters")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        errors.append("name may use only a-z, 0-9 and single hyphens between them")
    if name != folder.name:
        errors.append(f"name must match its folder, {folder.name!r}")

    if not 1 <= len(fields.get("description", "")) <= 1024:
        errors.append("description must be 1 to 1,024 characters")
    if "compatibility" in fields and not 1 <= len(fields["compatibility"]) <= 500:
        errors.append("compatibility must be 1 to 500 characters")
    for key in ("license", "allowed-tools"):
        if key in fields and not fields[key]:
            errors.append(f"{key} is empty")

    if not body.strip():
        errors.append("there are no instructions after the frontmatter")
    lines = len(text.splitlines())
    if lines >= MAX_LINES:
        errors.append(f"{lines} lines; keep it under {MAX_LINES}")
    return errors


def main():
    folders = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    if not folders:
        print("no skills found", file=sys.stderr)
        return 1
    failed = False
    for folder in folders:
        errors = validate(folder)
        for error in errors:
            print(f"skills/{folder.name}/SKILL.md: {error}", file=sys.stderr)
        failed = failed or bool(errors)
        if not errors:
            print(f"skills/{folder.name}/SKILL.md matches the specification")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
