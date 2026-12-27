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

## In Pi Roam

- Use the browser for the web, both searching and reading pages: load the `browse` skill, then use `mcp__browse`. Radius web search and fetch are turned off here. `curl` is fine for APIs and raw files.
- Use Executor (`mcp__executor`) for connected accounts such as mail, calendar and Linear.
- Read a tool's signature with `api("<tool>")` before its first call. Guessed arguments are a common failure here.
- This Roam runs our plugins straight from `~/code/pi-roam-plugins`. Keep that checkout on `main` and work in a worktree, because an apply loads whatever is there.
- Give tests and other commands that might hang a timeout. One test run hung for three hours.
