"""Render loop traces as one self-contained HTML page (no JS, no external requests)."""
from __future__ import annotations

import html

STOP_LABEL = {
    "visible_tests_pass": "stopped: visible tests pass",
    "no_progress": "stopped: same failures twice (no progress)",
    "max_iters": "stopped: iteration budget used up",
}


def _pct(v: dict) -> float:
    return v["passed"] / v["total"] if v["total"] else 0.0


def chart(trace: dict, w: int = 360, h: int = 150) -> str:
    its = trace["iterations"]
    pad_l, pad_r, pad_t, pad_b = 34, 12, 10, 26
    iw, ih = w - pad_l - pad_r, h - pad_t - pad_b
    n = max(len(its), 2)

    def xy(i, rate):
        return pad_l + iw * i / (n - 1), pad_t + ih * (1 - rate)

    parts = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Pass rate per iteration for {html.escape(trace["task"])}">']
    for r in (0, 0.5, 1):
        y = pad_t + ih * (1 - r)
        parts.append(f'<line x1="{pad_l}" x2="{w - pad_r}" y1="{y}" y2="{y}" class="grid"/>'
                     f'<text x="{pad_l - 6}" y="{y + 4}" class="ax" text-anchor="end">{int(r * 100)}%</text>')
    for idx, it in enumerate(its):
        x, _ = xy(idx, 0)
        parts.append(f'<text x="{x}" y="{h - 8}" class="ax" text-anchor="middle">#{it["i"]}</text>')
    for key, cls in (("heldout", "held"), ("visible", "vis")):
        pts = [xy(idx, _pct(it[key])) for idx, it in enumerate(its)]
        if len(pts) > 1:
            parts.append(f'<polyline class="{cls}" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}"/>')
        parts += [f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="3.5"/>' for x, y in pts]
    parts.append("</svg>")
    return "".join(parts)


def _first_try(trace: dict) -> str:
    it = trace["iterations"][0]
    ok = it["visible"]["passed"] == it["visible"]["total"]
    msg = "Passed on the first attempt, no feedback round needed." if ok else "Stopped after one attempt."
    return f'<p class="one">{msg}</p>'


def card(trace: dict) -> str:
    vis, held = trace["final_visible"], trace["final_heldout"]
    gap = _pct(vis) - _pct(held)
    if trace["stop_reason"] != "visible_tests_pass":
        verdict = ("bad", "Did not converge, needs a human")
    elif held["passed"] < held["total"]:
        verdict = ("warn", f"Overfit: held-out {gap * 100:.0f} points lower")
    else:
        verdict = ("ok", "Held-out tests agree")
    rows = []
    for it in trace["iterations"]:
        fails = "".join(f"<li><code>{html.escape(f['test'])}</code> {html.escape(f['message'])}</li>"
                        for f in it["visible"]["failures"]) or "<li class=muted>none</li>"
        rows.append(f"<tr><td>#{it['i']}</td><td>{it['visible']['passed']}/{it['visible']['total']}</td>"
                    f"<td>{it['heldout']['passed']}/{it['heldout']['total']}</td><td><ul>{fails}</ul></td></tr>")
    return f"""<section class="card">
  <header><h2>{html.escape(trace['task'])}</h2><span class="tag {verdict[0]}">{verdict[1]}</span></header>
  <p class="meta">{len(trace['iterations'])} iteration{'s' if len(trace['iterations']) != 1 else ''} · {STOP_LABEL.get(trace['stop_reason'], trace['stop_reason'])} ·
     final: visible {vis['passed']}/{vis['total']}, held-out {held['passed']}/{held['total']}</p>
  {chart(trace) if len(trace['iterations']) > 1 else _first_try(trace)}
  <details><summary>Iterations and the feedback the model saw</summary>
  <table><thead><tr><th>iter</th><th>visible</th><th>held-out</th><th>visible-test failures fed back</th></tr></thead>
  <tbody>{''.join(rows)}</tbody></table></details>
</section>"""


CSS = """
:root{--paper:#EEF1F5;--ink:#161B33;--cobalt:#2F43C8;--green:#0E7A62;--amber:#A35A00;--red:#B42318;--grey:#5A6178;--line:#D3D8E3;--card:#fff}
@media (prefers-color-scheme:dark){:root{--paper:#11142A;--ink:#E7EAF3;--cobalt:#8C9BFF;--green:#46C29D;--amber:#F0A650;--red:#FF8A80;--grey:#9AA1B8;--line:#2A3050;--card:#181C38}}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
main{max-width:1180px;margin:0 auto;padding:32px 24px 48px}
h1{font:600 26px/1.2 Bahnschrift,'DIN Alternate','Avenir Next Condensed',system-ui;margin:0 0 4px;letter-spacing:.01em}
.lede{color:var(--grey);max-width:72ch;margin:0 0 20px}
.legend{display:flex;gap:18px;font-size:13px;color:var(--grey);margin-bottom:18px}
.legend i{display:inline-block;width:18px;height:0;border-top:2.5px solid var(--cobalt);vertical-align:middle;margin-right:6px}
.legend i.h{border-top:2.5px dashed var(--amber)}
.grid-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px}
.card header{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
h2{font:600 18px/1.2 ui-monospace,Consolas,monospace;margin:0}
.meta{color:var(--grey);font-size:13px;margin:6px 0 8px}
.tag{font-size:12px;font-weight:600;padding:2px 8px;border-radius:99px;white-space:nowrap}
.tag.ok{color:var(--green);background:color-mix(in srgb,var(--green) 12%,transparent)}
.tag.warn{color:var(--amber);background:color-mix(in srgb,var(--amber) 14%,transparent)}
.tag.bad{color:var(--red);background:color-mix(in srgb,var(--red) 12%,transparent)}
svg{width:100%;height:auto;display:block}
.grid{stroke:var(--line)}.ax{fill:var(--grey);font:11px ui-monospace,monospace}
polyline{fill:none;stroke-width:2.5}polyline.vis{stroke:var(--cobalt)}polyline.held{stroke:var(--amber);stroke-dasharray:5 4}
circle.vis{fill:var(--cobalt)}circle.held{fill:var(--amber)}
details{margin-top:8px;font-size:13px}summary{cursor:pointer;color:var(--cobalt)}
table{width:100%;border-collapse:collapse;margin-top:8px}th,td{text-align:left;vertical-align:top;padding:6px 6px;border-top:1px solid var(--line)}
th{font-weight:600;color:var(--grey)}ul{margin:0;padding-left:16px}code{font:12px ui-monospace,Consolas,monospace}.muted{color:var(--grey)}
p.one{margin:14px 0;padding:14px;border:1px dashed var(--line);border-radius:8px;color:var(--grey);font-size:13px}
.mode{display:inline-block;margin:4px 0 10px;font:12px ui-monospace,Consolas,monospace;color:var(--cobalt);border:1px solid var(--line);border-radius:6px;padding:2px 8px}
footer{margin-top:24px;color:var(--grey);font-size:12px}
"""


def _mode_note(mode: str) -> str:
    if "synthetic" in mode:
        return "Synthetic recordings are hand-written example attempts, not model output."
    if "live" in mode:
        return "Real model output. Every prompt, raw reply and attempt is saved in tasks/&lt;name&gt;/recordings/live/."
    return ""


def render(traces: list[dict], mode: str) -> str:
    total = len(traces)
    converged = sum(t["stop_reason"] == "visible_tests_pass" for t in traces)
    gaps = sum(t["stop_reason"] == "visible_tests_pass" and t["final_heldout"]["passed"] < t["final_heldout"]["total"]
               for t in traces)
    first = sum(len(t["iterations"]) == 1 and t["stop_reason"] == "visible_tests_pass" for t in traces)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loop Lab report</title><style>{CSS}</style></head><body><main>
<h1>Loop Lab · generate → verify → fix</h1>
<p class="mode">Mode: {html.escape(mode)}</p>
<p class="lede">{total} tasks · {converged} reached "all visible tests pass" ({first} on the first attempt) · {gaps} of those still {"fails" if gaps == 1 else "fail"} held-out tests the model never saw.
The loop only sees visible-test failures; held-out tests are an independent check that the fix generalised.</p>
<div class="legend"><span><i></i>visible tests (fed back to the model)</span><span><i class="h"></i>held-out tests (never shown)</span></div>
<div class="grid-cards">{''.join(card(t) for t in traces)}</div>
<footer>Mode: {html.escape(mode)}. {_mode_note(mode)}</footer>
</main></body></html>"""
