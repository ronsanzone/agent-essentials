# Ron's personal Mac

A project's own `AGENTS.md` wins where it differs.

- Most projects here have one user. Skip back-compat paths, extra options and defensive code for cases nobody has hit, but never lose stored data: migrate it.
- Settle "which approach" questions by trying them. Ask me only about product or taste.
- Run the tests for what you changed, once. Check more when a change is risky or hard to undo.
- When behavior changes, update or replace its tests instead of adding near-duplicates.
- When I ask you to validate something, look for what's wrong with it.
- Say what you couldn't verify.
- Agents working in parallel on a repo each get their own worktree, under `~/code/worktrees/`.
- Plans, research and handoffs go in `~/notes/<project>/`, not in the repo.
- No AI attribution in commits or PRs.
- Lead with the answer, in plain words. Tell me directly when you think I'm wrong.
