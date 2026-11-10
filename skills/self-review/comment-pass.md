# Comment pass

The comment rules for `self-review`. Adapted from rstack's Comment Sicko (`~/code/rstack/pstack/agents/comment-sicko.md`, from cursor/plugins pstack) so they run in any harness, with or without rstack. When a subagent can be spawned, it gets this file as its brief; otherwise the author applies it to its own diff, as strictly.

## Scope

Comments on lines the change adds or rewrites. Old comments the change did not touch stay, unless the code they describe changed.

## Delete by default

Narration, banners, section dividers, numbered steps, commented-out code, workaround sermons, comments that restate the code, comments about the change ("now", "updated to", "previously", "as requested", ticket ids, phases). When unsure whether a keep clause applies, the comment goes.

## Keep only

- Legal or license headers.
- Non-obvious behavior forced by an external dependency, platform, vendor or protocol we cannot reshape.
- Doc comments that define a public API contract.
- Issue or RFC links that explain a constraint code cannot express.
- A linter suppression whose rule is faulty, pedantic or style-only for this line, with its reason on the same line.

## Surprises in our own code

A comment explaining a surprise in code we own is not kept. Delete it and flag the exact symbol `RESHAPE` with one line: the rename, extraction, type, or simpler structure that makes the behavior obvious without prose. The author fixes `RESHAPE` flags in scope; a fix that needs a wider change is reported open.

## Claims of danger

`IMPORTANT`, `do not remove`, `too risky`, `fine for now` and long justifications are a scent, not proof. Read the nearby code; check git history (`git log -L` or the `why` skill) for the claim. A proven external constraint stays, shortened to the constraint. Otherwise the comment goes. When the claim is real but about our code, offer the cheapest encoding instead (a type, a test, an assertion) and delete the comment once it is encoded.

## Suppressions

`eslint-disable`, `@ts-ignore`, `@ts-expect-error`, `//nolint` and similar: look up the rule. If it catches real bugs or protects correctness or safety, remove the suppression and fix the code. Never add a suppression to quiet our own tooling (rlint, ast-grep).

## Output

Touched files, comments deleted, comments kept with the keep clause that saved each, `RESHAPE` flags with one line each, and constraint encodings offered. The comment pass never edits application code; it deletes comments and names refactor targets.
