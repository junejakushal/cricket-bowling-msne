#set page(
  paper: "a4",
  margin: (x: 0.85in, y: 0.82in),
  numbering: "1",
  number-align: center,
  header: context {
    if counter(page).get().first() > 1 {
      set text(size: 8.5pt, fill: luma(110))
      [Mixed-Strategy Nash Equilibrium in Fast Bowling #h(1fr) Game Theory Term Paper]
    }
  },
)

#set text(
  font: "Libertinus Serif",
  size: 10.5pt,
  fill: luma(25),
)

#set par(
  justify: true,
  leading: 0.62em,
  spacing: 0.85em,
)

#set heading(numbering: "1.")
#show heading.where(level: 1): it => {
  v(0.7em, weak: true)
  set text(size: 12.5pt, weight: "bold", fill: rgb("#1b365d"))
  block(below: 0.45em)[
    #it
    #v(-0.35em)
    #line(length: 100%, stroke: 0.5pt + rgb("#cbd5e1"))
  ]
}
#show heading.where(level: 2): it => {
  v(0.45em, weak: true)
  set text(size: 10.8pt, weight: "bold", fill: luma(35))
  block(below: 0.35em, it)
}

#let result-box(title, body) = {
  block(
    width: 100%,
    fill: rgb("#f8fafc"),
    stroke: (left: 2.5pt + rgb("#1b365d"), rest: 0.4pt + rgb("#e2e8f0")),
    inset: (x: 10pt, y: 8pt),
    radius: (right: 3pt),
    breakable: true,
  )[
    #text(weight: "bold", fill: rgb("#1b365d"))[#title.] #body
  ]
}

// Title block
#align(center)[
  #text(size: 16pt, weight: "bold", fill: rgb("#1b365d"))[
    Mixed-Strategy Nash Equilibrium in Fast Bowling:\ Full vs. Short Deliveries
  ]
  #v(0.35em)
  #text(size: 10pt, fill: luma(80))[
    Game Theory Term Paper #h(0.6em) | #h(0.6em) Group Members: _[Add Names Here]_
  ]
]
#v(0.4em)

= Introduction

Fast bowlers in cricket face a recurring strategic dilemma against batters: pitch the ball full to attack the stumps and induce front-foot strokes, or bowl short to hurry the batter on the back foot. At high bowling speeds, reaction time is too brief to play purely reactively, forcing batters to partially commit their weight forward or backward before release. Any predictable bowling length is immediately exploited through pre-meditated footwork. We model a single delivery as a simultaneous two-player zero-sum game with symbolic run-equivalent payoffs capturing both scoring and dismissal risk. Solving algebraically for the unique mixed-strategy Nash equilibrium (MSNE), we prove the exact condition under which a deadlier full delivery paradoxically reduces its equilibrium frequency.

= Model Setup

== Players, Timing, and Strategies

Consider a single delivery between two rational players: a *Bowler* and a *Batter*. Because high-pace deliveries leave minimal reaction time, the batter commits to an initial weight transfer before observing where the ball pitches. We therefore model the delivery as a *simultaneous-move, zero-sum game* of complete information:

- *Bowler's strategies:* *Full* (e.g., yorker or pitched-up ball), played with probability $p in [0, 1]$, and *Short* (e.g., bouncer or back-of-a-length ball), played with probability $1 - p$.
- *Batter's strategies:* *Front foot*, played with probability $q in [0, 1]$, and *Back foot*, played with probability $1 - q$.

== Payoffs (Symbolic Expected Run-Equivalents)

Each outcome combines expected runs scored ($r >= 0$) and dismissal probability ($w in (0, 1)$) into a single net run-equivalent payoff for the Batter:
$ "Batter's Payoff" = r - V w $
where $V > 0$ is the match-context run-equivalent value of a wicket (larger early in an innings or in Test matches; smaller when wickets are less scarce). Because cricket is strictly competitive on each delivery, the game is *zero-sum*: the Bowler's payoff is the negative of the Batter's payoff (the Batter maximizes expected net runs; the Bowler minimizes them).

Let the four symbolic net payoffs to the Batter be $a, b, c, d$, where $a = r_a - V w_a$ and $d = r_d - V w_d$ denote *matched* outcomes (batter anticipates the length correctly), while $b = r_b - V w_b$ and $c = r_c - V w_c$ denote *mismatched* outcomes (batter is caught on the wrong foot):

#align(center)[
  #table(
    columns: (auto, 115pt, 115pt),
    align: center + horizon,
    inset: 7pt,
    stroke: 0.6pt + rgb("#94a3b8"),
    fill: (x, y) => if y == 0 or x == 0 { rgb("#f1f5f9") } else { white },
    [*Bowler #sym.backslash Batter*], [*Front foot* (prob $q$)], [*Back foot* (prob $1 - q$)],
    [*Full* (prob $p$)], [$(-a, space a)$], [$(-b, space b)$],
    [*Short* (prob $1 - p$)], [$(-c, space c)$], [$(-d, space d)$],
  )
]

== Expected Payoffs, Equilibrium Concept, and Core Assumptions

For any mixed-strategy profile $(p, q) in [0, 1]^2$, the Batter's expected payoff is
$ U_"Batter" (p, q) = p q a + p(1 - q) b + (1 - p) q c + (1 - p)(1 - q) d $
and the Bowler's expected payoff is $U_"Bowler" (p, q) = -U_"Batter" (p, q)$. A profile $(p^*, q^*)$ is a *Nash Equilibrium* if neither player can improve their expected payoff by unilaterally deviating:
$ U_"Bowler" (p^*, q^*) >= U_"Bowler" (p', q^*) quad forall p' in [0, 1], #h(1.5em) U_"Batter" (p^*, q^*) >= U_"Batter" (p^*, q') quad forall q' in [0, 1]. $

Anticipating the length correctly yields higher net runs than being caught on the wrong foot, and the bowler always prefers to outguess the batter:
$ ("A1") space a > b, #h(1.4em) ("A2") space d > c, #h(1.4em) ("A3") space a > c, #h(1.4em) ("A4") space d > b. $

= Solving the Game

Let $D equiv (a - b) + (d - c)$. By (A1) and (A2), both $(a - b) > 0$ and $(d - c) > 0$, so $D > 0$.

#result-box("Result 1 (No Pure-Strategy Nash Equilibrium)")[
  Under (A1)–(A4), no pure-strategy Nash equilibrium exists.
]

*Proof.* Every pure strategy pair admits a strictly profitable unilateral deviation:
- At *(Full, Front):* since $a > c$ (so $-c > -a$), the Bowler strictly gains by switching to Short.
- At *(Short, Front):* since $d > c$, the Batter strictly gains by switching to Back foot.
- At *(Short, Back):* since $d > b$ (so $-b > -d$), the Bowler strictly gains by switching to Full.
- At *(Full, Back):* since $a > b$, the Batter strictly gains by switching to Front foot. #h(1fr) $qed$

#result-box("Result 2 (Unique Mixed-Strategy Nash Equilibrium)")[
  Under (A1)–(A4), the unique Nash equilibrium $(p^*, q^*) in (0, 1)^2$ and Batter's equilibrium payoff $v^*$ are:
  $ p^* = (d - c) / D, #h(2em) q^* = (d - b) / D, #h(2em) v^* = (a d - b c) / D. $
]

*Proof.*
_Step 1 (Indifference Conditions)._ For the Batter to mix strictly between Front and Back foot, both stances must yield the same expected payoff:
$ p a + (1 - p) c = p b + (1 - p) d ==> p[(a - b) + (d - c)] = d - c ==> p^* = (d - c) / D. $
For the Bowler to mix strictly between Full and Short, both lengths must concede the same expected payoff:
$ q a + (1 - q) b = q c + (1 - q) d ==> q[(a - b) + (d - c)] = d - b ==> q^* = (d - b) / D. $
Since $a - b > 0$ and $d - c > 0$, we have $0 < p^* < 1$. Since $d - b > 0$ by (A4) and $D - (d - b) = a - c > 0$ by (A3), we also have $0 < q^* < 1$.

_Step 2 (Best Responses & Uniqueness)._ Grouping $U_"Batter" (p, q)$ by $q$ and factoring out $D$ yields:
$ U_"Batter" (p, q) = D(p - p^*) q + (p b + (1 - p) d). $
Thus the Batter's best response is $q = 1$ if $p > p^*$, $q = 0$ if $p < p^*$, and any $q in [0, 1]$ if $p = p^*$. Similarly, grouping $U_"Bowler" (p, q) = -U_"Batter" (p, q)$ by $p$ yields:
$ U_"Bowler" (p, q) = -D(q - q^*) p - (q c + (1 - q) d). $
Thus the Bowler's best response is $p = 0$ if $q > q^*$, $p = 1$ if $q < q^*$, and any $p in [0, 1]$ if $q = q^*$.
- _Existence:_ At $(p^*, q^*)$, both slope terms vanish, so neither player can gain by deviating.
- _Uniqueness:_ If any equilibrium had $p > p^*$, the Batter's best response forces $q = 1 > q^*$, which forces the Bowler's best response to $p = 0 < p^*$—a contradiction. Symmetrically, $p < p^*$ forces $q = 0 < q^*$ and $p = 1 > p^*$, also impossible. Hence $p = p^*$, and the same check on $U_"Bowler"$ forces $q = q^*$.

_Step 3 (Game Value)._ Substituting $p = p^*$ into $U_"Batter"$ gives $v^* = p^* b + (1 - p^*) d = (a d - b c) / D$ (and Bowler payoff $-v^*$). #h(1fr) $qed$

#result-box("Result 3 (Counterintuitive Effectiveness Effect — Pure Algebra)")[
  Suppose the Bowler improves their *Full* delivery so that the Batter's payoff drops by $alpha >= 0$ when prepared ($a' = a - alpha$) and by $beta >= 0$ when caught back ($b' = b - beta$), while $c$ and $d$ remain unchanged (preserving A1–A4, so $D' = D + (beta - alpha) > 0$). Then:
  1. $p'^* < p^* <==> beta > alpha$.
  2. If $alpha = 0$ and $beta > 0$ (pure surprise improvement), then $q'^* > q^*$.
  3. Whenever $alpha, beta >= 0$ with $alpha + beta > 0$, we have $v'^* < v^*$ (the Bowler strictly gains overall).
]

*Proof.* Subtracting equilibrium expressions directly (without calculus):
1. Since $d - c > 0$ and $D D' > 0$:
   $ p'^* - p^* = (d - c) / D' - (d - c) / D = ((d - c)(D - D')) / (D D') = -((d - c)(beta - alpha)) / (D D'). $
   Hence $p'^* - p^* < 0 <==> beta - alpha > 0 <==> beta > alpha$.
2. Setting $alpha = 0$ and $beta > 0$ (so $D' = D + beta$):
   $ q'^* - q^* = ((d - b) + beta) / (D + beta) - (d - b) / D = (beta (D - (d - b))) / (D(D + beta)) = (beta (a - c)) / (D(D + beta)) > 0 $
   because $beta > 0$ and $a - c > 0$ by (A3).
3. Using $v^* = c + p^*(a - c)$ and $D = (a - c) + (d - b)$:
   $ v'^* - v^* = (p'^* - p^*)(a - c) - p'^* alpha = -((d - c)[beta(a - c) + alpha(d - b)]) / (D D') < 0 $
   since $d - c > 0$, $a - c > 0$, $d - b > 0$, and $alpha, beta >= 0$ with $alpha + beta > 0$. Thus $-v'^* > -v^*$. #h(1fr) $qed$

#result-box("Result 4 (Effect of Match Context / Wicket Value V)")[
  Writing $a - b = R_F + V W_F$ and $d - c = R_S + V W_S$ (where $R_F = r_a - r_b, R_S = r_d - r_c$ are run gains of guessing right and $W_F = w_b - w_a, W_S = w_c - w_d$ are extra wicket risks of guessing wrong), raising the wicket value from $V$ to $V' > V$ raises $p^*$ if and only if $W_S R_F > W_F R_S$:
  $ p^*(V') - p^*(V) = ((V' - V)(W_S R_F - W_F R_S)) / (D(V') D(V)). $
]

#text(size: 9pt, style: "italic", fill: luma(85))[
  Note: Results 1–4 have been formally machine-verified with zero gaps in Lean 4 (`lean/BowlingMSNE.lean`).
]

= Interpretation of the Results

In equilibrium, a fast bowler's mixing probability $p^*$ is determined not by maximizing their own immediate advantage on one ball, but by keeping the batter indifferent between front-foot and back-foot preparation. This yields the central counterintuitive insight: making a surprise full delivery deadlier (raising $beta$ relative to $alpha$) strictly _reduces_ how often the bowler should bowl it in equilibrium. Because being caught on the back foot becomes much costlier, batters shift forward ($q^*$ rises); to stop them from camping on the front foot, the bowler must use the short ball more frequently. Crucially, Result 3 proves the bowler still gains strictly higher equilibrium payoffs ($v'^* < v^*$)—reaping the reward of a better full ball through more effective short balls. Conversely, improving a delivery against prepared batters ($alpha > beta$) raises its equilibrium share.

#pagebreak()

#heading(numbering: none)[Appendix A: Simple Empirical Check & Replication Package]

#text(size: 9pt, style: "italic", fill: luma(80))[
  Optional empirical supplement (kept separate from the core 3-page algebraic paper). All checks use only sample averages, percentages, and the standard two-sample $z$-test ($|z| >= 1.96$ for 5% significance) via `analysis/simple_msne_analysis.py`.
]

*Dataset.* We parsed 18 international Test matches from ESPNcricinfo ball-by-ball commentary (`cleaned_txt/`, 34,464 deliveries). Filtering out spinners yields 22,207 pace-bowler deliveries across 32 fast bowlers, of which *9,968* are clearly described by length: *4,774 Full (47.9%)* and *5,194 Short (52.1%)*.

*Check 1 — Matching-Pennies Payoff Ordering ($V = 25$ runs/wicket).* Restricting to deliveries where commentary explicitly notes both length and batter footwork ($n = 1,892$):

#align(center)[
  #table(
    columns: (auto, auto, auto, auto, auto, auto),
    align: (left, center, right, right, right, right),
    inset: 5.5pt,
    stroke: 0.5pt + rgb("#cbd5e1"),
    fill: (x, y) => if y == 0 { rgb("#f1f5f9") } else { white },
    [*Cell (Bowler, Batter)*], [*Symbol*], [*Balls ($n$)*], [*Runs/Ball ($r$)*], [*Wicket % ($w$)*], [*Net $r - 25 w$*],
    [(Full, Front)], [$a$], [850], [0.875], [1.53%], [$+0.493$],
    [(Full, Back)], [$b$], [60], [0.850], [10.00%], [$-1.650$],
    [(Short, Front)], [$c$], [33], [0.758], [6.06%], [$-0.758$],
    [(Short, Back)], [$d$], [949], [0.575], [1.58%], [$+0.180$],
  )
]

- *Significant mismatch penalty:* Mismatched deliveries have an *8.60%* wicket rate versus *1.56%* on matched deliveries—over 5× higher (two-proportion $z = +4.85$, $p < 0.001$).
- *All four model assumptions hold empirically:* $a = +0.493 > b = -1.650$, $d = +0.180 > c = -0.758$, $a > c$, and $d > b$. Plugging $(a, b, c, d)$ into Result 2 predicts $p^* = 0.304$ and $q^* = 0.594$: bowlers should bowl Full less than half the time precisely because a surprise Full ball is deadlier than a surprise Short ball.

*Check 2 — Payoff Equalization (Full vs. Short).*
- Across all 9,968 pace deliveries, pooled wicket rates are virtually identical: *1.57%* on Full balls vs. *1.62%* on Short balls ($z = -0.18$, $p = 0.854$, no significant difference).
- Across the 29 individual pace bowlers with at least 20 deliveries of each type, *27 of 29 bowlers (93.1%)* show no statistically significant difference ($|z| < 1.96$) in net payoff $r - 25 w$ between Full and Short balls.

*Check 3 — Ball-to-Ball Unpredictability.*
- Testing whether the probability of bowling Full changes after a previous Full ball vs. a previous Short ball within the same spell, *20 of 29 pace bowlers (69.0%)* satisfy $|z| < 1.96$ (consistent with independent mixing)—including Anderson ($z = +1.07$), Cummins ($z = +0.37$), Wood ($z = +0.17$), Broad ($z = +1.14$), and Hazlewood ($z = -0.87$).
- The remaining 9 bowlers (e.g., Starc $z = +6.74$, Stokes $z = +3.93$) show positive clustering ($z > +1.96$), reflecting multi-ball tactical plans (short-ball barrages or new-ball swing spells) rather than predictable alternation.

#align(center)[
  #table(
    columns: (auto, auto, auto, auto, auto, auto, auto),
    align: (left, right, right, right, right, right, center),
    inset: 4.5pt,
    stroke: 0.5pt + rgb("#cbd5e1"),
    fill: (x, y) => if y == 0 { rgb("#f1f5f9") } else { white },
    [*Selected Bowler*], [*$N$*], [*Full %*], [*$z$(Payoff Eq.)*], [*$Pr("Full"|"Full")$*], [*$Pr("Full"|"Short")$*], [*Unpredictable?*],
    [Anderson], [833], [52.0%], [$+0.26$], [0.549], [0.510], [Yes ($z=+1.07$)],
    [Cummins], [517], [39.3%], [$+1.79$], [0.405], [0.388], [Yes ($z=+0.37$)],
    [Wood], [497], [27.8%], [$+0.98$], [0.280], [0.272], [Yes ($z=+0.17$)],
    [Broad], [392], [53.1%], [$-0.32$], [0.546], [0.485], [Yes ($z=+1.14$)],
    [Hazlewood], [381], [47.0%], [$+0.70$], [0.437], [0.484], [Yes ($z=-0.87$)],
    [Starc], [597], [40.7%], [$+0.88$], [0.575], [0.286], [No ($z=+6.74$)],
    [Stokes], [353], [30.0%], [$-1.10$], [0.447], [0.228], [No ($z=+3.93$)],
  )
]

#v(0.25em)
#block(
  width: 100%,
  fill: rgb("#f8fafc"),
  stroke: 0.8pt + rgb("#cbd5e1"),
  radius: 4pt,
  inset: 8pt,
)[
  #grid(
    columns: (1fr, auto),
    gutter: 12pt,
    align: (left + horizon, center + horizon),
    [
      #text(weight: "bold", size: 10pt, fill: rgb("#1b365d"))[Public GitHub Repository & Replication Files]
      #v(0.2em)
      #set text(size: 9pt)
      All cleaned ball-by-ball `.txt` commentary datasets (`cleaned_txt/`), the Python empirical analysis script (`analysis/simple_msne_analysis.py`), the Lean 4 formal proofs (`lean/BowlingMSNE.lean`), and the Typst source (`paper/term_paper.typ`) can be accessed directly either by clicking the link below or by scanning the QR code:
      #v(0.25em)
      #text(fill: rgb("#1d4ed8"), weight: "semibold")[
        #link("https://github.com/junejakushal/cricket-bowling-msne")[https://github.com/junejakushal/cricket-bowling-msne]
      ]
    ],
    [
      #box(stroke: 0.5pt + rgb("#cbd5e1"), inset: 2pt, fill: white)[
        #image("repo_qr.svg", width: 2.1cm)
      ]
      #v(-0.15em)
      #text(size: 7.5pt, fill: luma(90))[Scan for GitHub Repo]
    ],
  )
]

#pagebreak()

#heading(numbering: none)[Appendix B: Python Empirical Analysis Code]
#text(size: 8.5pt, style: "italic", fill: luma(85))[
  Source file: `analysis/simple_msne_analysis.py` — also available at #link("https://github.com/junejakushal/cricket-bowling-msne/blob/main/analysis/simple_msne_analysis.py")[github.com/junejakushal/cricket-bowling-msne].
]
#v(0.2em)
#block(
  width: 100%,
  fill: rgb("#f8fafc"),
  stroke: 0.5pt + rgb("#cbd5e1"),
  radius: 3pt,
  inset: 7pt,
  breakable: true,
)[
  #set text(size: 7pt)
  #set par(leading: 0.45em)
  #raw(read("../analysis/simple_msne_analysis.py"), lang: "python", block: true)
]

#pagebreak()

#heading(numbering: none)[Appendix C: Lean 4 Machine-Verified Proofs]
#text(size: 8.5pt, style: "italic", fill: luma(85))[
  Source file: `lean/BowlingMSNE.lean` (verified with Lean 4.36.0, zero warnings, zero `sorry`) — also available at #link("https://github.com/junejakushal/cricket-bowling-msne/blob/main/lean/BowlingMSNE.lean")[github.com/junejakushal/cricket-bowling-msne].
]
#v(0.2em)
#block(
  width: 100%,
  fill: rgb("#f8fafc"),
  stroke: 0.5pt + rgb("#cbd5e1"),
  radius: 3pt,
  inset: 7pt,
  breakable: true,
)[
  #set text(size: 6.8pt)
  #set par(leading: 0.43em)
  #raw(read("../lean/BowlingMSNE.lean"), block: true)
]
