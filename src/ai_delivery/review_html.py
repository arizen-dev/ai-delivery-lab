"""An offline, script-free view of the same observations as the CLI."""

import os
import tempfile
from base64 import b64encode
from hashlib import sha256
from html import escape

from .change import VERDICTS, Inspection

STYLE = """
*{box-sizing:border-box}
:root{--ink:#172e35;--muted:#415b63;--line:#c8d6d6;--teal:#115c61;--paper:#fcfdfc;
  --field:#edf4f3;--accent:var(--teal);--wash:var(--field)}
body{margin:0 auto;max-width:62rem;padding:0 2rem 2rem;background:var(--paper);color:var(--ink);
  overflow-wrap:anywhere;font:1rem/1.5 system-ui,sans-serif;font-variant-numeric:tabular-nums}
.HOLD{--accent:#963721;--wash:#fff0e8}
.INCONCLUSIVE{--accent:#805315;--wash:#fff6d8}
.PASS{--accent:#14644d;--wash:#e7f5ef}
.brand,h1,.tools,.metrics{display:flex;align-items:center;gap:.6rem 1rem;flex-wrap:wrap}
.brand,.tools{justify-content:space-between}
.brand{font-size:.875rem;letter-spacing:.02em;color:var(--muted);padding:1.15rem 0;
  border-bottom:1px solid var(--line)}
.brand strong{font-size:1rem;color:var(--teal)}
header{padding:1.5rem 0 1.15rem}
h1,h2,p{margin:0}
h1{font-size:1.875rem;line-height:1.2;letter-spacing:-.03em}
h2{font-size:1.2rem;line-height:1.3}
.status{background:var(--wash);color:var(--accent);font-size:.875rem;letter-spacing:.06em;
  padding:.42rem .65rem;border-radius:.28rem}
header p{max-width:72ch;margin-top:.7rem}
.notice{color:var(--accent);font-weight:650}
.metrics{border-block:1px solid var(--line);margin:0 0 1.7rem;padding:.95rem 0;gap:.4rem 1.5rem}
.metrics p{display:flex;align-items:baseline;gap:.4rem;flex-wrap:wrap}
.metrics p+p{flex:1 1 16rem;font-size:.925rem;color:var(--muted);text-wrap:pretty}
.add{color:#17624e}.remove{color:#973823}
.tools{margin:.65rem 0}
a{color:var(--teal);text-underline-offset:.2em}
a:hover,summary:hover .name{text-decoration:underline;text-decoration-thickness:2px}
:focus-visible,details:target{outline:3px solid #12669e;outline-offset:3px}
.sub,footer,label,.key{font-size:.9rem;color:var(--muted)}
.sub{margin:.3rem 0 .65rem;max-width:74ch}
input{width:1.1rem;height:1.1rem;vertical-align:middle;accent-color:var(--teal);margin:0 .4rem 0 0}
label{cursor:pointer;display:inline-block;padding:.55rem 0}
#findings:checked~.list details.PASS{display:none}
.list{border-top:2px solid var(--ink);margin-top:.65rem}
.key,.row{display:grid;grid-template-columns:1.35fr 1fr 1.4fr 1.05fr;gap:.65rem;align-items:center}
.key{padding:.65rem 2rem .65rem .75rem;font-size:.82rem;font-weight:600;background:var(--field)}
details{border-bottom:1px solid var(--line);scroll-margin-top:1rem}
summary{list-style:none;padding:.95rem 2rem .95rem .75rem;position:relative;cursor:pointer}
summary::-webkit-details-marker{display:none}
summary::after{content:"";position:absolute;right:.85rem;top:1.32rem;width:.44rem;height:.44rem;
  border:solid currentColor;border-width:0 2px 2px 0;transform:rotate(45deg)}
details[open] summary::after{transform:rotate(225deg);top:1.55rem}
summary:hover{background:var(--field)}
.row{font-size:.94rem}
.name{color:var(--accent);font-weight:700}
.row small{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.reason{display:block;color:var(--muted);margin-top:.5rem;font-size:.9rem}
.evidence{padding:0 .75rem 1.1rem}
.evidence ul{list-style:none;margin:0;padding:.6rem .9rem;background:var(--field);font-size:.91rem}
.evidence li{padding:.24rem 0;display:grid;grid-template-columns:6rem 1fr}
.evidence b{font-weight:600}
footer{padding-top:1.4rem;max-width:78ch}
footer p+p{margin-top:.45rem}
@media(max-width:46rem){
  body{padding:0 1rem 1.5rem}header{padding-top:1.15rem}
  h1{font-size:1.5rem}.brand{padding:.85rem 0}.key{display:none}
  .row{grid-template-columns:minmax(0,1fr) minmax(0,1fr);align-items:start}
  .name,.row .loss{grid-column:1/-1}
  .row small{display:block;position:static;width:auto;height:auto;clip-path:none;color:var(--muted);font-size:.8rem}
  .loss{grid-row:3}.tools{align-items:flex-start}
  .metrics{margin-bottom:1.2rem}.evidence ul{padding:.45rem}.evidence li{display:block}
  .evidence b{display:block}
}
@media print{
  body{padding:0;font-size:10pt;background:transparent}
  .tools a,input,label,.sub{display:none}
  #findings:checked~.list details.PASS{display:block}
  details{break-inside:avoid}
  details::details-content{content-visibility:visible;display:block}
  details:target{outline:none}summary::after{display:none}
  .key{display:none}.row{display:flex;flex-wrap:wrap;gap:.25rem 1rem}
  .row small{display:inline;position:static;width:auto;height:auto;clip-path:none}.reason,.row,.evidence ul{font-size:9pt}
}
"""


def _duration(delta):
    if delta is None:
        return "Unavailable"
    whole, part = divmod(abs(delta), 1_000_000)
    number = f"{whole}.{part:06d}".rstrip("0").rstrip(".")
    sign = "+" if delta > 0 else "−" if delta < 0 else ""
    return f"{sign}{number} ms"


def _row(number: int, report: Inspection, *, expand: bool):
    verdict = VERDICTS[report.code]
    comparison = report.comparison
    passed = losses = delta = "Unavailable"
    if comparison and comparison.required:
        passed = f"{comparison.required - comparison.lost}/{comparison.required}"
        losses = (
            ", ".join(
                f"{count} {label}"
                for count, label in (
                    (comparison.absent, "absent"),
                    (comparison.failed, "failed"),
                    (comparison.skipped, "skipped"),
                )
                if count
            )
            or "None"
        )
        delta = _duration(comparison.max_delta_ns)
    reason = (
        f'<span class="reason">{escape(report.reason)}</span>' if report.code else ""
    )
    items = []
    for fact in report.details:
        label, _, value = fact.partition(" | ")
        items.append(
            f"<li><b>{escape(label)}</b> {escape(value.replace(' | ', ' · '))}</li>"
        )
    return f"""<details class="{verdict}" id="report-{number}" {"open" if expand else ""}>
<summary><span class="row"><span class="name">Report {number} · {verdict}</span>
<strong><small>Required passed </small>{passed}</strong>
<span class="loss"><small>Lost passes </small>{losses}</span>
<span><small>Max time change </small>{delta}</span></span>{reason}</summary>
<div class="evidence"><ul>{"".join(items)}</ul></div></details>"""


def _patch(reports):
    totals = {report.patch for report in reports}
    if not totals or None in totals:
        return "Patch totals unavailable"
    if len(totals) != 1:
        return "Patch totals differ across reports"
    stats = totals.pop()
    files = "file" if stats.files == 1 else "files"
    return (
        f"<strong>{stats.files} {files}</strong>"
        f'<span class="add">+{stats.added} added</span>'
        f'<span class="remove">−{stats.removed} removed</span>'
        f"<span>{stats.binary} binary</span>"
    )


def write_review(
    path, code, title, inventory, issues, reports, action, provenance, limit
):
    style_hash = b64encode(sha256(STYLE.encode()).digest()).decode()
    warnings = "".join(f'<p class="notice">{escape(issue)}</p>' for issue in issues)
    verdict = VERDICTS[code]
    heading = title.removesuffix(f" · {verdict}")
    findings = sum(bool(report.code) for report in reports)
    first = next(
        (i for i, report in enumerate(reports, 1) if code and report.code == code), None
    )
    jump = (
        f'<a href="#report-{first}">First {verdict} · Report {first}</a>'
        if first and len(reports) > 1
        else ""
    )
    controls = ""
    if 0 < findings < len(reports):
        controls = (
            '<input type="checkbox" id="findings" aria-controls="reports">'
            f'<label for="findings">Show findings only ({findings} of {len(reports)})</label>'
        )
    if first and not reports[-1].code:
        warnings += (
            f'<p class="notice">The last report passed. Report {first} '
            "still needs review.</p>"
        )
    rows = "".join(
        _row(i, report, expand=len(reports) == 1) for i, report in enumerate(reports, 1)
    )
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'sha256-{style_hash}'; base-uri 'none'; form-action 'none'">
<title>{escape(title)}</title><style>{STYLE}</style></head>
<body><div class="brand"><strong>AI Delivery Lab</strong><span>Offline review</span></div>
<header class="{verdict}"><h1>{escape(heading)} <span class="status">{verdict}</span></h1>
<p>{escape(action)}</p>{warnings}</header>
<main><div class="metrics"><p>{_patch(reports)}</p><p>{escape(inventory)}</p></div>
<div class="tools"><h2>Compare reports</h2>{jump}</div>
<p class="sub">Open a report to compare it with the baseline. Reports follow input order.
Time shows the largest measured difference (current minus baseline) among required tests.</p>
{controls}<div class="list" id="reports">
<div class="key" aria-hidden="true"><span>Report and result</span><span>Required passed</span>
<span>Lost passes</span><span>Max time change</span></div>
{rows}</div></main>
<footer><p>{escape(provenance)}</p><p>{escape(limit)}</p></footer></body></html>"""
    # A short write can leave a PASS title without its evidence. Publish only
    # after close succeeds, and let an existing destination win the race.
    with tempfile.TemporaryDirectory(dir=path.parent, prefix=".report-") as work:
        staged = os.path.join(work, "data")
        with open(
            staged, "xb", opener=lambda name, flags: os.open(name, flags, 0o600)
        ) as stream:
            stream.write(page.encode("utf-8"))
        os.link(staged, path)
