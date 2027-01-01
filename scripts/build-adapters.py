#!/usr/bin/env python3
"""Build every file in adapters/ from skills/draft-qa-gate/SKILL.md.

Usage:
    python3 scripts/build-adapters.py           write the adapters
    python3 scripts/build-adapters.py --check   exit 1 if any adapter is stale

Python 3 standard library only.

How it works
    Each "##" section of SKILL.md is rendered in one of three ways:

    full   the section as written
    Brief  the first sentence of each bullet and paragraph, with an optional
           limit on bullets or paragraphs, and tables reduced to their first column
    skip   left out on purpose

    PLANS lists the choice for every section and adapter. The build stops if a
    planned section is missing from SKILL.md, or if SKILL.md has a section that
    the plan doesn't mention. Put the rule in the first sentence of a bullet and
    the explanation after it, because the compact adapter keeps only the first.

    Adapters are used without the rest of the skill folder, so sentences that
    link to bundled files are removed and links to headings become plain titles.
"""

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = Path("skills/draft-qa-gate/SKILL.md")
TITLE = "Draft QA Gate"

FULL, SKIP = "full", "skip"


@dataclass(frozen=True)
class Brief:
    """Shorten a section. Put the most important bullets first in SKILL.md."""

    items: int = 99  # bullets to keep in each list
    paragraphs: int = 99  # paragraphs to keep under each heading
    without: tuple = ()  # "###" subsections to leave out


# Section title: (Cursor rule, AGENTS.md, system prompt)
PLANS = {
    "When to run it": (FULL, FULL, Brief(paragraphs=2)),
    "The gate": (FULL, FULL, SKIP),
    "1. Load the rules": (FULL, FULL, Brief(items=2)),
    "2. Run the checklist": (FULL, FULL, Brief(items=4)),
    "Sound human, professional and courteous": (
        FULL,
        Brief(without=("Warm cold outreach",)),
        Brief(
            without=(
                "Do",
                "Don't",
                "More patterns to look for",
                "Warm cold outreach",
                "Courtesy in forums and communities",
            )
        ),
    ),
    "3. Get an independent review": (FULL, FULL, Brief(items=0, paragraphs=3)),
    "4. Show the result": (FULL, FULL, Brief(items=0, paragraphs=2)),
    "5. Brief helpers and sub-agents": (FULL, SKIP, SKIP),
    # A pasted prompt usually can't read files. The README says to paste rules in.
    "Add your own rules": (FULL, Brief(), SKIP),
}

# Parts that every adapter must contain, so a renamed label can't drop out quietly.
REQUIRED_PARTS = (
    "Checklists by draft type",
    "AI tells and how to fix them",
    "Cold outreach and direct messages",
    "Email and replies",
    "Support replies",
    "Forum and community replies",
    "Social posts",
    "Pull request descriptions",
    "Release notes",
    "Team chat updates",
    "Scripts and video",
    "Offers, pricing and business ideas",
    "Websites and app screens",
    "Goal",
    "Rules",
    "Facts and links",
    "Repetition across a batch",
    "Tone",
    "Privacy and compliance",
    "Mechanics",
    "The user test",
)

# Character budget for the compact adapter, which should stay around 1,500 tokens.
# No tokenizer ships with Python.
COMPACT_MAX_CHARS = 6400

SENTENCE_END = re.compile(r"(?<=[.!?])[\"”)*]*\s+(?=[\"“(*`]*[A-Z])")
BULLET = re.compile(r"^(\s*(?:[-*]|\d+\.)\s+)(.*)$")


class BuildError(Exception):
    """SKILL.md can't be turned into complete adapters."""


def parse_skill(text):
    """Return (description, preamble, {section title: body})."""
    match = re.match(r"---\n(.*?)\n---\n(.*)\Z", text, re.S)
    if not match:
        raise BuildError("SKILL.md has no frontmatter")
    description = re.search(r"^description: (\S.*)$", match.group(1), re.M)
    if not description:
        raise BuildError("SKILL.md has no one-line description")

    preamble, sections, current, fenced = [], {}, None, False
    for line in match.group(2).strip().splitlines():
        if line.startswith("```"):
            fenced = not fenced
        if line.startswith("## ") and not fenced:
            current = line[3:].strip()
            if current in sections:
                raise BuildError(f"SKILL.md has two sections called {current!r}")
            sections[current] = []
        elif current is None:
            preamble.append(line)
        else:
            sections[current].append(line)

    if not preamble or preamble[0] != f"# {TITLE}":
        raise BuildError(f"SKILL.md must start with '# {TITLE}'")
    planned = {t for modes in PLANS.values() for m in modes if isinstance(m, Brief)
               for t in m.without}
    lost = [t for t in sorted(planned) if f"\n### {t}\n" not in text]
    if lost:
        raise BuildError(f"required subsections missing from SKILL.md: {lost}")
    missing = [name for name in PLANS if name not in sections]
    if missing:
        raise BuildError(f"required sections missing from SKILL.md: {missing}")
    unplanned = [name for name in sections if name not in PLANS]
    if unplanned:
        raise BuildError(f"add these SKILL.md sections to PLANS: {unplanned}")
    bodies = {name: "\n".join(body).strip() for name, body in sections.items()}
    empty = [name for name, body in bodies.items() if not body]
    if empty:
        raise BuildError(f"empty sections in SKILL.md: {empty}")
    return description.group(1), "\n".join(preamble[1:]).strip(), bodies


def sentences(text):
    """Split text into sentences, but not inside quotes or parentheses."""
    parts, start = [], 0
    for match in SENTENCE_END.finditer(text):
        so_far = text[start:match.end()]
        if so_far.count('"') % 2 or so_far.count("(") > so_far.count(")"):
            continue
        if re.fullmatch(r"\*\*[^*]+\*\*\s*", so_far):
            continue  # a bold lead-in belongs with the sentence after it
        parts.append(text[start:match.end()].rstrip())
        start = match.end()
    parts.append(text[start:])
    return parts


def standalone(text):
    """Remove references that only work inside the skill folder."""
    lines = []
    for line in text.splitlines():
        if "](references/" in line:
            marker = BULLET.match(line)
            prefix, content = marker.groups() if marker else ("", line)
            kept = [s for s in sentences(content) if "](references/" not in s]
            line = prefix + " ".join(kept) if kept else ""
        lines.append(re.sub(r"\[([^\]]+)\]\(#[^)]+\)", r'"\1"', line))
    return "\n".join(lines)


def brief(text, plan):
    """Keep the first sentence of each paragraph and of the first few bullets."""
    blocks = []
    skipping = fenced = intro_cut = False
    count = paragraphs = 0
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.startswith("```"):
            fenced = not fenced
            continue
        if fenced or not line.strip():
            continue
        if line.startswith("#"):
            skipping = line.lstrip("# ").strip() in plan.without
            count = paragraphs = 0
            intro_cut = False
            if not skipping:
                blocks.append(line)
            continue
        if skipping or line.startswith((">", "| ---")):
            continue
        if line.startswith("|"):
            if index + 1 < len(lines) and lines[index + 1].startswith("| ---"):
                blocks.append("Look for:")
                continue
            cell = line.strip("|").split("|")[0].strip()
            blocks[-1] += (" " if blocks[-1].endswith(":") else "; ") + cell
            continue
        marker = BULLET.match(line)
        if marker:
            count += 1
            if intro_cut:
                continue
            if count <= plan.items and paragraphs <= plan.paragraphs:
                blocks.append(marker.group(1) + sentences(marker.group(2))[0])
        else:
            count = 0
            paragraphs += 1
            if paragraphs > plan.paragraphs:
                continue
            first = sentences(line)[0]
            # If the words that introduce a list are cut, the list goes too.
            intro_cut = line.endswith(":") and first != line
            if plan.items == 0 and first.endswith(":"):
                first = first[:-1] + "."
            blocks.append(first)
    return join_blocks(blocks)


def join_blocks(blocks):
    """Join lines, with a blank line around everything except list items."""
    out = []
    for block in blocks:
        both_items = out and BULLET.match(out[-1]) and BULLET.match(block)
        if out and not both_items:
            out.append("")
        out.append(block)
    return "\n".join(out)


def one_line_checklists(text):
    """Turn a bold label and its bullets into one paragraph."""
    return re.sub(
        r"(?m)^(\*\*[^*\n]+\*\*)\n\n((?:- .*(?:\n|\Z))+)",
        lambda m: m.group(1)[:-2] + ":** "
        + " ".join(item[2:] for item in m.group(2).splitlines()) + "\n",
        text,
    )


def render(sections, preamble, column):
    parts = [f"# {TITLE}", standalone(preamble)]
    for title, modes in PLANS.items():
        mode = modes[column]
        if mode == SKIP:
            continue
        body = standalone(sections[title])
        parts += [f"## {title}", body if mode == FULL else brief(body, mode)]
    text = re.sub(r"\n{3,}", "\n\n", "\n\n".join(parts)).strip() + "\n"
    return text


# Rules that must survive even in the shortest adapter.
REQUIRED_RULES = (
    "does not authorize sending",
    "no price",
    "full card number",
    "bans AI-written",
    "tell the user if it was theirs",
    "one-time sign-in",
    "tell the user in one line that it was a self-review",
)


def check_adapter(name, text):
    """Fail if an adapter is incomplete or points at something its user lacks."""
    absent = [rule for rule in REQUIRED_RULES if rule.lower() not in text.lower()]
    if absent:
        raise BuildError(f"{name} is missing required rules: {absent}")
    lost = [
        part
        for part in REQUIRED_PARTS
        if not re.search(rf"(?m)^(#+ |\*\*){re.escape(part)}(\*\*$|:\*\* \S|$)", text)
    ]
    if lost:
        raise BuildError(f"{name} is missing required parts: {lost}")
    relative = re.findall(r"\]\((?!https://)[^)]*\)", text)
    if relative:
        raise BuildError(f"{name} has links that need the repository: {relative}")
    headings = set(re.findall(r"(?m)^#+ (.+)$", text))
    for title in re.findall(r"(?:See|Use) \"([^\"]+)\"", text):
        if title not in headings:
            raise BuildError(f"{name} mentions a missing section: {title!r}")


def build(skill_text):
    """Return {relative path: content} for every adapter."""
    description, preamble, sections = parse_skill(skill_text)
    note = (
        "<!-- Generated from skills/draft-qa-gate/SKILL.md in "
        "https://github.com/galleyread/draft-qa-gate. MIT License. -->"
    )

    cursor = (
        f"---\ndescription: {description}\nglobs:\nalwaysApply: false\n---\n\n"
        f"{note}\n\n{render(sections, preamble, 0)}"
    )

    # One heading level down, so it sits inside an existing AGENTS.md.
    agents_body = re.sub(r"(?m)^(#+ )", r"#\1", render(sections, preamble, 1))
    agents = (
        f"<!-- draft-qa-gate:start -->\n{note}\n\n"
        f"{agents_body}\n<!-- draft-qa-gate:end -->\n"
    )

    compact = one_line_checklists(render(sections, preamble, 2))
    if len(compact) > COMPACT_MAX_CHARS:
        raise BuildError(
            f"system-prompt.md is {len(compact)} characters; "
            f"the limit is {COMPACT_MAX_CHARS}"
        )

    adapters = {
        "adapters/cursor/draft-qa-gate.mdc": cursor,
        "adapters/AGENTS.md": agents,
        "adapters/system-prompt.md": compact,
    }
    for name, text in adapters.items():
        check_adapter(name, text)
    return adapters


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build adapters from SKILL.md.")
    parser.add_argument(
        "--check", action="store_true", help="fail if an adapter is out of date"
    )
    args = parser.parse_args(argv)

    try:
        adapters = build((ROOT / SKILL).read_text(encoding="utf-8"))
    except (BuildError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    stale = []
    for name, text in adapters.items():
        path = ROOT / name
        current = path.read_text(encoding="utf-8") if path.is_file() else None
        if args.check:
            if current != text:
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print(f"wrote {name} ({len(text):,} characters)")
    if stale:
        print("out of date: " + ", ".join(stale), file=sys.stderr)
        print("run: python3 scripts/build-adapters.py", file=sys.stderr)
        return 1
    if args.check:
        print("adapters match SKILL.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
