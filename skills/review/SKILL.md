---
name: review
description: Code review of a PR, branch, ref range, or working tree, judged against the change's acceptance criteria. Severity-ranked findings, each with proof, a realistic trigger and what closes it, plus what was considered and dismissed. Large or risky diffs go to a three-model panel with a judge.
disable-model-invocation: true
---

# Review

Findings carry proof, the flow that triggers them, the acceptance criterion they break, a severity, and the lens that caught them. What you weighed and rejected is listed too. Small diffs get one pass by one model; large or risky diffs go to a panel of three models and a judge ([panel.md](panel.md)).

Report only. Do not edit code. The user picks what to act on.

## Usage

```
/review                       # current branch vs auto-detected base, plus the working tree
/review <base-branch>         # current branch vs that base
/review <pr-number | pr-url>  # a PR; GitHub or Graphite URL
/review <ref>..<ref>          # any range
/review ... --panel | --solo  # force panel or single pass
```

## 1. Resolve the target

- **No argument.** Base is the first that succeeds: `<UP>/HEAD` where `<UP>` is the remote whose URL matches `github.com[:/]10gen/` (in mongohouse and mms-automation `origin` is a stale fork), then `git symbolic-ref refs/remotes/origin/HEAD`, then `main`, then `master`; none → ask. Range is `<base>...HEAD`, plus the working tree (`git diff HEAD`).
- **Branch name.** Same, with that base.
- **PR.** A number, a GitHub URL, or a Graphite URL (`app.graphite.com/github/pr/<owner>/<repo>/<n>/...`). `gh pr view <n> --json title,body,baseRefName,headRefName,additions,deletions,changedFiles`; add `-R <owner/repo>` only when the URL names a repo other than the current one.
- **Range.** `git diff <a>...<b>`.

No commits past base and a clean tree, or an empty PR diff: say there is nothing to review and stop.

## 2. Intent, acceptance criteria and metadata, not the diff yet

Write one sentence: what this change is trying to do. Take it from the PR title and body, the commit subjects (`git log --oneline <range>`), or the user's message.

Then list what must be true when the change is done, as numbered criteria `AC-1`, `AC-2`, ... Each is observable: a behavior, an output, a test that passes. Sources, first that exists:

- a Florence story's store change: its scenarios (`openspec show <change> --store florence-docs --json`), close to verbatim;
- the PR body or Jira ticket's acceptance criteria;
- otherwise derive two to five from the intent, and mark the list `derived`.

Findings judge whether the change meets these. Do not invent criteria to make room for a finding. Note in one line whether the problem looks valid and the approach sound; raise a design-conversation verdict only with evidence that a materially simpler approach exists (fewer boundaries, less code, fewer failure modes). The intent itself is not otherwise under review unless asked.

Then names and stats only:

```bash
git diff --name-only <range>     # PR: gh pr diff <n> --name-only
git diff --stat <range>
```

## 3. Domain tools, before any diff content

Check the file list against every row. For each match: read the ruleset, run its tools, hold the output. Do not load diff content or read changed files until this step is done. Diff volume crowds out tool runs; this barrier exists because of observed, repeated skips.

| Domain | Detection | Ruleset |
|---|---|---|
| React | any `.jsx` or `.tsx` in the file list | `react-ruleset.md` |
| rlint | any `.java`, `.go`, `.ts`, `.tsx`, `.js` or `.md` in the file list, target in the current repo | `rlint-ruleset.md` |

No match: proceed, having checked.

## 3b. Panel or single pass

Use the panel ([panel.md](panel.md)) when any holds, unless `--solo`:

- more than 150 changed lines, excluding generated files, lockfiles and snapshots;
- the change adds state to something shared (cache, singleton, pool, global), or a schema, API or contract another repo or service consumes;
- `--panel` was passed.

Otherwise continue here with one pass. A harness that cannot choose a model per subagent runs one pass and says so in the Scope line.

## 4. Load the diff, scale the context

Local: `git diff <base>...HEAD`, then `git diff HEAD`, kept separate (branch commits vs working tree). PR: `gh pr diff <n>`.

- **Under ~200 changed lines.** Read the diff. Open surrounding code only where a finding needs the call chain.
- **Larger, or touching shared code.** Read the changed hunks with surrounding context in each modified file. For oversized files read the changed ranges, not the whole file.
- **PR in the current repo.** `git fetch <UP> pull/<n>/head:refs/remotes/pr/<n>` once (`<UP>` = the 10gen remote; a fork has no PR refs), then `git show pr/<n>:<path>` for context. Do not check the branch out.
- **PR in another repo.** Review the diff alone and say context was unavailable.

## 5. Review through the lenses

Go through the whole diff; do not stop at the first finding. Check the relevant tests and call sites before admitting one.

**Correctness.** Does it meet each `AC-N`? Edge cases (empty, nil, boundaries, concurrent access), error paths (swallowed or propagated), state (races, stale closures, dangling references). Idempotency: run it twice, or crash it halfway; if the outcome depends on leftover state, a reconciliation step is missing. A potential bug is a finding only with the call chain that reaches it. "This could be nil" without the path is not.

Check the other half of each boundary the change touches, where it applies:

| Change touches | Check |
|---|---|
| create or provision | stop, cleanup, retention, billing |
| credentials | expiry, refresh, revocation, failure |
| written state | read, retry, migration, deletion |
| published artifact | deployment, consumers, rollback, garbage collection |
| producer or schema | every maintained consumer |
| authentication | authorization, tenant isolation |
| configuration | runtime loading, defaults, overrides |
| retry or concurrency | idempotency, partial failure, recovery |

**Root cause vs symptom.** Guard clauses that mask an invariant violation. Retries that hide a broken contract. Casts that silence a modeling error. A fix in module A that belongs in module B's contract. A fix that is a comment or a convention ("don't do X"): ask whether a type, lint, or runtime check could make the wrong thing impossible. This lens needs reading past the diff: callers, callees, types.

**House rules.** Read [house-rules.md](house-rules.md) once per review. A violation is a finding even where the rest of the repo does the same thing.

**Parallel code.** When the change ports or mirrors existing siblings (other cloud providers, endpoints, modules), find all of them, not the first: the shared base class or interface (`rg "extends <Base>|implements <Iface>"`) or the naming pattern (`AWS…`, `Azure…`, `GCP…`). Fill the **Parallel code** section of the output: one row per changed method, one column per sibling, each cell "same" or the difference. For Java, build the cells from `rlint parallel <file> [--head <ref>]`, run on each new or changed class that has siblings: it finds them and diffs every method with provider names normalized. A cell says "same" only where the tool says same; for every "differs", read its diff and quote the deciding lines in the verdict. Include the tool's shape rows (enum constants, fields) as rows of their own. Outside Java, each cell cites the sibling `file:line` read, or says "not read". Writing cells from memory missed a two-line reorder that was a real bug. Every difference gets a verdict: intended (with the reason) or a finding. "Mirrors the AWS version" is not a verdict.

**Shared state.** When the change adds state to something shared (a cached client, a singleton, a pool, a global), count who else holds it (`rg` the constructor or getter) and say what the new state does to each. Before calling it "deliberate", name the library's own hook for the concern (a state-change listener, a per-key option) if one exists.

**Structure.** Validation at the boundary, trusted inside. Orchestration and detail not mixed in one function. Data shapes that match the access pattern. Does the change read as if the design always accounted for it, or bolted on? Look for the restructuring that deletes complexity instead of moving it: a reframed state model or ownership boundary that makes whole branches, flags or layers disappear. If one is visible, it is a finding even when the current code works. Flag one-off conditionals added to an unrelated flow, and a file pushed from under 1,000 lines to over it. A new API beside the old one with no external consumers: migrate callers and delete the old path in the same change. Do not penalize simple code for lacking abstraction.

**Necessity.** Each new piece of state, option, fallback, retry, wrapper, type, file or dependency must answer three questions: what current requirement or consumer needs it; where that behavior already lives (`rg` the closest owner); what breaks if it is removed or moved there. No answer to the first, or "nothing" to the third, is a finding. Watch for: a second source of truth (cached or derived state: who writes, reads, invalidates it?); fallbacks and defaults that turn invalid state into apparent success; forwarding chains and one-use frameworks; options with no caller; leftovers from an abandoned design. Three lines of duplication beat a premature abstraction. A wrapper that owns rollback, locking or resource lifetime is not "just a wrapper".

**Verification.** Each changed test scenario shows the chain: a realistic trigger → the real production path → an independent check → it fails when the bug is present. Findings:
- the expected value comes from the code under test (its own helper, serializer or formula);
- a mock supplies the result the test claims to verify, or the test asserts internal call order instead of an outcome;
- an absence check ("not called") where nothing ran to reach that point;
- a bug fix without a test that fails on the old code;
- a test removed, skipped or loosened with no statement of where its protection survives;
- a sleep standing in for synchronization.

Integration boundaries are tested along the real path. Checks read the real value, not a proxy (an mtime, a cache, a delegate's summary). A new test earns its place only for a distinct contract or a distinct way to break it; otherwise strengthen the existing test.

**Security.** Only what you can trace: input reaching a dangerous sink (SQL, shell, eval, innerHTML) without sanitization; auth gaps on new endpoints; secrets in code or logs; TOCTOU on a security path.

**Performance.** Algorithmic complexity, N+1 queries, unbounded memory, work in a hot path. Obvious and measurable only.

Domain tool output: every warning lands somewhere, as a finding at its real severity tagged with its source (`[react-doctor]`), or under Dismissed with the reason.

## 6. Judge before you write

You hold context the lenses do not: the intent, the rest of the codebase, what the next change will do. Filter with it.

- **The bar.** Every finding has **Proof** (the exact code, contract or test that shows it, with `file:line`), a **Flow** (a realistic current trigger: who or what does what, today; not a future feature or an extreme hypothetical), and you are at least 80% sure from the evidence. Missing any of these: move it to Dismissed with the reason. Confidence is about evidence, not severity. House-rule and rlint findings meet the bar through the rule itself.
- **Severity** answers one question: could the change still meet its criteria and be safe to merge with this unchanged? Critical: severe security, data-loss, compatibility or production risk. High: makes an `AC-N` false or unproven, or a regression. Medium: a real defect or house-rule violation that leaves the criteria met. Low: local polish. Fix effort never changes severity.
- **Hypothetical vs actual.** "What if X is null" is a finding only if a caller can pass null. Trace it. If types or upstream validation prevent it, dismiss.
- **Nitpick gravity.** A review that is all nits means the code is fine. Say so.
- **Premature abstraction.** Suggest extraction only when the code already needs to change in a second way.
- **"I would have done it differently"** is not a finding without a concrete problem in the current approach.
- **Consistency.** Flagging a pattern the rest of the repo uses is missing context, not a finding, except for house rules: those stand even against precedent. A house-rule finding recommends the fix; matching a sibling or the file's style does not downgrade it or turn it into "accept the current style". An rlint hit on a house rule (`ast.*`, `rule.*`, `repo.owners-*`, `repo.duplicate-type`) is a finding at its real severity. The only way to dismiss one is a cited exemption: a config or repo-guidance `file:line` that says this code is allowed. A file that only shows the current state (a CODEOWNERS entry, a sibling's OWNERS file, another class doing the same) is not an exemption.

`repo.sibling-*` hits are mechanical differences from every sibling (a missing enum constant, two calls in the opposite order). Each one becomes a finding unless the review states why this class must differ, quoting both versions. These caught a real off-by-one that table-reading missed three times. A divergence that changes behavior is a correctness finding at its real severity (wrong batching, a missing type, a dropped fallback is Medium or higher), not a Low.
- **"A tool requires it."** Dismissing a finding because a linter, framework or config requires the code needs the config `file:line` that says so. Without it, keep the finding.
- **Types against the wire.** Every field of a changed client type for server data matches what the server sends (dates are strings in JSON, numbers vs strings, optional vs required), checked against the server view or a real response. Check all fields, not the first mismatch.
- **Keep the uncomfortable ones** that name a concrete execution path or expose a gap in your model of the code. Correctness and security findings get extra scrutiny before dismissal.

Critical plus High: five or fewer. More than that, filter harder or say the change should be split.

## 7. Output

Follow this template. Skip a severity section with no findings.

````markdown
# Review: <target>

**Intent:** <one sentence>
**Scope:** <range or PR #> | <N> commits | <N> files | +<added> / -<removed> | <one of: "single pass" or "panel: <seats that completed>/3">
**Verdict:** ship | fix Critical/High first | needs a design conversation. <one clause why>

## Acceptance

| ID | Criterion | Status | Evidence or blocking finding |
|---|---|---|---|
| AC-1 | <observable criterion> | met / not met / unproven | <file:line, test, or finding ID> |
<!-- Mark the list "(derived)" when no ticket, PR body or store change supplied it. -->

## Parallel code
<!-- Required when the change ports or mirrors siblings; otherwise one line: "No parallel code." -->

| Changed method | <Sibling A> | <Sibling B> | <Sibling C> | Verdict |
|---|---|---|---|---|
| `name` | same / <difference> | … | … | intended: <why> / finding <ID> |
<!-- domain tool scores when run, e.g. **React Doctor:** 82/100 (4 warnings) -->

## Critical

### C1. <short title>

**File:** `path/to/file.ext:LINE-LINE` · **Lens:** Correctness | Security | ... · **Breaks:** AC-N · **Effort:** S | M | L
<!-- panel only: · **Found by:** sol, opus, neon -->

<2-4 sentences: what is wrong and why it matters.>

**Proof:** <the exact code, contract or test that shows it>
**Flow:** <the realistic current trigger>
**Closes when:** <the observable code and test evidence that ends it>

```language
// current
<code as it exists in the diff>
```

```language
// fix
<corrected code>
```

## High

<same shape as Critical>

## Medium

### M1. <short title>

**File:** `path/to/file.ext:LINE` · **Lens:** <lens> · **Effort:** S | M | L

<Explanation, then Proof, Flow and Closes when. Code only when the fix is not obvious from the description.>

## Low

- **L1. <title>** · `file.ext:LINE` · <one line>

## Dismissed

- <what was weighed> · <why it is not a finding, one line>

## Positive observations

- <a pattern worth repeating elsewhere; omit the section when nothing earns it>
````

Rules:

- Critical and High always show current and fixed code. Medium shows code only when the fix is not obvious. Low is one line.
- Every finding has a `file:line` and a lens. Critical, High and Medium also carry Proof, Flow and Closes when; Critical and High name the `AC-N` they break.
- Every `not met` or `unproven` row in Acceptance points at a finding, and every Critical or High finding points at a row.
- Domain tool findings carry their source tag in the title: `M1. [react-doctor] Stale closure in setPageNum`.
- Dismissed lists what you considered and rejected, including dismissed domain tool warnings. Omit it only when nothing was weighed and rejected.

- A finding stated as confirmed names what confirmed it (test run, repro command, trace) on an `Evidence:` line; otherwise label it plausible.
- After the output, run any post-review step a loaded ruleset names (rlint: record a verdict per finding).

## Escalate by reference

- The panel ([panel.md](panel.md)) on a small diff: `/review ... --panel`.
