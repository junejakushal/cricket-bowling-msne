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


def write_game_tree_svg(out_path: str):
    """Purely symbolic B&W extensive-form game tree with simultaneous-move information set."""
    W, H = 370, 184
    font = "Libertinus Serif, Georgia, Times New Roman, serif"

    # Node coordinates
    rx, ry = 185, 26
    l1x, l1y = 98, 82
    r1x, r1y = 272, 82
    leaves = [
        (42, 146, "Front", "q", "(-a, a)"),
        (150, 146, "Back", "1−q", "(-b, b)"),
        (220, 146, "Front", "q", "(-c, c)"),
        (328, 146, "Back", "1−q", "(-d, d)"),
    ]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        # Level 1 branches (Bowler -> Batter)
        f'<line x1="{rx}" y1="{ry}" x2="{l1x}" y2="{l1y}" stroke="#000" stroke-width="1.3"/>',
        f'<line x1="{rx}" y1="{ry}" x2="{r1x}" y2="{r1y}" stroke="#000" stroke-width="1.3"/>',
        # Level 2 branches (Batter -> Terminal payoffs)
        f'<line x1="{l1x}" y1="{l1y}" x2="{leaves[0][0]}" y2="{leaves[0][1]}" stroke="#000" stroke-width="1.2"/>',
        f'<line x1="{l1x}" y1="{l1y}" x2="{leaves[1][0]}" y2="{leaves[1][1]}" stroke="#000" stroke-width="1.2"/>',
        f'<line x1="{r1x}" y1="{r1y}" x2="{leaves[2][0]}" y2="{leaves[2][1]}" stroke="#000" stroke-width="1.2"/>',
        f'<line x1="{r1x}" y1="{r1y}" x2="{leaves[3][0]}" y2="{leaves[3][1]}" stroke="#000" stroke-width="1.2"/>',
        # Information set dashed oval enclosing both Batter decision nodes
        f'<ellipse cx="185" cy="{l1y}" rx="108" ry="15" fill="none" stroke="#000" stroke-width="1.1" stroke-dasharray="4,3"/>',
        # Decision nodes
        f'<circle cx="{rx}" cy="{ry}" r="4.0" fill="#000"/>',
        f'<circle cx="{l1x}" cy="{l1y}" r="3.8" fill="#fff" stroke="#000" stroke-width="1.5"/>',
        f'<circle cx="{r1x}" cy="{r1y}" r="3.8" fill="#fff" stroke="#000" stroke-width="1.5"/>',
        # Player labels
        f'<text x="{rx}" y="15" text-anchor="middle" font-family="{font}" font-size="12" font-weight="bold">Bowler</text>',
        f'<text x="185" y="{l1y + 4}" text-anchor="middle" font-family="{font}" font-size="11.5" font-weight="bold">Batter</text>',
        # Level 1 action labels
        f'<text x="128" y="49" text-anchor="end" font-family="{font}" font-size="10.8">Full (<tspan font-style="italic">p</tspan>)</text>',
        f'<text x="242" y="49" text-anchor="start" font-family="{font}" font-size="10.8">Short (1−<tspan font-style="italic">p</tspan>)</text>',
        # Level 2 action labels (cleanly clear of slanted edges)
        f'<text x="58" y="116" text-anchor="end" font-family="{font}" font-size="9.8">Front</text>',
        f'<text x="54" y="127" text-anchor="end" font-family="{font}" font-size="9.3" font-style="italic">(q)</text>',
        f'<text x="135" y="116" text-anchor="start" font-family="{font}" font-size="9.8">Back</text>',
        f'<text x="140" y="127" text-anchor="start" font-family="{font}" font-size="9.3" font-style="italic">(1−q)</text>',
        f'<text x="235" y="116" text-anchor="end" font-family="{font}" font-size="9.8">Front</text>',
        f'<text x="230" y="127" text-anchor="end" font-family="{font}" font-size="9.3" font-style="italic">(q)</text>',
        f'<text x="313" y="116" text-anchor="start" font-family="{font}" font-size="9.8">Back</text>',
        f'<text x="317" y="127" text-anchor="start" font-family="{font}" font-size="9.3" font-style="italic">(1−q)</text>',
    ]

    for lx, ly, _, _, pay in leaves:
        parts.append(f'<circle cx="{lx}" cy="{ly}" r="2.5" fill="#000"/>')
        p_inner = pay.replace("-", "−")
        parts.append(f'<text x="{lx}" y="{ly + 16}" text-anchor="middle" font-family="{font}" font-size="10.8" font-style="italic">{p_inner}</text>')

    parts.append(f'<text x="185" y="{H - 3}" text-anchor="middle" font-family="{font}" font-size="8.8" font-style="italic">Payoffs: (Bowler, Batter); dashed oval = simultaneous information set</text>')
    parts.append('</svg>')
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts))


def write_theory_svg(out_path: str):
    """Purely symbolic single-panel B&W Best-Response & MSNE figure."""
    W, H = 390, 285
    font = "Libertinus Serif, Georgia, Times New Roman, serif"

    ax0, ay0, aw, ah = 65, 38, 290, 195
    def px(p): return ax0 + p * aw
    def py(q): return ay0 + (1.0 - q) * ah

    p_star, q_star = 0.36, 0.58

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{ax0 + aw/2}" y="20" text-anchor="middle" font-family="{font}" font-size="13" font-weight="bold" fill="#000">Best Responses &amp; Unique MSNE</text>',
        f'<rect x="{ax0}" y="{ay0}" width="{aw}" height="{ah}" fill="none" stroke="#000" stroke-width="1"/>',
        f'<text x="{ax0}" y="{ay0+ah+16}" text-anchor="middle" font-family="{font}" font-size="11">0</text>',
        f'<text x="{ax0+aw}" y="{ay0+ah+16}" text-anchor="middle" font-family="{font}" font-size="11">1</text>',
        f'<text x="{ax0-10}" y="{ay0+ah+4}" text-anchor="end" font-family="{font}" font-size="11">0</text>',
        f'<text x="{ax0-10}" y="{ay0+5}" text-anchor="end" font-family="{font}" font-size="11">1</text>',
        f'<text x="{px(p_star):.1f}" y="{ay0+ah+16}" text-anchor="middle" font-family="{font}" font-size="12" font-style="italic">p*</text>',
        f'<text x="{ax0-10}" y="{py(q_star)+4:.1f}" text-anchor="end" font-family="{font}" font-size="12" font-style="italic">q*</text>',
        f'<text x="{ax0 + aw/2}" y="{ay0+ah+36}" text-anchor="middle" font-family="{font}" font-size="11.5">Bowler: Pr(Full) = <tspan font-style="italic">p</tspan></text>',
        f'<text x="20" y="{ay0 + ah/2}" text-anchor="middle" font-family="{font}" font-size="11.5" transform="rotate(-90 20 {ay0 + ah/2})">Batter: Pr(Front) = <tspan font-style="italic">q</tspan></text>',
        # Batter BR(p): solid thick black step function
        f'<polyline fill="none" stroke="#000" stroke-width="2.4" points="{px(0):.1f},{py(0):.1f} {px(p_star):.1f},{py(0):.1f} {px(p_star):.1f},{py(1):.1f} {px(1):.1f},{py(1):.1f}"/>',
        # Bowler BR(q): dashed black step function
        f'<polyline fill="none" stroke="#000" stroke-width="2.0" stroke-dasharray="6,4" points="{px(1):.1f},{py(0):.1f} {px(1):.1f},{py(q_star):.1f} {px(0):.1f},{py(q_star):.1f} {px(0):.1f},{py(1):.1f}"/>',
        # Equilibrium point
        f'<circle cx="{px(p_star):.1f}" cy="{py(q_star):.1f}" r="4.8" fill="#000"/>',
        f'<text x="{px(p_star)+9:.1f}" y="{py(q_star)-8:.1f}" font-family="{font}" font-size="11.5" font-weight="bold">MSNE (<tspan font-style="italic">p*</tspan>, <tspan font-style="italic">q*</tspan>)</text>',
        f'<text x="{px(0.67):.1f}" y="{py(0.90):.1f}" font-family="{font}" font-size="10.2">Batter BR (solid)</text>',
        f'<text x="{px(0.55):.1f}" y="{py(q_star)+15:.1f}" font-family="{font}" font-size="10.2">Bowler BR (dashed)</text>',
        '</svg>',
    ]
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

    write_game_tree_svg(os.path.join(paper_dir, "fig_game_tree.svg"))
    write_theory_svg(os.path.join(paper_dir, "fig_theory.svg"))
    write_empirical_svg(os.path.join(paper_dir, "fig_empirical.svg"), input_dir)
    print("Generated paper/fig_game_tree.svg, paper/fig_theory.svg, and paper/fig_empirical.svg!")


if __name__ == "__main__":
    main()
