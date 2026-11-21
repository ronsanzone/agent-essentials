#!/usr/bin/env python3
"""usage: build.py spec.json out.html

Builds a reply pack: one card per review thread with the reviewer's comments and the code they were
left on, the change as a side-by-side diff, the rationale, an optional Mermaid diagram, the evidence,
and the reply to post. Comments come from `gh api`; diffs from `git diff` in each named checkout, so a
rebuild picks up new commits. Every diagram is parsed with Pele before the page is written.
"""
import functools, html, json, os, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PELE_HOME = Path(os.environ.get("REPLY_PACK_CACHE", Path.home() / ".cache" / "reply-pack"))
HUNK_LINES = 14

spec = json.load(open(sys.argv[1]))
repo = spec["repo"]


def sh(*args, cwd=None, stdin=None):
    return subprocess.run(args, cwd=cwd, input=stdin, check=True, capture_output=True, text=True).stdout


@functools.cache
def comment(cid):
    return json.loads(sh("gh", "api", f"repos/{repo}/pulls/comments/{cid}"))


def esc(s):
    return html.escape(s, quote=True)


def check_diagrams():
    diagrams = [[f"card {n} ({i['title']})", i["diagram"]] for n, i in enumerate(spec["items"], 1) if i.get("diagram")]
    if not diagrams:
        return
    pele = PELE_HOME / "node_modules" / "pele"
    if not pele.exists():
        sh("npm", "install", "--silent", "--prefix", str(PELE_HOME), "pele@1")
    r = subprocess.run(["node", str(HERE / "check_diagrams.mjs"), str(pele)], input=json.dumps(diagrams),
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit("diagram parse errors:\n" + r.stdout + r.stderr)


def hunk_html(hunk):
    cls = {"+": "add", "-": "del"}
    lines = hunk.splitlines()[1:][-HUNK_LINES:]
    return '<pre class="hunk">' + "".join(f'<span class="{cls.get(l[:1], "ctx")}">{esc(l)}</span>' for l in lines) + "</pre>"


def diff_html(d, reviewed):
    base, head = d.get("base", reviewed), d.get("head", "HEAD")
    text = sh("git", "diff", "--no-color", f"{base}..{head}", "--", *d["paths"], cwd=os.path.expanduser(d["checkout"]))
    return (f'<h4>{esc(d["label"])} <span class="muted"><code>{esc(base[:12])}..{esc(head[:12])}</code></span></h4>'
            f'<div class="diff" data-diff="{esc(text)}"></div>')


def card(n, item):
    first = comment(item["comments"][0])
    said = "".join(
        f'<div class="comment"><div class="who"><b>{esc(c["user"]["login"])}</b> on '
        f'<a href="{esc(c["html_url"])}"><code>{esc(c["path"].split("/")[-1])}:{c.get("line") or c.get("original_line")}</code></a>'
        f' <span class="muted">{esc(c["created_at"][:10])}</span></div><blockquote>{esc(c["body"])}</blockquote></div>'
        for c in map(comment, item["comments"]))
    diffs = "".join(diff_html(d, first["original_commit_id"]) for d in item.get("diffs", [])) \
        or '<p class="muted">No code change for this thread.</p>'
    diagram = f'<h3>Picture</h3><pre class="mermaid">{esc(item["diagram"])}</pre>' if item.get("diagram") else ""
    evidence = "".join(f"<li>{e}</li>" for e in item.get("evidence", []))
    if item.get("reply"):
        targets = ", ".join(f"r{c}" for c in item["post_to"])
        reply = (f'<h3>Reply <span class="muted">posted to {targets}</span></h3><div class="reply">'
                 f'<button onclick="navigator.clipboard.writeText(this.nextElementSibling.innerText);this.textContent=\'Copied\'">Copy</button>'
                 f'<pre>{esc(item["reply"])}</pre></div>')
    else:
        reply = f'<h3>Reply</h3><p class="muted">{esc(item.get("no_reply", "No reply."))}</p>'
    return f"""
<section class="card" id="c{n}">
  <h2>{n}. {esc(item["title"])}</h2>
  <div class="grid">
    <div><h3>What they said</h3>{said}</div>
    <div><h3>The code they commented on</h3>{hunk_html(first["diff_hunk"])}</div>
  </div>
  <h3>Change</h3>{diffs}
  <h3>Why</h3><div class="why">{item["rationale"]}</div>
  {diagram}
  {f'<h3>Evidence</h3><ul>{evidence}</ul>' if evidence else ''}
  {reply}
</section>"""


check_diagrams()
cards = "".join(card(n, i) for n, i in enumerate(spec["items"], 1))
toc = "".join(f'<li><a href="#c{n}">{esc(i["title"])}</a></li>' for n, i in enumerate(spec["items"], 1))
page = f"""<!doctype html><html><head><meta charset="utf-8"><title>{esc(spec["title"])}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/diff2html/bundles/css/diff2html.min.css">
<script src="https://cdn.jsdelivr.net/npm/diff2html/bundles/js/diff2html-ui.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/pele@1/dist/pele.global.js"></script>
<style>
body {{ font: 15px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; color: #1f2328; max-width: 1280px; margin: 24px auto; padding: 0 20px; }}
h1 {{ font-size: 24px; margin-bottom: 4px; }} h2 {{ font-size: 20px; margin: 0 0 12px; }} h4 {{ font-size: 14px; margin: 12px 0 6px; }}
h3 {{ font-size: 15px; margin: 20px 0 8px; text-transform: uppercase; letter-spacing: .04em; color: #59636e; }}
.muted {{ color: #59636e; font-weight: normal; }} code {{ font-size: 13px; background: #f6f8fa; padding: 1px 4px; border-radius: 4px; }}
.card {{ border: 1px solid #d1d9e0; border-radius: 10px; padding: 20px 24px; margin: 24px 0; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
.comment blockquote {{ margin: 6px 0 14px; padding: 8px 12px; border-left: 3px solid #d1d9e0; background: #f6f8fa; white-space: pre-wrap; }}
pre.hunk {{ font: 12.5px/1.45 ui-monospace, Menlo, monospace; border: 1px solid #d1d9e0; border-radius: 6px; padding: 8px 0; overflow-x: auto; }}
pre.hunk span {{ display: block; padding: 0 10px; white-space: pre; }} pre.hunk .add {{ background: #dafbe1; }} pre.hunk .del {{ background: #ffebe9; }}
.why p, .why li {{ margin: 4px 0; }}
.reply {{ position: relative; border: 1px solid #1f6feb; border-radius: 8px; background: #f0f6ff; }}
.reply pre {{ white-space: pre-wrap; font: 14px/1.5 -apple-system, sans-serif; margin: 0; padding: 14px 80px 14px 16px; }}
.reply button {{ position: absolute; top: 8px; right: 8px; }}
pre.mermaid {{ background: none; }} .pele {{ --pele-accent: #1f6feb; max-width: 100%; }} .d2h-file-header {{ display: none; }}
</style></head><body>
<h1>{esc(spec["title"])}</h1>
<p>{spec["intro"]}</p>
<ol>{toc}</ol>
{cards}
<script>
for (const el of document.querySelectorAll('.diff')) {{
  const ui = new Diff2HtmlUI(el, el.dataset.diff, {{ drawFileList: false, matching: 'lines', outputFormat: 'side-by-side', highlight: true }});
  ui.draw(); ui.highlightCode();
}}
for (const el of document.querySelectorAll('pre.mermaid')) pele.mount(el, el.textContent);
</script></body></html>"""
Path(sys.argv[2]).write_text(page)
print(sys.argv[2])
