# Example: pull request description

Tidewatch, its code and its issue number are fictional.

## Context

Tidewatch is a command-line tool that prints tide times. A contributor has changed how it retries failed requests and needs a description for the pull request.

Facts available to the writer:

- Issue #212: a mistyped station ID takes 31 seconds to fail. `fetch_station()` retries every error, waiting 1, 2, 4, 8 and 16 seconds.
- After the change, it retries only timeouts and 5xx responses. A 404 stops at once and prints `Station not found: <id>`.
- Every other 4xx response also stops at once now. That includes 429 (too many requests), which used to be retried.
- The contributor ran `pytest tests/test_fetch.py`, and all 14 tests passed. Three of them are new. Nothing was run against the live tide service.

## Before

```markdown
## 🚀 Enhanced Error Handling

This PR introduces a robust and comprehensive overhaul of our retry logic,
significantly improving performance and user experience!

- ✅ Improved error handling
- ✅ Better performance
- ✅ Fully tested
- ✅ No breaking changes
```

## After

```markdown
Stop retrying requests that can't succeed

A mistyped station ID took 31 seconds to fail because `fetch_station()` retried
every error. It now retries only timeouts and 5xx responses. A 404 stops at once
and prints `Station not found: <id>`.

Fixes #212

**Please check:** other 4xx responses also stop at once now. That includes 429
(too many requests), which used to be retried. Should 429 keep its retries?

**Testing:** `pytest tests/test_fetch.py` passes (14 tests, 3 of them new). I
haven't run this against the live tide service.
```

## What the gate caught

- "No breaking changes" wasn't true. Requests that get a 429 behave differently, and a reviewer needs to decide whether that's acceptable.
- "Fully tested" hid a gap. The new version names the command, the result, and what wasn't run.
- The bug, the cause and the issue number were all missing, so a reviewer would have had to work them out from the diff.
- "Better performance" had no number. The supported fact is a 31-second wait for one kind of error.
