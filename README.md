# Draft QA Gate

A free, open-source skill that makes an AI agent review and fix its own drafts before you see them.

It covers email, outreach, forum replies, social posts, scripts, offers, web pages and app text. It is plain Markdown in the [Agent Skills format](https://agentskills.io/specification), with no code to run and no account to create.

Published by Galleyread under the [MIT License](LICENSE).

## Why use it

Agents often hand over a first draft along with a list of things you should check. That leaves the editing to you.

With this skill, the agent is told to do the editing first:

- **Fix problems.** You get the corrected draft without a list of its flaws.
- **Check facts and links.** Each claim needs a source, or it comes out.
- **Compare a batch.** Ten messages shouldn't share one opener.
- **Sound like a person.** It includes common AI tells with before-and-after fixes.
- **Be courteous.** It covers cold outreach, disagreement, disclosure, and communities that restrict AI-written posts.
- **Get a second opinion.** Drafts that will reach real people get a separate review when your tool supports it.

The gate never gives an agent permission to send or publish. That stays with you.

## A quick example

Before:

> So sorry to bother you! I was just wondering if you might possibly have had a chance to look at the draft agenda?

After:

> Could you send me your changes to the agenda by Wednesday? I'm printing it Thursday morning.

In this fictional example, the user's notes included the Wednesday deadline and Thursday printing.

Full examples, all fictional:

- [Cold outreach email](examples/email.md)
- [Forum reply](examples/forum-reply.md)
- [Social post](examples/social-post.md)

## Install

First, get a copy of the repository:

```bash
git clone https://github.com/galleyread/draft-qa-gate.git
```

Then copy the `skills/draft-qa-gate` folder to the place your tool looks for skills. The commands below are for macOS, Linux or Git Bash. On Windows you can also copy the folder in File Explorer.

### Claude Code

For all your projects, run this from the folder that contains your `draft-qa-gate` clone:

```bash
mkdir -p ~/.claude/skills
cp -R draft-qa-gate/skills/draft-qa-gate ~/.claude/skills/
```

For one project, run this from the project's root and replace `/path/to` with the location of your clone:

```bash
mkdir -p .claude/skills
cp -R /path/to/draft-qa-gate/skills/draft-qa-gate .claude/skills/
```

Type `/draft-qa-gate` to run it. If it doesn't appear, run `/reload-skills`.

Official docs: [Claude Code skills](https://code.claude.com/docs/en/skills)

### Cursor (now Grok Build)

Cursor has been [renamed Grok Build](https://cursor.com/changelog), and its documentation has moved. The `.cursor/skills` folders still work in the editor's Agents Window.

For all your projects, run this from the folder that contains your `draft-qa-gate` clone:

```bash
mkdir -p ~/.cursor/skills
cp -R draft-qa-gate/skills/draft-qa-gate ~/.cursor/skills/
```

For one project, run this from the project's root:

```bash
mkdir -p .cursor/skills
cp -R /path/to/draft-qa-gate/skills/draft-qa-gate .cursor/skills/
```

Type `/` in the agent chat and choose `draft-qa-gate`. The docs say the Agents Window also loads skills from `.claude/skills`, so you don't need a second copy if you installed it there.

The separate Terminal UI looks in different folders. Use `~/.agents/skills` for all projects or `.grok/skills` for one.

Official docs: [skills in the Agents Window](https://docs.grok.com/build/agents-window/skills)

### Other agents

Many tools that support Agent Skills look in `.agents/skills` in a project or `~/.agents/skills` in your home directory. Check your tool's documentation, then copy the folder there. Run this from the folder that contains your `draft-qa-gate` clone:

```bash
mkdir -p ~/.agents/skills
cp -R draft-qa-gate/skills/draft-qa-gate ~/.agents/skills/
```

If your tool doesn't support skills, give it [SKILL.md](skills/draft-qa-gate/SKILL.md) and the files in its `references` folder, or paste their contents into its instructions.

Background: [where agents look for skills](https://agentskills.io/client-implementation/adding-skills-support)

## Use it

Ask for it by name:

```text
Run draft-qa-gate on this reply before you show it to me.
```

```text
Write five outreach emails from these notes. Use draft-qa-gate and compare them side by side.
```

An agent can also load the skill when a task matches its description, but that is the agent's call. To make it a standing rule, add this line to your project's agent instructions, such as `CLAUDE.md` or `AGENTS.md`:

```text
Before showing me any draft that I will send or publish, run the draft-qa-gate skill and fix what it finds.
```

## Add your own rules

Put your preferences in `.draft-qa/rules.md` for one project or `~/.draft-qa/rules.md` for all of them. Start from the [rules template](skills/draft-qa-gate/references/rules-template.md). The file sits outside the skill folder, so updating the skill won't overwrite it.

## Limits

- Results depend on the model and the tools it can use. An agent without web access can't open links.
- An independent review needs a tool that can start a second agent. Otherwise the agent does a separate self-review and tells you so.
- A second review may use more time and tokens.
- The compliance checks are prompts for caution. They are not legal advice.
- Read important messages yourself before they go out.

## What's in the repository

| Path | Purpose |
|---|---|
| [`skills/draft-qa-gate/SKILL.md`](skills/draft-qa-gate/SKILL.md) | The skill |
| [`references/review-briefs.md`](skills/draft-qa-gate/references/review-briefs.md) | Prompts for reviewers and helpers |
| [`references/rules-template.md`](skills/draft-qa-gate/references/rules-template.md) | Starting point for your own rules |
| [`examples/`](examples/) | Three before-and-after drafts |

## Contribute

Corrections and new examples are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).
