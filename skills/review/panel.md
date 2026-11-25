# Review panel

Three reviewers from different model families review the same change independently. A judge merges their findings into one report. The central session prepares the inputs and checks the result; it does not review the code itself.

## Seats

| Seat | Model | Short name |
|---|---|---|
| Reviewer | `github-copilot/gpt-6.1-sol#high` | sol |
| Reviewer | `github-copilot/claude-opus-5.5#medium` | opus |
| Reviewer | `github-copilot/gemini-4-neon#high` | neon |
| Judge | `github-copilot/claude-opus-5.5#medium` | judge |

Change a model here and nowhere else. Run each seat as a fresh `general` subagent with that `model`. A seat whose model is unavailable is a failed seat, never a silent substitute.

## 1. Packet

After SKILL.md steps 1-3 (target, intent, acceptance criteria, file list, domain tools), write a packet directory under the session temp directory (`$TMPDIR/review-panel-<timestamp>/`):

- `packet.md`: repository path, target, base and range, the intent sentence, the `AC-N` list with its source, `--stat` output, the changed-file list, and the full output of every domain tool run in step 3 (rlint, React Doctor, ESLint), unedited.
- `diff.patch`: the complete diff. Local: branch commits then working tree, as in step 4. PR in the current repo: fetch `pull/<n>/head` as in step 4 and say in `packet.md` to read context with `git show pr/<n>:<path>`. PR in another repo: the diff only, and say context is unavailable.

The packet is the only thing the reviewers share. Tools run once, here, not per reviewer.

## 2. Reviewers

Spawn the three reviewers in parallel, in one message. Each gets the same prompt:

```
You are one of three independent reviewers. Read-only: do not edit repository files, commit, push, or post anything, and do not spawn agents. The one file you write is your result file below.

Read, in order:
1. <skill dir>/SKILL.md, sections 4 to 6 (context, lenses, judging), and <skill dir>/house-rules.md. Those sections are your review instructions.
2. <packet dir>/packet.md
3. <packet dir>/diff.patch

Review the whole diff against every AC-N and every lens. Do not assume another reviewer covers an area. Read surrounding code, callers and tests in <repo path> as needed. Every domain-tool warning in the packet becomes a finding or a dismissal.

Keep only findings that meet the bar in section 6: proof, a realistic current flow, and at least 80% confidence.

Write only a JSON object, no prose before or after, to <packet dir>/<short name>.json, check that it parses (`python3 -m json.tool <file> >/dev/null`), then reply with just the path and your finding count:
{"findings":[{"severity":"critical|high|medium|low","confidence":90,"file":"path","line":123,"lens":"Correctness","ac":["AC-1"],"title":"...","detail":"what is wrong and why it matters","proof":"exact code, contract or test, with file:line","flow":"realistic current trigger","closesWhen":"observable evidence that ends it","fix":"concrete correction","effort":"S|M|L"}],
 "dismissed":[{"what":"...","why":"..."}],
 "acceptance":[{"id":"AC-1","status":"met|not met|unproven","evidence":"..."}],
 "approach":"one line: problem valid? approach sound? a materially simpler one, with evidence, if you see it"}
```

A missing or unparseable result file: resume that subagent once asking it to fix the file. A seat that fails twice is failed.

Two or three seats complete: continue. Fewer than two: stop the panel and run SKILL.md steps 4-7 as a single pass, saying the panel failed and why.

## 3. Judge

Spawn the judge with:

```
You are the judge of a three-reviewer code review. Read-only: do not edit files or spawn agents.

Read <skill dir>/SKILL.md sections 6 and 7, <packet dir>/packet.md, and the reviewer files <packet dir>/{sol,opus,neon}.json (missing file = failed seat: <names>).

Your job is adjudication, not a second review. Inspect code only to check a reviewer's cited proof.

1. Group findings that describe the same defect, by meaning, not wording. Record which reviewers raised each group.
2. A group raised independently by two or more reviewers is admitted unless you find its proof false in the code; if you reject one, say exactly why.
3. A single-reviewer finding is admitted only after you open the cited lines and the proof holds, the flow is realistic and current, and it is in scope of this change.
4. Where reviewers disagree on a finding's facts, read the code and decide. You may add a finding only when that settles a disagreement about whether an AC-N is met.
5. Set severity by the question in section 6. Merge acceptance tables: a criterion is met only with evidence; not met or unproven points at an admitted finding.
6. Everything rejected goes under Dismissed with a one-line reason and who raised it.
7. Approach: if a reviewer gave evidence of a materially simpler approach and it holds, the verdict is "needs a design conversation".

Write the final report in the section 7 template, with "Found by" on every finding and the Scope line naming the seats that completed. Then one more line: "Reviewer yield: sol <admitted>/<raised>, opus <a>/<r>, neon <a>/<r>".
```

## 4. Check and deliver

Before showing the report, the central session checks it the way it would check any delegate's work:

- Open the cited `file:line` of every Critical and High finding and confirm the proof is there.
- Each `not met` or `unproven` criterion points at a finding.
- Nothing a reviewer raised is missing from both the findings and Dismissed.

Fix what fails, then deliver the report as SKILL.md step 7, including the "Reviewer yield" line. Keep the packet directory until the session ends; its path goes on the last line of the report.
