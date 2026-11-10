# House rules

Corrections Ron gives in review again and again. They are findings even where the surrounding repo does otherwise: precedent explains how the code got here, not what new code should do. Shared by `review` (others' code: report them) and `self-review` (own changes: fix them).

Each rule names the rlint rule or check that catches it automatically, when one exists.

## Errors and control flow
- **No new panics, and no removed `default` fallbacks.** Return an error; keep the fallback the code had. (`go-new-panic`)
- **Don't drop a failure.** A handler logs or returns the cause; it never turns a failure into a normal-looking value. (`go-nil-error-after-err`, `java-catch-drops-cause`, `java-empty-catch`, `guard.hides_failure`)
- **No defensive code for cases the callers rule out.** Validate at the boundary, trust inside. (`guard.unneeded`)
- **No stubs or placeholders.** (`*-not-implemented`)

## Structure
- **Reuse before inventing.** Find how the repo already does it and follow that; name the precedent. A second way to do the same thing is a finding. (`repo.helper-exists`)
- **No pass-through methods or one-implementation interfaces** without a concrete second use. (`repo.single-caller-forwarder`, `repo.single-impl-interface`)
- **Ported or parallel code matches its siblings.** When a change copies another provider, endpoint or module, compare each changed method with every sibling (not just the first) and justify every difference.
- **Keep the change narrow.** Follow-ups go in follow-ups. Feature-flag changes stay in their own change.

## Comments and names
- **Comments say what the code does or why, never how it got here.** No tickets, phases, prior bugs, "now", "updated to", "as requested". (`*-ticket-in-comment`, `comment.narrates_history`)
- **No comments that restate the code, no section dividers or numbered steps.** (`comment.restates_code`, `*-divider-comment`)
- **No Hungarian prefixes in new files:** no `_field`, no `pParam`; existing files keep their style (mms `server/AGENTS.md`). (`java-underscore-field`, `java-p-prefix-param`)
- **Names say what the thing holds**, not a temporary distinction (old/new, v2, a codename).

## Tests
- **Transformative, not additive.** Change or remove the tests that covered the old behavior; end with the minimal set.
- **Every test states its outcome** (assert, verify, expected status or exception). No tests for conditions the code makes impossible, no duplicates of a sibling's path, no sleeps. (`java-test-no-outcome`, `*-test-sleep`, `test.low_value`)
- **One `await waitFor` per React test:** wait once for the final state. (`*-multiple-waitfor`)

## Types and UI
- **Client types match the wire:** JSON dates are strings. (`ts-date-in-api-type`)
- **One type per shape:** no second interface with the same fields. (`repo.duplicate-type`)
- **No inline styles** where a styled component fits. (`tsx-inline-style`)

## Messages and prose
- **Log and error messages name the operation, the object and the cause.** (`message.uninformative`)
- **Shared text stands on its own:** no local notes, internal phases, "first pass", "proposed". (`prose.insider_context`, `rule.temporal_word`)

## Repo hygiene
- **No plans, handoffs or agent notes in the repo.** (`rule.agent_artifact`)
- **No AI attribution** in commits, PRs or comments. (`rule.ai_attribution`)
- **New ownership files list the owning team.** (`repo.owners-missing-team`)
- **No suppression comments to quiet our own tooling.** A real linter suppression (`//nolint`, `eslint-disable`, `@ts-expect-error`) carries its reason. (`*-suppression-comment`, `*-nolint-without-reason`, `*-directive-without-reason`)
