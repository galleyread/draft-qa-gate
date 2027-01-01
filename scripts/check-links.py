#!/usr/bin/env python3
"""Check relative links and heading anchors in the repository's Markdown.

Usage: python3 scripts/check-links.py
Python 3 standard library only. It makes no network requests. External links are
checked separately in CI.
"""

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
SKIP = {".git", ".tmp", "node_modules"}
INLINE = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
REFERENCE = re.compile(r"^\[[^\]]+\]:\s*<?([^\s>]+)>?")


def prose(path):
    """Yield (line number, text) outside fenced code blocks."""
    fence = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        mark = re.match(r"[\s>]*(`{3,}|~{3,})", line)
        if mark:
            if fence is None:
                fence = mark.group(1)
            elif mark.group(1).startswith(fence):
                fence = None
            continue
        if fence is None:
            yield number, line


def anchors(path):
    """Return the heading anchors GitHub creates for a file."""
    found, counts = set(), {}
    for _, line in prose(path):
        heading = re.match(r"#{1,6}\s+(.*?)\s*#*$", line)
        if not heading:
            continue
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading.group(1))
        slug = re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        found.add(f"{slug}-{count}" if count else slug)
    return found


def check(path):
    errors = []
    for number, line in prose(path):
        line = re.sub(r"`[^`]*`", "", line)
        for link in INLINE.findall(line) + REFERENCE.findall(line):
            if re.match(r"[a-z][a-z0-9+.-]*:", link):
                continue
            file_part, _, anchor = link.partition("#")
            target = (path.parent / unquote(file_part)).resolve() if file_part else path
            where = f"{path.relative_to(ROOT)}:{number}"
            if not target.is_relative_to(ROOT) or not target.exists():
                errors.append(f"{where}: no such file: {link}")
            elif anchor and target.suffix == ".md" and anchor not in anchors(target):
                errors.append(f"{where}: no such heading: {link}")
    return errors


def main():
    files = sorted(
        path
        for pattern in ("*.md", "*.mdc")
        for path in ROOT.rglob(pattern)
        if not SKIP & set(path.relative_to(ROOT).parts)
    )
    errors = [error for path in files for error in check(path)]
    for error in errors:
        print(error, file=sys.stderr)
    if not errors:
        print(f"relative links and anchors are good in {len(files)} files")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
