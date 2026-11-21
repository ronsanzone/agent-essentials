#!/usr/bin/env python3
"""usage: post.py spec.json [--dry-run]

Posts each item's `reply` as a reply in every thread listed in its `post_to`, then reads each one
back. Safe to rerun: a thread that already has a reply from you with the same body is skipped.
Never resolves threads. Prints one line per thread: posted, skipped or failed, with the reply URL.
"""
import json, subprocess, sys

spec = json.load(open(sys.argv[1]))
dry = "--dry-run" in sys.argv
repo, pr = spec["repo"], spec["pr"]


def gh(*args):
    return json.loads(subprocess.run(["gh", "api", *args], check=True, capture_output=True, text=True).stdout)


me = gh("user")["login"]
existing = gh("--paginate", "--slurp", f"repos/{repo}/pulls/{pr}/comments")
existing = [c for page in existing for c in page]
failed = 0
for item in spec["items"]:
    for cid in item.get("post_to", []):
        body = item["reply"].strip()
        dup = next((c for c in existing if c.get("in_reply_to_id") == cid and c["user"]["login"] == me
                    and c["body"].strip() == body), None)
        if dup:
            print(f"r{cid}: skipped, already posted {dup['html_url']}")
            continue
        if dry:
            print(f"r{cid}: would post {len(body)} chars")
            continue
        try:
            r = gh("-X", "POST", f"repos/{repo}/pulls/{pr}/comments/{cid}/replies", "-f", f"body={body}")
            back = gh(f"repos/{repo}/pulls/comments/{r['id']}")
            ok = back.get("in_reply_to_id") == cid and back["body"].strip() == body
            print(f"r{cid}: {'posted' if ok else 'posted, read-back mismatch'} {r['html_url']}")
            failed += not ok
        except subprocess.CalledProcessError as e:
            failed += 1
            print(f"r{cid}: failed {e.stderr.strip()}")
sys.exit(1 if failed else 0)
