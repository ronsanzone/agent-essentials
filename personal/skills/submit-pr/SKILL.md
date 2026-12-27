---
name: submit-pr
description: Open or update a GitHub pull request, or get one green. Use for "open/submit a PR", "push this up", "fill in the PR description", "why is CI failing", or "is my PR ready".
---

# Submit PR

Outcome: a draft PR for the current branch with a filled description, read back from GitHub.

## Rules

- Draft only. Marking ready, merging, closing and replying to reviewers need the user's explicit request.
- Stage explicit paths, never `git add -A`. Stop if related and unrelated changes can't be separated, or if the diff may hold a secret.
- Never `--force`. No AI attribution in commits or the body.
- Testing states exactly what ran, or `Not run: <reason>`.

## Open or update

1. Read the state: `git status --short`, `git remote -v`, the default branch (`gh repo view --json defaultBranchRef`), and `gh pr view` for an existing PR. If `origin` is a fork, ask which repository gets the PR.
2. On the default branch, make a branch first. Commit the relevant changes.
3. `git push -u origin <branch>`.
4. Write the body to a temporary file: the repo's PR template if it has one, else **Summary** (what and why, 2–4 bullets) and **Testing**. Attach screenshots for visual changes.
5. `gh pr create --draft --title … --body-file …`, or `gh pr edit` for an existing one, keeping what a person wrote there.
6. Verify: `gh pr view --json url,isDraft,headRefName,statusCheckRollup`.

## Get it green

1. `gh pr checks`; for a failure, `gh run view <run-id> --log-failed`.
2. Reproduce it locally, fix the cause, run that check, push.
3. `gh pr checks --watch`. Rerun a suspected flake once; a second identical failure is real.
4. Resolve conflicts by merging the base branch in. List unresolved review comments with a proposed answer for each.

Report the URL, what ran, and the check status as last read.
