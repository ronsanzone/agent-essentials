# spec.json

```json
{
  "repo": "10gen/mms",
  "pr": 12345,
  "title": "10gen/mms#12345: review replies to check before posting",
  "intro": "One card per review thread. Annotate a reply to change it, or approve to post them as written.",
  "items": [
    {
      "title": "Rollback on a failed save leaves no plan (alice, then bob, same thread)",
      "comments": [111, 222],
      "post_to": [111],
      "diffs": [
        {
          "label": "The write requests a publish; the catch no longer restores",
          "checkout": "~/code/worktrees/mms/my-pr",
          "paths": ["server/src/main/com/example/FooSvc.java"]
        },
        {
          "label": "Follow-up PR: the job waits for goal state",
          "checkout": "~/code/worktrees/mms/my-pr-3",
          "base": "abc1234^",
          "head": "def5678",
          "paths": ["server/src/main/com/example/FooMove.java"]
        }
      ],
      "rationale": "<p><b>What they asked.</b> …</p><p><b>The fix.</b> … (<code>FooSvc.java:120</code>)</p>",
      "diagram": "sequenceDiagram\n  participant Op as Operator\n  Op->>R: ENABLE",
      "evidence": ["Red first: <code>FooSvcUnitTests#…</code> failed on <code>abc1234</code>, passes on <code>def5678</code>."],
      "reply": "@alice @bob Agreed … Fixed in def5678."
    },
    {
      "title": "Already answered (bot, outdated)",
      "comments": [333],
      "post_to": [],
      "rationale": "<p>Fixed in <code>123abcd</code> and answered in the thread.</p>",
      "no_reply": "No new reply. You resolve this thread."
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `comments` | Review comment ids shown on the card, root first. The first one's `diff_hunk` and `original_commit_id` are used. |
| `post_to` | Thread root ids that get `reply`. Empty for a card with no reply. |
| `diffs[].base` | Default: the first comment's `original_commit_id`. `head` defaults to `HEAD` of `checkout`. |
| `rationale`, `evidence[]` | HTML. |
| `diagram` | Mermaid source, rendered with Pele. Optional. |
| `reply` | Plain text posted verbatim (GitHub renders it as Markdown). |
