---
name: opencode-sessions
description: "Coordinate peer OpenCode sessions via the OpenCode V2 server API: spawn a separate top-level session (in Desktop/Rune or attached to a Rex tab), send messages or callbacks between threads, check active status or transcripts, and schedule follow-ups. Use when acting as a coordinator spawning another OpenCode thread, checking on or steering another session, or reporting back to a coordinating session."
metadata:
  short-description: Spawn, message, and inspect peer OpenCode sessions via the V2 server API
---

# OpenCode Sessions

Coordinate separate top-level OpenCode sessions through the shared V2 server API (`fetch("opencode:///api/...")` in Code Mode, already authenticated). Works identically in OpenCode Desktop (Rune or Electron) and Rex—never drive another session through repeated headless `opencode run`, and never scrape Rex panes to check status.

## When to use this vs. `subagent`

- **Use `subagent`** for bounded worker tasks inside one thread (automatic `<background-result kind="subagent">` push-back on idle, inherits parent directory).
- **Use this skill (peer/root sessions)** when the spawned thread should be a **separate top-level interactive session** the user can watch, steer, and answer permission prompts in—or when it needs its own working directory/worktree.

## Spawn and kick off a peer session

In one Code Mode `execute` call:

```js
// 1. Get our own session ID so the spawned thread can report back
const { data: me } = await (await fetch("opencode:///api/session/current")).json();

// 2. Create a top-level session (omit parentID so it appears as a root thread and honors location)
const created = await fetch("opencode:///api/session", {
  method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify({
    title: "<short title>",
    agent: "build", // e.g. "roteto", "build", "plan"
    // model: { providerID: "github-copilot", id: "claude-opus-5.5", variant: "medium" }, // optional
    location: { directory: "/abs/path/to/workdir" },
  }),
});
if (!created.ok) throw new Error(await created.text());
const { data: session } = await created.json();

// 3. Kick it off (returns once queued; session runs asynchronously on the shared server)
const prompted = await fetch(`opencode:///api/session/${session.id}/prompt`, {
  method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify({
    text: `<task instructions>\n\nWhen done or blocked, load the opencode-sessions skill and report back to coordinator session ${me.id}.`,
    delivery: "queue",
  }),
});
if (!prompted.ok) throw new Error(await prompted.text());

return { sessionID: session.id, coordinatorID: me.id };
```

Notes:
- Look up exact model IDs with `tools.opencode.models({ query })` before passing `model`; omit `model` to use the server default.
- Never set `parentID` when you want a custom `location`—the server ignores `location` on child sessions.

### Optional Rex attach

In OpenCode Desktop (Rune or Electron), do nothing extra: the new root session appears in the sidebar immediately.

If running inside Rex (`rex` on `PATH` and `$REX_SESSION` set), attach a TUI tab directly to the created `sessionID` instead of running `opencode run`:

```bash
if command -v rex >/dev/null 2>&1 && [ -n "${REX_SESSION:-}" ]; then
  rex window new -s "$REX_SESSION" "<short title>" -c "<workdir>" --focus=false --json -- \
    opencode -s "<sessionID>"
fi
```

## Two-way communication (thread ↔ thread)

Send a message to any session (coordinator → worker, or worker → coordinator):

```js
await fetch(`opencode:///api/session/${targetSessionID}/prompt`, {
  method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify({
    text: "<message>",
    delivery: "queue", // "queue" waits for current turn to finish; "steer" injects before next model call
    // resume: false,  // optional: enqueue without waking an idle session
  }),
});
```

- **Report-back convention (worker → coordinator):** use `delivery: "queue"` so you don't interrupt the coordinator mid-tool-call. Include your own `sessionID`, outcome/blocker, and concrete evidence or next step.
- **Course-correcting a running worker:** use `delivery: "steer"`.

## Check status, inspect, and control

Use the server API and `tools.opencode.session.*` instead of terminal scraping:

- **Running vs. idle:** `GET opencode:///api/session/active` returns `{ data: { [sessionID]: { type: "running" } } }`; sessions missing from `data` are idle.
- **Read transcript:** `tools.opencode.session.read({ sessionID })` (supports `direction`, `limit`, `full`).
- **Find sessions:** `tools.opencode.session.search({ query })` (omit `query` to list recent sessions).
- **Interrupt:** `tools.opencode.session.interrupt({ sessionID })` (stops the session and its background commands/subagents).
- **Wait in Code Mode:** `POST opencode:///api/experimental/session/${sessionID}/wait` (returns immediately if idle).
- **Rename / move:** `tools.opencode.session.rename({ sessionID, title })`, `tools.opencode.session.move({ sessionID, directory })`.

## Delayed checks and watches

Never poll another session in a loop. For periodic or event-driven follow-ups (CI, PRs, timers), use `tools.automation.create` with `action: { type: "prompt", prompt: "...", to: { session: coordinatorID } }`.
