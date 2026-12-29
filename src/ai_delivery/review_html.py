"""An offline, script-free view of the same observations as the CLI."""

import os
import tempfile
from base64 import b64encode
from hashlib import sha256
from html import escape

from .change import VERDICTS

STYLE = """
*{box-sizing:border-box}
body{margin:0 auto;padding:clamp(1rem,5vw,3rem);max-width:48rem;background:#f8f7f2;
color:#192f34;font:1rem/1.55 system-ui,sans-serif;overflow-wrap:anywhere}
header{border-top:5px solid #185d64;padding-top:1rem}
h1{font:600 clamp(1.7rem,5vw,2.4rem)/1.2 Georgia,serif;margin:0 0 1rem}
h2{font-size:1.15rem;margin:1.6rem 0 .4rem}
details{background:#fff;border:1px solid #c7d0cd;margin:.7rem 0;padding:1rem}
summary{cursor:pointer;font-weight:650}
summary:focus-visible{outline:3px solid #176a8a;outline-offset:4px}
li{margin:.35rem 0}ul{padding-left:1.2rem}
.HOLD{border-left:5px solid #a93c26}.INCONCLUSIVE{border-left:5px solid #a06712}
.PASS{border-left:5px solid #187357}
footer{margin-top:1.7rem;border-top:1px solid #9aafab;color:#364f52}
"""


def write_review(path, title, inventory, issues, reports, action, provenance, limit):
    style_hash = b64encode(sha256(STYLE.encode()).digest()).decode()
    warnings = "".join(f"<p><strong>{escape(issue)}</strong></p>" for issue in issues)
    cards = []
    for number, (code, reason, facts) in enumerate(reports, 1):
        verdict = VERDICTS[code]
        items = "".join(f"<li>{escape(fact)}</li>" for fact in facts)
        cards.append(
            f'<details class="{verdict}" {"open" if code else ""}>'
            f"<summary>Report {number} · {verdict}</summary>"
            f"<p>{escape(reason)}</p><ul>{items}</ul></details>"
        )
    page = f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'sha256-{style_hash}'; base-uri 'none'; form-action 'none'">
<title>{escape(title)}</title><style>{STYLE}</style>
<header><h1>{escape(title)}</h1><p>{escape(action)}</p><p>{escape(inventory)}</p>{warnings}</header>
<main><h2>Supplied reports</h2><p>Numbered in input order. Open each report to inspect its checks.</p>
{"".join(cards)}</main>
<footer><p>{escape(provenance)}</p><p>{escape(limit)}</p></footer></html>"""
    # A short write can leave a PASS title without its evidence. Publish only
    # after close succeeds, and let an existing destination win the race.
    with tempfile.TemporaryDirectory(dir=path.parent, prefix=".report-") as work:
        staged = os.path.join(work, "data")
        with open(
            staged, "xb", opener=lambda name, flags: os.open(name, flags, 0o600)
        ) as stream:
            stream.write(page.encode("utf-8"))
        os.link(staged, path)
