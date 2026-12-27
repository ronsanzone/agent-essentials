---
name: executor-usage
description: "Load before any Executor call (its search, call, execute or per-app tools): find the exact path, read its input, then call it."
metadata:
  short-description: Required calling pattern for Executor
---

These are Ron's real accounts. Executor's own tool descriptions say how to find, describe, call and resume; this is what they leave out.

- Never guess a path or an argument: take both from `search`.
- `accountId` differs between apps, and search lists it. Say which account you used.
- `structuredContent.execution.value` holds the results: a list for an array of calls, one item otherwise, each `{ ok, value }` or `{ ok: false, error }`. Check every `ok`.
- In Roam, chain and filter `mcp__executor` calls in your own script and leave `execute` alone: it hides what it does inside a program.
- Executor may be set to approve everything by itself, so Ron's yes is yours to get.
- An app in `unavailableApps` often has an expired sign-in: tell Ron.
