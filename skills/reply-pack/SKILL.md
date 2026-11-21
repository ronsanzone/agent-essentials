---
name: reply-pack
description: Answer review comments on your PR: build a reply pack (comment, diff, why, diagram, reply), get it approved in Plannotator, then post the replies.
---

# Reply pack

Review replies speak for the user, so they read the reasoning before anything is posted. A reply pack is one HTML page with a card per review thread: what the reviewer said and the code they said it on, the change as a side-by-side diff, why, a diagram when the flow is hard to see, the evidence, and the reply. The user annotates it in Plannotator; you post only after they approve.

Code fixes come first, through `ship` (green playbook). The pack explains them; it doesn't make them.

## 1. Gather the threads

- Unresolved threads: `shipctl next <pr> -C <checkout>` lists them; `gh api repos/<repo>/pulls/<n>/comments --paginate` gives ids, `in_reply_to_id` and bodies.
- One card per thread. Comments that share a thread (a reply's `in_reply_to_id` is the root) go on one card with one reply that tags each commenter; post it to the root id.
- A thread that needs no reply (outdated, already answered) gets a card with `no_reply`, so the user sees why.

## 2. Write the spec

Write `spec.json` beside the page in `~/notes/<project>/`, never in the work repo. Format: [references/spec.md](references/spec.md).

Per card:

- **Diffs.** Default base is the commit the reviewer commented on (the comment's `original_commit_id`), so the diff shows exactly what changed since they looked. When the answer lives in a stacked follow-up PR, add a diff from that checkout.
- **Why.** What they asked; what was wrong; the change; why this approach rather than the one they suggested; what it costs. Cite `file:line`.
- **Diagram.** Only when the answer is a flow across components or a state over time. Mermaid source; `build.py` parses it with Pele and refuses to write the page if it fails.
- **Evidence.** Red-then-green tests, CI links, live runs. It stays on the page.
- **Reply.** The only text that gets posted. Lead with the answer. Name the commit that fixes it. Link a follow-up PR by full URL and say what it fixes. Leave test names, local-run detail and anything else from Evidence off unless the reviewer asked for proof.

## 3. Build and check

```bash
python3 <skill>/scripts/build.py spec.json reply-pack.html
```

It needs `gh` and `node`; it installs Pele into `~/.cache/reply-pack` the first time. Serve the folder on `127.0.0.1` and open the page with browser control: every `.diff` has a `.d2h-wrapper`, and there is no `.pele-error`.

## 4. Approval

Open the page with the `plannotator` tool: `action: annotate`, `gate: true`. Apply each annotation to `spec.json`, rebuild, and reopen. Repeat until the user approves.

## 5. Post

Only after the user approves this pack in this conversation:

```bash
python3 <skill>/scripts/post.py spec.json --dry-run
python3 <skill>/scripts/post.py spec.json
```

It posts each reply into its thread, reads it back, and skips a thread that already has the same reply from you, so a rerun is safe. Never resolve threads; the user does. Record the reply URLs in the `ship` state file.
