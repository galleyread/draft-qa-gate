# Security

## Report a problem

Please report security problems privately through [GitHub's vulnerability form](https://github.com/galleyread/draft-qa-gate/security/advisories/new). Don't open a public issue for them.

Tell us what you ran, what happened, and what someone could do with it. Remove passwords, tokens and private messages from anything you attach.

## What counts

- `install.sh` writing, replacing or deleting something it shouldn't
- Instructions in the skill or an adapter that could lead an agent to leak private information, or to send or publish without permission
- A way for text in a draft or a source to override the gate's rules
- A weakness in the GitHub Actions workflow

A gate that misses a typo or an awkward sentence is an ordinary bug. Please [open an issue](https://github.com/galleyread/draft-qa-gate/issues/new/choose) for those.

## Supported versions

Fixes go into the latest version on the `main` branch. To get them, run the installer again or download the adapter again.
