---
name: self-review
description: Strict review-and-fix pass over your own code change before you report it done, commit it, or open a PR. Runs rlint in self mode, a comment pass, and a fresh-eyes review, then fixes what they find. Use before committing a code change or opening a PR, and whenever `ship` reaches its self-review step. Not for reviewing someone else's change; use `review` for that.
---

# Self-review

Your own change gets fixed, not reported. Rules are stricter than `review`: churn on code nobody has seen yet is cheap, and every correction caught here is one the user never has to make.

Fix things; don't argue with them. Dismiss only where this skill allows it, with a one-line reason the user will read.

## 1. Scope

- **Base.** The commit this session started from, when known. Otherwise the merge-base with the 10gen remote's default branch (resolve the remote as in `ship`: the one whose URL matches `github.com[:/]10gen/`). Never review code the session did not write; if the branch carries older work, use the session's start commit.
- **Change.** Base to the working tree, committed and uncommitted. No code change (docs-only, config-only with no rlint coverage): run step 3 only, then report.

## 2. rlint gate

```bash
rlint review --mode self --base <base>          # Pi: rlint_review with mode=self
```

Keep this first output: step 3 compares against it. If `rlint` is missing or fails, say so in one line and continue with steps 3-5.

The output has two lists:

- **Must fix:** lint and path rules, and findings from checks with measured precision. Change the code. Never add a suppression comment. If you believe one is wrong, leave it, and list it in the report as needing the user's override (`rlint answer <id> "<reason>" --by human`, which only the user runs or tells you to run).
- **Fix or answer:** draft checks, repo lookups, house-style rules with exceptions. Read the flagged code. Fix it, or record why it stays: `rlint answer <id> "<one-line reason>"` (Pi: `rlint_answer`). The reason is shown to the user, so make it specific.

Run the domain tools `review` would for this change, from its step 3 table (React: [../review/react-ruleset.md](../review/react-ruleset.md), React Doctor with `--diff <base>` and the repo's ESLint on changed files). Their errors are must-fix; warnings are fix or answer.

A `repo.sibling-*` answer quotes both versions and says why this class must differ; "intended" alone is not an answer. When unsure which order or set is right, match the sibling and say so.

Claims must be true, in answers and in the report. Before writing one that states a config value or environment behavior ("ships PAUSED", "disabled in prod"), `rg` the config files and cite the lines. Before recording an answer that claims something about the code ("only a subclass can reach it", "the framework requires it", "callers never pass null"), check it: the declaring package and modifiers, the config `file:line`, the call sites. A forwarder kept only so tests can reach a method is not a reason: tests in the same package can call `protected` members directly.

## 3. Comment pass

Apply [comment-pass.md](comment-pass.md) to the change. Spawn a fresh subagent for it when the harness can (Claude Code `Task`, OpenCode/Pi subagent), with comment-pass.md as its brief and the base as its scope; the author defends its own comments. Otherwise apply it yourself, as strictly. Include the rlint `comment.*` findings from step 2 as hints, not limits.

Then label each rlint comment finding by what the pass did, so the comment checks calibrate:

```bash
rlint label <id> yes "deleted by comment pass" --by comment-pass
rlint label <id> no  "kept: <keep clause>"     --by comment-pass
```

Fix `RESHAPE` flags in scope.

## 4. Fresh-eyes review

Run the `review` skill on the change (`<base>..HEAD` plus the working tree), report only. Its step 2 acceptance criteria come from the task: the user's request, the ticket, or the story's store change.

- **Panel** (review step 3b's threshold): run [../review/panel.md](../review/panel.md) from this session, since it spawns the seats.
- **Single pass**: spawn one subagent to run `review`, when the harness can. Otherwise run its lenses yourself against [../review/house-rules.md](../review/house-rules.md) as if someone else wrote the code.

The review must include its **Parallel code** table when the change ports or mirrors siblings, with every sibling as a column, built from `rlint parallel <file>` for Java classes. Read the table before fixing: an unjustified difference from the siblings is a finding even if no other lens flagged it.

Fix every Critical, High and Medium finding, and every house-rule violation at any severity. Lows: fix the cheap ones, list the rest. A finding you think is wrong goes in the report with the reason, not silently dropped. For a bug-fix finding, write the test first and see it fail on the unfixed code, then fix.

Two things are not yours to decide alone; list them under **Needs your call** instead:
- **Design questions** the code leaves open: an intended difference from the siblings, scaffolding that does nothing yet, a choice between failing and skipping.
- **Removing the only test of a code path.** Replace it with a better test, or keep it and ask.

## 5. Re-gate and verify

- Rerun `rlint review --mode self --base <base>`. It exits 0 when nothing is left to fix or answer.
- **Closing pass** after fixing step 4 findings: one fresh single-pass `review` subagent gets the step 4 report and the diff of your fixes only. It checks each fixed finding's "Closes when" against the code, and looks for regressions the fixes introduced. Nothing else: no new discovery.
- At most two fix rounds across steps 2-5. What is still open after that goes to the report, not a third round.
- Rerun the cheapest check that exercises the change (compile, the targeted test). Fixes from this pass are code changes too.

## 6. Report

```markdown
**Self-review:** clean | <N> open
- Fixed: <count> rlint, <count> comment pass (<deleted> comments deleted), <count> review findings (single pass | panel <seats>/3; closing pass: <closed>/<fixed> confirmed)
- Answered (left as is): `<id>` <rule or check> · <reason>   (one line each)
- Needs your override: `<id>` <rule> · <why you think it is wrong>
- Needs your call: <open design question or test you want to remove> · <your recommendation>
- Open: <what is left and why>
Evidence: `rlint review --mode self` exit <code>; <test command> → <result>
```

## Rules

- Self-review edits only the change's own lines and what they directly need. No drive-by refactors of old code.
- No suppression comments for our tooling, ever. The source must read the same with or without rlint.
- Labels and answers go to rlint's data (`~/.local/share/rlint`), never into the repo.
