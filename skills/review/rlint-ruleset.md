# rlint Ruleset

Classifier review signals for Java, Go, TypeScript and Markdown changes. Loaded by the `review` skill when the file list has any `.java`, `.go`, `.ts`, `.tsx`, `.js` or `.md` file and the target is in the current repo.

`rlint` cuts the diff into small units (comments, guards, new tests, doc paragraphs), asks a decision model narrow questions about each, and runs ast-grep lint rules on added lines. It encodes corrections we give in review again and again: comments that narrate history, unneeded guards, low-value tests, insider context in docs, swallowed errors, placeholder stubs.

## Run it

Skip with one line in the review ("rlint: not installed") when `command -v rlint` fails.

| Target | Command |
|---|---|
| No argument or a base branch | `rlint review --base <base>` (merge-base against the working tree) |
| PR in the current repo | `git fetch <UP> pull/<n>/head:refs/remotes/pr/<n>`, then `rlint review --base <UP>/<baseRefName> --head pr/<n> --body-file <file with the PR body>`. Write the body from `gh pr view <n> --json body -q .body`; prose checks need it. |
| Range `<a>..<b>` | `rlint review --base <a> --head <b>` |
| PR in another repo | Skip: rlint needs the repo. Say so in one line. |

It takes seconds. If it fails (no Fireworks key, ast-grep missing), put the error in one line and continue the review without it.

## Fold the output in

- **Model findings** (`checks: comment.*, guard.*, test.*, prose.*`) are signals from draft checks with no measured precision. Read the flagged range in the real file before deciding. Many will be wrong; that is expected.
- **Rule hits** (`ast.*`, `rule.*`, `repo.*`) are exact syntax, path or repo-lookup matches. They are usually right about what the code is. Hits that encode a house rule are findings even against repo precedent or sibling parity. Dismissing one needs a cited exemption (config or repo-guidance `file:line`); without it, keep the finding.
- Every item lands somewhere: a finding at its real severity tagged `[rlint:<check or rule>]`, or a Dismissed line with the reason. Merge it with a manual finding when they overlap.
- Do not let rlint set the agenda. It covers a few narrow patterns; the lenses still drive the review.

## Record the verdict

After the review is written, record whether each model finding was right. These labels calibrate rlint's thresholds; they live under `~/.local/share/rlint`, not in the repo.

```bash
rlint label <finding-id> yes "<one-line reason>" --by review-skill   # kept as a finding
rlint label <finding-id> no  "<one-line reason>" --by review-skill   # dismissed
```

One label per finding, each with its own reason; never one note for a batch.

Rule hits have no id and need no label.
