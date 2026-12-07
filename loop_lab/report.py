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


# ---------------------------------------------------------------- matrix view

COLUMNS = ["haiku-spec", "haiku-blind", "sonnet-spec", "sonnet-blind"]


def _full(v: dict) -> bool:
    return v["total"] > 0 and v["passed"] == v["total"]


def classify(trace: dict) -> tuple[str, str]:
    """(css class, label) for one run."""
    n = len(trace["iterations"])
    if trace["stop_reason"] == "visible_tests_pass":
        if not _full(trace["final_heldout"]):
            return "warn", "overfit"
        return ("ok", "first try") if n == 1 else ("ok", f"fixed in {n}")
    if trace["stop_reason"] == "no_progress":
        return "bad", "stalled"
    return "bad", "budget out"


def column_stats(runs: list[dict]) -> dict:
    first = [r["iterations"][0] for r in runs]
    return {
        "n": len(runs),
        "first_visible": sum(_full(i["visible"]) for i in first),
        "final_visible": sum(_full(r["final_visible"]) for r in runs),
        "first_heldout": sum(_full(i["heldout"]) for i in first),
        "final_heldout": sum(_full(r["final_heldout"]) for r in runs),
        "first_rate": sum(_pct(i["heldout"]) for i in first) / len(runs) if runs else 0,
        "final_rate": sum(_pct(r["final_heldout"]) for r in runs) / len(runs) if runs else 0,
        "overfit": sum(classify(r)[1] == "overfit" for r in runs),
        "stuck": sum(classify(r)[1] in ("stalled", "budget out") for r in runs),
    }


def headline(stats: dict[str, dict]) -> list[str]:
    """Findings computed from the data, strongest first. No hand-written claims."""
    out = []
    by_mode = {}
    for c, s in stats.items():
        m = c.rsplit("-", 1)[-1]
        agg = by_mode.setdefault(m, {"n": 0, "full": 0, "vis": 0})
        agg["n"] += s["n"]; agg["full"] += s["final_heldout"]; agg["vis"] += s["final_visible"]
    if {"spec", "blind"} <= by_mode.keys():
        sp, bl = by_mode["spec"], by_mode["blind"]
        out.append(f"With the written spec, {sp['full']} of {sp['n']} runs passed every held-out test. "
                   f"Blind (tests only), {bl['vis']} of {bl['n']} runs passed every visible test "
                   f"but only {bl['full']} passed every held-out test.")
    gains = sorted(((s["final_heldout"] - s["first_heldout"], c) for c, s in stats.items() if s["n"]), reverse=True)
    if gains and gains[0][0] > 0:
        g, c = gains[0]
        s = stats[c]
        out.append(f"The feedback loop raised {c.replace('-', ' · ')} from {s['first_heldout']}/{s['n']} to "
                   f"{s['final_heldout']}/{s['n']} tasks passing every held-out test "
                   f"(mean held-out score {s['first_rate'] * 100:.0f}% → {s['final_rate'] * 100:.0f}%).")
    else:
        out.append("The feedback loop did not raise the number of tasks passing every held-out test in any column.")
    vis_fixed = sum(s["final_visible"] - s["first_visible"] for s in stats.values())
    if vis_fixed > 0:
        out.append(f"The loop did fix visible-test failures: {vis_fixed} runs failed visible tests on the first "
                   f"attempt and passed them after feedback.")
    blind_over = sum(s["overfit"] for c, s in stats.items() if c.endswith("blind"))
    spec_over = sum(s["overfit"] for c, s in stats.items() if c.endswith("spec"))
    blind_n = sum(s["n"] for c, s in stats.items() if c.endswith("blind"))
    spec_n = sum(s["n"] for c, s in stats.items() if c.endswith("spec"))
    if blind_n or spec_n:
        out.append(f"Overfit (all visible tests pass, some held-out tests fail): {blind_over} of {blind_n} blind runs, "
                   f"{spec_over} of {spec_n} spec runs.")
    stuck = sum(s["stuck"] for s in stats.values())
    total = sum(s["n"] for s in stats.values())
    out.append(f"{stuck} of {total} runs stopped without passing the visible tests (stalled or out of budget).")
    return out


def _cell_html(trace: dict | None) -> str:
    if trace is None:
        return '<td class="na">not run</td>'
    cls, label = classify(trace)
    first, v, h = trace["iterations"][0]["heldout"], trace["final_visible"], trace["final_heldout"]
    shift = f'{first["passed"]}→{h["passed"]}' if first["passed"] != h["passed"] else f'{h["passed"]}'
    return (f'<td><span class="tag {cls}">{label}</span>'
            f'<div class="nums">{len(trace["iterations"])} it · vis {v["passed"]}/{v["total"]} · '
            f'held {shift}/{h["total"]}</div></td>')


def render_matrix(results: dict[str, dict[str, dict]], note: str = "") -> str:
    cols = [c for c in COLUMNS if any(c in r for r in results.values())]
    cols += sorted({c for r in results.values() for c in r} - set(cols))
    stats = {c: column_stats([r[c] for r in results.values() if c in r]) for c in cols}
    lines = headline(stats)
    head = "".join(f"<th>{html.escape(c.replace('-', ' · '))}</th>" for c in cols)
    body = "".join(f"<tr><th class=task>{html.escape(t)}</th>{''.join(_cell_html(r.get(c)) for c in cols)}</tr>"
                   for t, r in sorted(results.items()))

    def srow(label, fn):
        return f"<tr><th class=task>{label}</th>" + "".join(f"<td class=sum>{fn(stats[c])}</td>" for c in cols) + "</tr>"

    summary = (srow("held-out all pass: 1st attempt → final",
                    lambda s: f"{s['first_heldout']}/{s['n']} → <b>{s['final_heldout']}/{s['n']}</b>")
               + srow("mean held-out score: 1st → final",
                      lambda s: f"{s['first_rate'] * 100:.0f}% → <b>{s['final_rate'] * 100:.0f}%</b>")
               + srow("overfit / stuck", lambda s: f"{s['overfit']} / {s['stuck']}"))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loop Lab · experiment matrix</title><style>{CSS}{MATRIX_CSS}</style></head><body><main>
<h1>Loop Lab · experiment matrix</h1>
<p class="mode">live runs via claude-cli · one run per cell · ≤5 iterations</p>
<p class="finding">{html.escape(lines[0])}</p>
<ul class="findings">{''.join(f'<li>{html.escape(l)}</li>' for l in lines[1:])}</ul>
<p class="lede"><b>spec</b>: the model reads the written spec. <b>blind</b>: it gets only the function signature and learns
from visible-test failures. Held-out tests are never shown in either mode. “held a→b” = held-out tests passed on the first
attempt → after the loop. To save quota, sonnet blind ran only where haiku blind missed held-out tests; the sonnet spec column is the earlier run of the first six tasks.</p>
<table class="matrix"><thead><tr><th></th>{head}</tr></thead><tbody>{body}</tbody>
<tfoot>{summary}</tfoot></table>
<footer>{html.escape(note)}</footer>
</main></body></html>"""


MATRIX_CSS = """
main{max-width:1240px}
.finding{font-size:19px;font-weight:600;max-width:70ch;margin:8px 0 6px;line-height:1.35}
.findings{color:var(--grey);margin:0 0 14px;padding-left:18px}
table.matrix{width:100%;border-collapse:separate;border-spacing:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.matrix th,.matrix td{padding:8px 10px;border-top:1px solid var(--line);text-align:left;vertical-align:top}
.matrix thead th{border-top:0;font:600 13px ui-monospace,Consolas,monospace;color:var(--grey)}
.matrix th.task{font:600 14px ui-monospace,Consolas,monospace;white-space:nowrap}
.matrix tfoot th.task{font:600 12px system-ui;color:var(--grey);white-space:normal}
.matrix tfoot td,.matrix tfoot th{background:color-mix(in srgb,var(--paper) 55%,var(--card))}
.nums{font:12px ui-monospace,Consolas,monospace;color:var(--grey);margin-top:4px}
td.na{color:var(--grey);font-size:12px;opacity:.7}
td.sum{font:13px ui-monospace,Consolas,monospace}
"""
