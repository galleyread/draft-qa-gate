# Contributing

Thanks for helping. Small fixes are as welcome as large ones, and you don't need to be a programmer.

## Good things to contribute

- A writing habit that makes drafts sound generic, with a before and after
- A check that would have caught a real mistake
- A correction to the install steps, with a link to the official docs
- Clearer wording anywhere in the repository

To suggest a rule without writing it up as a pull request, use the [new rule form](https://github.com/galleyread/draft-qa-gate/issues/new/choose). For a large change, please open an issue first so we can agree on the approach before you spend time on it.

## Change the skill

Edit [`SKILL.md`](skills/draft-qa-gate/SKILL.md), then rebuild the adapters:

```bash
python3 scripts/build-adapters.py
```

Commit the rebuilt files in `adapters/` with your change. Don't edit them by hand, because the next build overwrites them.

The adapters shorten some sections by keeping the first sentence of each bullet, and the system prompt keeps only the first few bullets in a list. So put the rule in the first sentence, the explanation after it, and the most important bullets first. If you add or rename a section, the build stops until you update `PLANS` in the script.

## Run the checks

```bash
python3 scripts/check.py
```

You need Python 3.9 or later. This runs the same checks as CI, except for external links:

| Check | What it needs |
| --- | --- |
| `SKILL.md` follows the [Agent Skills specification](https://agentskills.io/specification) | Python |
| Adapters match `SKILL.md` | Python |
| Relative links and anchors work | Python |
| Installer and generator tests, in a temporary home folder | Python |
| `install.sh` passes [ShellCheck](https://www.shellcheck.net/) | `shellcheck` |
| Markdown style | Node.js 22 or later, and a network connection the first time |

If `shellcheck` or `npx` is missing, the script tells you it skipped that check, and CI will run it. Add `--offline` to skip the Markdown check.

## Before you open a pull request

- Keep instructions specific enough for an agent to follow and check.
- Use fictional people and companies in examples. Remove private details from anything based on a real message.
- In an example, list the facts the writer had. The "After" text can't use anything that isn't on that list.
- Link a source for factual or legal claims. Please don't add statistics or testimonials you can't support.
- Keep `SKILL.md` under 500 lines. Longer material belongs in `references/`.
- Check that the skill still makes sense when its folder is copied on its own.
- Run the gate on your own text.

You're welcome to use AI tools. Please read and check what they produce before you submit it.

## Working together

Assume good intent, explain your reasoning, and keep criticism on the text. Maintainers may edit a contribution for length or consistency. Everyone here is expected to follow the [code of conduct](CODE_OF_CONDUCT.md).

Report security problems [privately](SECURITY.md), not in an issue.

Contributions are released under the project's [MIT License](LICENSE).
