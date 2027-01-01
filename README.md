# Draft QA Gate

**Your AI agent reviews and fixes its own drafts before you see them.**

[![CI](https://github.com/galleyread/draft-qa-gate/actions/workflows/ci.yml/badge.svg)](https://github.com/galleyread/draft-qa-gate/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Before:** the draft an agent might hand you

> 🚀 This PR introduces a robust and comprehensive overhaul of our retry logic, significantly improving performance! ✅ Fully tested ✅ No breaking changes

**After:** the same draft, once it has been through the gate

> A mistyped station ID took 31 seconds to fail because we retried every error. Now we retry only timeouts and 5xx responses.
>
> **Please check:** 429 responses used to be retried and now aren't. Should they be?
>
> **Testing:** 14 tests pass. I haven't run this against the live service.

The gate looked for support for "fully tested" and "no breaking changes", and didn't find any. This is a shortened version of a fictional [example](examples/pr-description.md) that lists the facts the writer had.

## Quickstart

1. Install it for Claude Code. [Other tools](#install) are below.

   ```bash
   curl -fsSL https://raw.githubusercontent.com/galleyread/draft-qa-gate/main/install.sh | bash
   ```

2. Ask for a draft:

   ```text
   Write a PR description for this branch. Run draft-qa-gate before you show it to me.
   ```

3. To make it a habit, add this line to the instruction file your project already uses, usually `CLAUDE.md` or `AGENTS.md`:

   ```text
   Before showing me any draft that I will send or publish, run the draft-qa-gate skill and fix what it finds.
   ```

It's plain Markdown. Nothing runs in the background, and there's no account to create.

## What it does

- **Fixes problems** and shows you the corrected draft, without a list of its flaws.
- **Checks facts and links.** A claim needs a source, or it comes out.
- **Compares a batch**, so ten messages don't share one opener.
- **Removes AI tells** such as stock openers, inflated words and fake enthusiasm.
- **Gets a second opinion** on anything that will reach real people, if your tool can start another agent.
- **Leaves sending and publishing to you.** Passing the gate is not permission to send.

## Examples

| Draft | One thing the gate caught |
| --- | --- |
| [Email reply](examples/email.md) | The total was wrong |
| [Cold outreach](examples/cold-outreach.md) | The compliment could have gone to anyone |
| [Forum reply](examples/forum-reply.md) | The writer recommended a product they work on without saying so |
| [Social post](examples/social-post.md) | The announcement left out the news |
| [Support reply](examples/support-reply.md) | It asked for a full card number |
| [PR description](examples/pr-description.md) | "No breaking changes" wasn't true |
| [Release notes](examples/release-notes.md) | A breaking change was buried |
| [Slack update](examples/slack-update.md) | A guess was written as fact |

All eight are fictional, and were written to show what the rules ask for.

## Install

The commands work on macOS, Linux, WSL and Git Bash. Run project commands from the project's root folder.

| Tool | For all projects | For one project |
| --- | --- | --- |
| [Claude Code](#claude-code) | Skill | Skill |
| [Cursor](#cursor) | Skill | Rule, `AGENTS.md` or skill |
| [OpenAI Codex](#openai-codex-and-other-agentsmd-agents) | Skill or `AGENTS.md` | Skill or `AGENTS.md` |
| [Windsurf](#windsurf) | Skill | Skill or `AGENTS.md` |
| [Anything else](#any-other-tool) | System prompt | System prompt |

Use the skill where you can. An agent loads it only when it's needed, while `AGENTS.md` is read in every session.

### Claude Code

For all your projects, in `~/.claude/skills`:

```bash
curl -fsSL https://raw.githubusercontent.com/galleyread/draft-qa-gate/main/install.sh | bash
```

For one project, in `.claude/skills`:

```bash
curl -fsSL https://raw.githubusercontent.com/galleyread/draft-qa-gate/main/install.sh | bash -s -- --project
```

Type `/draft-qa-gate` to run it. If it doesn't appear, run `/reload-skills`. ([Claude Code docs](https://code.claude.com/docs/en/skills))

### Cursor

Cursor's documentation now calls it Grok Build. The `.cursor` folders still work.

**As a project rule.** The agent loads it when a task matches its description:

```bash
mkdir -p .cursor/rules && if [ -e .cursor/rules/draft-qa-gate.mdc ]; then echo 'Cursor rule already exists'; else curl -fsSL https://raw.githubusercontent.com/galleyread/draft-qa-gate/main/adapters/cursor/draft-qa-gate.mdc -o .cursor/rules/draft-qa-gate.mdc || { rm -f .cursor/rules/draft-qa-gate.mdc; false; }; fi
```

**In `AGENTS.md`.** This adds to the end of the file and keeps what's there:

```bash
(f=$(mktemp); trap 'rm -f "$f"' EXIT; curl -fsSL https://raw.githubusercontent.com/galleyread/draft-qa-gate/main/adapters/AGENTS.md -o "$f" && if grep -qs 'draft-qa-gate:start' AGENTS.md; then echo 'Already in AGENTS.md'; else { echo; cat "$f"; } >> AGENTS.md; fi)
```

**As a skill**, for all your projects:

```bash
curl -fsSL https://raw.githubusercontent.com/galleyread/draft-qa-gate/main/install.sh | bash -s -- --dir ~/.agents/skills
```

If you already installed it for Claude Code, you can skip this. The docs say `~/.claude/skills` is read too. ([Rules](https://docs.grok.com/build/agents-window/rules) and [skills](https://docs.grok.com/build/agents-window/skills) docs)

### OpenAI Codex and other AGENTS.md agents

**In a project's `AGENTS.md`.** This adds to the end of the file and keeps what's there:

```bash
(f=$(mktemp); trap 'rm -f "$f"' EXIT; curl -fsSL https://raw.githubusercontent.com/galleyread/draft-qa-gate/main/adapters/AGENTS.md -o "$f" && if grep -qs 'draft-qa-gate:start' AGENTS.md; then echo 'Already in AGENTS.md'; else { echo; cat "$f"; } >> AGENTS.md; fi)
```

For all your Codex projects, change the last part to `>> ~/.codex/AGENTS.md`. The adapter is about 14 KB, and by default Codex stops adding `AGENTS.md` files once they total 32 KiB. If yours are already long, use the skill. ([Codex AGENTS.md docs](https://learn.chatgpt.com/docs/agent-configuration/agents-md))

**As a Codex skill**, for all your projects:

```bash
curl -fsSL https://raw.githubusercontent.com/galleyread/draft-qa-gate/main/install.sh | bash -s -- --dir ~/.agents/skills
```

Type `$draft-qa-gate` to run it. For one project, use `--dir .agents/skills`. ([Codex skills docs](https://learn.chatgpt.com/docs/build-skills))

### Windsurf

Windsurf's documentation has moved to Devin Desktop. It lists `.agents/skills` and `~/.agents/skills` as skill folders, and still reads the older `.windsurf/skills`.

For one project:

```bash
curl -fsSL https://raw.githubusercontent.com/galleyread/draft-qa-gate/main/install.sh | bash -s -- --dir .agents/skills
```

For all your projects, use `--dir ~/.agents/skills`. An older version may need `--dir .windsurf/skills`.

Windsurf also reads `AGENTS.md` in the project root, so the [command above](#openai-codex-and-other-agentsmd-agents) works too. ([Skills](https://docs.devin.ai/desktop/cascade/skills) and [rules](https://docs.devin.ai/desktop/cascade/memories) docs)

### Any other tool

Copy [`adapters/system-prompt.md`](adapters/system-prompt.md) into your tool's system prompt or custom instructions. It's a short version, about 1,300 tokens. Paste your own rules below it.

To print it in your terminal:

```bash
curl -fsSL https://raw.githubusercontent.com/galleyread/draft-qa-gate/main/adapters/system-prompt.md
```

### Update or remove

- **Skill:** run the install command again to update. This replaces any edits inside the skill folder. To remove it, delete the `draft-qa-gate` folder.
- **Cursor rule:** to update, run `curl -fsSL --output .cursor/rules/draft-qa-gate.mdc https://raw.githubusercontent.com/galleyread/draft-qa-gate/main/adapters/cursor/draft-qa-gate.mdc`. To remove it, delete the file.
- **`AGENTS.md`:** delete everything from `<!-- draft-qa-gate:start -->` to `<!-- draft-qa-gate:end -->`. To update, run the command again after that. Running it twice without deleting leaves the file as it is.

## How it works

```mermaid
flowchart LR
    A[Draft] --> B[Load your rules]
    B --> C[Run the checklist]
    C -->|Problem found| D[Fix it]
    D --> C
    C -->|Passes| E{Will it reach<br>real people?}
    E -->|Yes| F[Independent review]
    F -->|Fixes needed| D
    F -->|Passes| G[You see the draft]
    E -->|No| G
```

The checklist covers the goal, your rules, facts and links, repetition, tone, privacy, compliance and mechanics. There are extra checks for each of 11 draft types. If a draft still fails after three rounds, the agent asks you the question that would settle it.

Read the whole thing in [`SKILL.md`](skills/draft-qa-gate/SKILL.md). The adapters are generated from it.

## Add your own rules

Put your preferences in a Markdown file:

- `.draft-qa/rules.md` for one project
- `~/.draft-qa/rules.md` for all of them

Project rules win if the two disagree. Write rules that can be checked by looking at the draft:

```markdown
- Sign client emails with my first name only.
- Never mention client names in public posts.
- Keep first messages under 120 words.
```

To start from the [rules template](skills/draft-qa-gate/references/rules-template.md), download it into your project:

```bash
mkdir -p .draft-qa && if [ ! -e .draft-qa/rules.md ]; then curl -fsSL --output .draft-qa/rules.md https://raw.githubusercontent.com/galleyread/draft-qa-gate/main/skills/draft-qa-gate/references/rules-template.md; else echo '.draft-qa/rules.md already exists'; fi
```

Replace the sample rules with your own, then delete the introductory paragraph. Your file sits outside the skill folder, so updates don't touch it.

## FAQ

**Will it run on every draft?**
Agents decide when to load a skill, so not always. Ask for it by name, or add the line from step 3 of the quickstart.

**Can it send or publish anything?**
It tells the agent that passing the gate isn't permission to send. It's an instruction and can't block a tool, so keep your agent's own approval settings on.

**Does it cost more tokens?**
Yes. The agent reads the checklist and does another pass, and an independent review adds a second agent. Short replies to people you already work with get a lighter check.

**Does it need internet access?**
Only to open links and sources. Without it, the agent should remove what it can't support or tell you what it couldn't check.

**Is it a way to hide AI writing?**
No. It tells the agent to respect disclosure rules and not to write posts for communities that ban AI text.

**Can I read the installer before I run it?**
Yes. [`install.sh`](install.sh) is one short file. It doesn't use `sudo`, and it won't replace a folder that isn't this skill. To run it from a copy you've read:

```bash
git clone https://github.com/galleyread/draft-qa-gate.git
sh draft-qa-gate/install.sh
```

**Should I still read the draft?**
Yes. Results depend on the model and the tools it has. The compliance checks are reminders to be careful and aren't legal advice.

## Contributing

Corrections, new rules and examples are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md). To report a security problem, see [SECURITY.md](SECURITY.md).

Published by Galleyread under the [MIT License](LICENSE). Changes are listed in the [changelog](CHANGELOG.md).
