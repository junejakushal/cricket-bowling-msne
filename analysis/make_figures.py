#!/usr/bin/env python3
"""
Generate crisp, print-ready black-and-white vector SVG figures for the term paper.
Pure Python standard library (zero external dependencies).

Outputs:
  - paper/fig_theory.svg     (2-panel symbolic MSNE best-response + counterintuitive shift)
  - paper/fig_empirical.svg  (2-panel empirical mismatch bar chart + bowler IID scatter)
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from simple_msne_analysis import parse_commentary, z_test_proportions
from collections import Counter, defaultdict


def write_theory_svg(out_path: str):
    """Purely symbolic 2-panel B&W academic figure (no numeric axis ticks)."""
    W, H = 760, 295
    font = "Libertinus Serif, Georgia, Times New Roman, serif"

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<defs>',
        '  <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '    <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#000000"/>',
        '  </marker>',
        '</defs>',
    ]

    # ---------- Panel (a): Best-Response Correspondences ----------
    ax0, ay0, aw, ah = 62, 42, 270, 195
    # Coordinate helpers: p in [0,1] -> x, q in [0,1] -> y
    def px(p): return ax0 + p * aw
    def py(q): return ay0 + (1.0 - q) * ah

    p_star, q_star = 0.36, 0.58

    parts += [
        f'<text x="{ax0 + aw/2}" y="22" text-anchor="middle" font-family="{font}" font-size="13" font-weight="bold" fill="#000">(a) Best Responses &amp; Unique MSNE</text>',
        # Axes frame
        f'<rect x="{ax0}" y="{ay0}" width="{aw}" height="{ah}" fill="none" stroke="#000" stroke-width="1"/>',
        # Origin / 1 ticks
        f'<text x="{ax0}" y="{ay0+ah+16}" text-anchor="middle" font-family="{font}" font-size="11">0</text>',
        f'<text x="{ax0+aw}" y="{ay0+ah+16}" text-anchor="middle" font-family="{font}" font-size="11">1</text>',
        f'<text x="{ax0-10}" y="{ay0+ah+4}" text-anchor="end" font-family="{font}" font-size="11">0</text>',
        f'<text x="{ax0-10}" y="{ay0+5}" text-anchor="end" font-family="{font}" font-size="11">1</text>',
        # p* and q* ticks
        f'<text x="{px(p_star):.1f}" y="{ay0+ah+16}" text-anchor="middle" font-family="{font}" font-size="12" font-style="italic">p*</text>',
        f'<text x="{ax0-10}" y="{py(q_star)+4:.1f}" text-anchor="end" font-family="{font}" font-size="12" font-style="italic">q*</text>',
        # Axis titles
        f'<text x="{ax0 + aw/2}" y="{ay0+ah+36}" text-anchor="middle" font-family="{font}" font-size="11.5">Bowler: Pr(Full) = <tspan font-style="italic">p</tspan></text>',
        f'<text x="18" y="{ay0 + ah/2}" text-anchor="middle" font-family="{font}" font-size="11.5" transform="rotate(-90 18 {ay0 + ah/2})">Batter: Pr(Front) = <tspan font-style="italic">q</tspan></text>',
        # Batter BR(p): solid thick black step function (q=0 for p<p*, vertical at p*, q=1 for p>p*)
        f'<polyline fill="none" stroke="#000" stroke-width="2.4" points="{px(0):.1f},{py(0):.1f} {px(p_star):.1f},{py(0):.1f} {px(p_star):.1f},{py(1):.1f} {px(1):.1f},{py(1):.1f}"/>',
        # Bowler BR(q): dashed black step function (p=1 for q<q*, horizontal at q*, p=0 for q>q*)
        f'<polyline fill="none" stroke="#000" stroke-width="2.0" stroke-dasharray="6,4" points="{px(1):.1f},{py(0):.1f} {px(1):.1f},{py(q_star):.1f} {px(0):.1f},{py(q_star):.1f} {px(0):.1f},{py(1):.1f}"/>',
        # Equilibrium point
        f'<circle cx="{px(p_star):.1f}" cy="{py(q_star):.1f}" r="4.8" fill="#000"/>',
        f'<text x="{px(p_star)+9:.1f}" y="{py(q_star)-8:.1f}" font-family="{font}" font-size="11.5" font-weight="bold">MSNE (<tspan font-style="italic">p*</tspan>, <tspan font-style="italic">q*</tspan>)</text>',
        # Clean inline curve labels
        f'<text x="{px(0.67):.1f}" y="{py(0.90):.1f}" font-family="{font}" font-size="10">Batter BR (solid)</text>',
        f'<text x="{px(0.55):.1f}" y="{py(q_star)+15:.1f}" font-family="{font}" font-size="10">Bowler BR (dashed)</text>',
    ]

    # ---------- Panel (b): Counterintuitive Shift as beta increases (alpha = 0) ----------
    bx0, by0, bw, bh = 445, 42, 285, 195
    def bx(t): return bx0 + t * bw
    def by(v): return by0 + (1.0 - v) * bh

    # Symbolic curve shape: a=1, b=0, c=0, d=1 -> D=2, p*=1/(2+beta), q*=(1+beta)/(2+beta)
    pts_p, pts_q = [], []
    b_max = 3.0
    for i in range(61):
        t = i / 60.0
        beta = t * b_max
        p_v = 1.0 / (2.0 + beta)
        q_v = (1.0 + beta) / (2.0 + beta)
        pts_p.append(f"{bx(t):.1f},{by(p_v):.1f}")
        pts_q.append(f"{bx(t):.1f},{by(q_v):.1f}")

    # Initial point (beta=0) and improved point (beta=1.8 -> t=0.6)
    t0, t1 = 0.0, 0.6
    p0, q0 = 0.5, 0.5
    p1, q1 = 1.0 / 3.8, 2.8 / 3.8

    parts += [
        f'<text x="{bx0 + bw/2}" y="22" text-anchor="middle" font-family="{font}" font-size="13" font-weight="bold" fill="#000">(b) Counterintuitive Effect (Result 3, <tspan font-style="italic">α</tspan> = 0)</text>',
        f'<rect x="{bx0}" y="{by0}" width="{bw}" height="{bh}" fill="none" stroke="#000" stroke-width="1"/>',
        f'<text x="{bx0-10}" y="{by0+bh+4}" text-anchor="end" font-family="{font}" font-size="11">0</text>',
        f'<text x="{bx0-10}" y="{by0+5}" text-anchor="end" font-family="{font}" font-size="11">1</text>',
        f'<text x="{bx0}" y="{by0+bh+16}" text-anchor="middle" font-family="{font}" font-size="11">0</text>',
        f'<text x="{bx0+bw/2}" y="{by0+bh+36}" text-anchor="middle" font-family="{font}" font-size="11.5">Surprise Full-Ball Improvement (<tspan font-style="italic">β</tspan> ↑)</text>',
        f'<text x="{bx0-34}" y="{by0 + bh/2}" text-anchor="middle" font-family="{font}" font-size="11.5" transform="rotate(-90 {bx0-34} {by0 + bh/2})">Equilibrium Probability</text>',
        # Subtle vertical guide at beta > 0
        f'<line x1="{bx(t1):.1f}" y1="{by0}" x2="{bx(t1):.1f}" y2="{by0+bh}" stroke="#000" stroke-width="0.7" stroke-dasharray="2,3"/>',
        f'<text x="{bx(t1):.1f}" y="{by0+bh+16}" text-anchor="middle" font-family="{font}" font-size="11" font-style="italic">β &gt; 0</text>',
        # Curves: p*(beta) solid black, q*(beta) dashed black
        f'<polyline fill="none" stroke="#000" stroke-width="2.4" points="{" ".join(pts_p)}"/>',
        f'<polyline fill="none" stroke="#000" stroke-width="2.0" stroke-dasharray="6,4" points="{" ".join(pts_q)}"/>',
        # Dots at t0 and t1
        f'<circle cx="{bx(t0):.1f}" cy="{by(p0):.1f}" r="3.6" fill="#fff" stroke="#000" stroke-width="1.5"/>',
        f'<circle cx="{bx(t1):.1f}" cy="{by(p1):.1f}" r="4.2" fill="#000"/>',
        f'<circle cx="{bx(t1):.1f}" cy="{by(q1):.1f}" r="4.2" fill="#fff" stroke="#000" stroke-width="1.8"/>',
        # Directional annotations (cleanly left of the beta > 0 vertical guide)
        f'<text x="{bx(0.30):.1f}" y="{by(0.86):.1f}" text-anchor="middle" font-family="{font}" font-size="10.8" font-weight="bold">Batter <tspan font-style="italic">q*</tspan> rises (shifts Front)</text>',
        f'<text x="{bx(0.30):.1f}" y="{by(0.11):.1f}" text-anchor="middle" font-family="{font}" font-size="10.8" font-weight="bold">Bowler <tspan font-style="italic">p*</tspan> falls (fewer Full)</text>',
        # Small arrows emphasizing direction
        f'<line x1="{bx(0.76):.1f}" y1="{by(0.71):.1f}" x2="{bx(0.88):.1f}" y2="{by(0.76):.1f}" stroke="#000" stroke-width="1.2" marker-end="url(#arr)"/>',
        f'<line x1="{bx(0.76):.1f}" y1="{by(0.28):.1f}" x2="{bx(0.88):.1f}" y2="{by(0.23):.1f}" stroke="#000" stroke-width="1.2" marker-end="url(#arr)"/>',
    ]

    parts.append('</svg>')
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts))


def write_empirical_svg(out_path: str, input_dir: str):
    """2-panel pure B&W empirical figure computed live from cleaned_txt."""
    deliveries, _, _ = parse_commentary(input_dir)
    labeled = [d for d in deliveries if d["length"] in ("Full", "Short")]

    # Panel (a) data: 2x2 wicket rates
    cells = defaultdict(list)
    for d in labeled:
        if d["footwork"] in ("Front", "Back"):
            cells[(d["length"], d["footwork"])].append(d)

    bars = [
        ("Full + Front\n(Matched)", cells[("Full", "Front")], False),
        ("Full + Back\n(Mismatched)", cells[("Full", "Back")], True),
        ("Short + Back\n(Matched)", cells[("Short", "Back")], False),
        ("Short + Front\n(Mismatched)", cells[("Short", "Front")], True),
    ]
    bar_vals = [(lbl, sum(x["is_wicket"] for x in arr) / len(arr) * 100.0, len(arr), is_mis)
                for lbl, arr, is_mis in bars]

    # Panel (b) data: per-bowler P(Full | Full) vs P(Full | Short)
    by_bowler = defaultdict(list)
    by_spell = defaultdict(list)
    for d in labeled:
        by_bowler[d["bowler"]].append(d)
        by_spell[(d["match"], d["innings"], d["bowler"])].append(d)

    trans = defaultdict(Counter)
    for (_, _, bowler), seq in by_spell.items():
        for prev, curr in zip(seq, seq[1:]):
            if curr["over"] - prev["over"] <= 2:
                trans[bowler][(prev["length"], curr["length"])] += 1

    pts = []
    for bowler, arr in by_bowler.items():
        bf = [d for d in arr if d["length"] == "Full"]
        bs = [d for d in arr if d["length"] == "Short"]
        if len(bf) < 20 or len(bs) < 20:
            continue
        tr = trans[bowler]
        ff, fs = tr[("Full", "Full")], tr[("Full", "Short")]
        sf, ss = tr[("Short", "Full")], tr[("Short", "Short")]
        z_iid, _ = z_test_proportions(ff, ff + fs, sf, sf + ss)
        pts.append({
            "bowler": bowler.title(),
            "n": len(arr),
            "pff": ff / (ff + fs),
            "pfs": sf / (sf + ss),
            "iid": abs(z_iid) < 1.96,
        })

    W, H = 760, 295
    font = "Libertinus Serif, Georgia, Times New Roman, serif"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
    ]

    # ---------- Panel (a): Mismatch Wicket-Rate Bar Chart ----------
    ax0, ay0, aw, ah = 55, 42, 305, 190
    ymax = 12.0
    def by_val(v): return ay0 + (1.0 - v / ymax) * ah

    parts += [
        f'<text x="{ax0 + aw/2}" y="22" text-anchor="middle" font-family="{font}" font-size="12.5" font-weight="bold" fill="#000">(a) Wicket Rate: Matched vs. Mismatched</text>',
        f'<line x1="{ax0}" y1="{ay0}" x2="{ax0}" y2="{ay0+ah}" stroke="#000" stroke-width="1"/>',
        f'<line x1="{ax0}" y1="{ay0+ah}" x2="{ax0+aw}" y2="{ay0+ah}" stroke="#000" stroke-width="1"/>',
    ]
    for tick in [0, 3, 6, 9, 12]:
        y = by_val(tick)
        parts.append(f'<line x1="{ax0-4}" y1="{y:.1f}" x2="{ax0}" y2="{y:.1f}" stroke="#000" stroke-width="0.9"/>')
        if tick > 0:
            parts.append(f'<line x1="{ax0}" y1="{y:.1f}" x2="{ax0+aw}" y2="{y:.1f}" stroke="#000" stroke-width="0.35" stroke-dasharray="2,3"/>')
        parts.append(f'<text x="{ax0-8}" y="{y+3.5:.1f}" text-anchor="end" font-family="{font}" font-size="10">{tick}%</text>')

    parts.append(f'<text x="16" y="{ay0+ah/2}" text-anchor="middle" font-family="{font}" font-size="11" transform="rotate(-90 16 {ay0+ah/2})">Dismissal Rate (%)</text>')

    bar_w = 46
    slot = aw / 4.0
    for idx, (lbl, val, n_obs, is_mis) in enumerate(bar_vals):
        cx = ax0 + (idx + 0.5) * slot
        x = cx - bar_w / 2
        y = by_val(val)
        bh = (ay0 + ah) - y
        fill = "#111111" if is_mis else "#ffffff"
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w}" height="{bh:.1f}" fill="{fill}" stroke="#000" stroke-width="1.1"/>')
        parts.append(f'<text x="{cx:.1f}" y="{y-5:.1f}" text-anchor="middle" font-family="{font}" font-size="10.5" font-weight="bold">{val:.2f}%</text>')
        l1, l2 = lbl.split("\n")
        parts.append(f'<text x="{cx:.1f}" y="{ay0+ah+14}" text-anchor="middle" font-family="{font}" font-size="9.5">{l1}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{ay0+ah+25}" text-anchor="middle" font-family="{font}" font-size="8.5" font-style="italic">{l2}</text>')

    # Clean legend box inside Panel (a) top-right
    lx, ly = ax0 + aw - 118, ay0 + 6
    parts += [
        f'<rect x="{lx}" y="{ly}" width="114" height="36" fill="#fff" stroke="#000" stroke-width="0.6"/>',
        f'<rect x="{lx+6}" y="{ly+6}" width="10" height="9" fill="#fff" stroke="#000" stroke-width="1"/>',
        f'<text x="{lx+21}" y="{ly+14}" font-family="{font}" font-size="9">Matched (1.56%)</text>',
        f'<rect x="{lx+6}" y="{ly+21}" width="10" height="9" fill="#111" stroke="#000" stroke-width="1"/>',
        f'<text x="{lx+21}" y="{ly+29}" font-family="{font}" font-size="9">Mismatched (8.60%)</text>',
    ]

    # ---------- Panel (b): Serial Independence Scatter (29 Pace Bowlers) ----------
    bx0, by0, bw, bh = 445, 42, 285, 190
    lo, hi = 0.15, 0.85
    def sx(v): return bx0 + (v - lo) / (hi - lo) * bw
    def sy(v): return by0 + (1.0 - (v - lo) / (hi - lo)) * bh

    parts += [
        f'<text x="{bx0 + bw/2}" y="22" text-anchor="middle" font-family="{font}" font-size="12.5" font-weight="bold" fill="#000">(b) Randomization Check (29 Pace Bowlers)</text>',
        f'<rect x="{bx0}" y="{by0}" width="{bw}" height="{bh}" fill="none" stroke="#000" stroke-width="1"/>',
        # 45-degree IID line
        f'<line x1="{sx(lo):.1f}" y1="{sy(lo):.1f}" x2="{sx(hi):.1f}" y2="{sy(hi):.1f}" stroke="#000" stroke-width="1.2" stroke-dasharray="5,4"/>',
        f'<text x="{sx(0.66):.1f}" y="{sy(0.79):.1f}" font-family="{font}" font-size="9" font-style="italic">IID diagonal</text>',
    ]

    for tick in [0.2, 0.4, 0.6, 0.8]:
        x, y = sx(tick), sy(tick)
        parts.append(f'<line x1="{x:.1f}" y1="{by0+bh}" x2="{x:.1f}" y2="{by0+bh+4}" stroke="#000" stroke-width="0.9"/>')
        parts.append(f'<line x1="{bx0-4}" y1="{y:.1f}" x2="{bx0}" y2="{y:.1f}" stroke="#000" stroke-width="0.9"/>')
        parts.append(f'<text x="{x:.1f}" y="{by0+bh+15}" text-anchor="middle" font-family="{font}" font-size="10">{tick:.1f}</text>')
        parts.append(f'<text x="{bx0-7}" y="{y+3.5:.1f}" text-anchor="end" font-family="{font}" font-size="10">{tick:.1f}</text>')

    parts += [
        f'<text x="{bx0 + bw/2}" y="{by0+bh+35}" text-anchor="middle" font-family="{font}" font-size="10.5">Pr(Full | Previous Short)</text>',
        f'<text x="{bx0-35}" y="{by0+bh/2}" text-anchor="middle" font-family="{font}" font-size="10.5" transform="rotate(-90 {bx0-35} {by0+bh/2})">Pr(Full | Previous Full)</text>',
    ]

    # Hand-picked clean callout labels for key recognizable bowlers (zero overlap)
    callout = {
        "Wood": (8, 5),
        "Starc": (7, 3),
        "Stokes": (7, 3),
        "Southee": (-42, -5),
    }

    for pt in pts:
        x, y = sx(pt["pfs"]), sy(pt["pff"])
        if pt["iid"]:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#ffffff" stroke="#000000" stroke-width="1.3"/>')
        else:
            # Filled black triangle for clustered bowlers (|z| >= 1.96)
            d = 4.3
            tri = f"{x:.1f},{y-d:.1f} {x-d:.1f},{y+d*0.75:.1f} {x+d:.1f},{y+d*0.75:.1f}"
            parts.append(f'<polygon points="{tri}" fill="#000000"/>')
        if pt["bowler"] in callout:
            dx, dy = callout[pt["bowler"]]
            parts.append(f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" font-family="{font}" font-size="8.8">{pt["bowler"]}</text>')

    # Clean B&W legend bottom-right of Panel (b)
    lx2, ly2 = bx0 + bw - 144, by0 + bh - 41
    parts += [
        f'<rect x="{lx2}" y="{ly2}" width="138" height="35" fill="#fff" stroke="#000" stroke-width="0.6"/>',
        f'<circle cx="{lx2+11}" cy="{ly2+11}" r="3.5" fill="#fff" stroke="#000" stroke-width="1.3"/>',
        f'<text x="{lx2+20}" y="{ly2+14}" font-family="{font}" font-size="8.8">Unpredictable (20/29)</text>',
        f'<polygon points="{lx2+11},{ly2+21} {lx2+7},{ly2+28} {lx2+15},{ly2+28}" fill="#000"/>',
        f'<text x="{lx2+20}" y="{ly2+28}" font-family="{font}" font-size="8.8">Spell clustering (9/29)</text>',
    ]

    parts.append('</svg>')
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts))


def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    paper_dir = os.path.join(base_dir, "paper")
    input_dir = os.path.join(base_dir, "cleaned_txt")

    write_theory_svg(os.path.join(paper_dir, "fig_theory.svg"))
    write_empirical_svg(os.path.join(paper_dir, "fig_empirical.svg"), input_dir)
    print("Generated paper/fig_theory.svg and paper/fig_empirical.svg!")


if __name__ == "__main__":
    main()
