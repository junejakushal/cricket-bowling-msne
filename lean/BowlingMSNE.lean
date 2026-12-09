/-!
# Formal Verification of Mixed-Strategy Nash Equilibrium in Fast Bowling

Standalone Lean 4 (zero external dependencies; compiles directly with `lean BowlingMSNE.lean`).
Matches the exact MBA-friendly (a, b, c, d) notation in `paper/Gr06-GTMBJ25-TermPaper.typ`,
using pure algebra (zero calculus):
  - a: Batter payoff at (Full, Front)
  - b: Batter payoff at (Full, Back)
  - c: Batter payoff at (Short, Front)
  - d: Batter payoff at (Short, Back)

Theorems machine-verified by the Lean 4 kernel:
  1. `no_pure_nash_equilibrium`               — Result 1: No pure-strategy NE.
  2. `msne_exists`                            — Result 2: (p*, q*) is a Nash equilibrium.
  3. `msne_unique`                            — Result 2: (p*, q*) is the UNIQUE Nash equilibrium.
  4. `msne_value`                             — Result 2: Equilibrium Batter payoff equals v*.
  5. `counterintuitive_effectiveness_iff`     — Result 3.1: p*' < p* ↔ β > α.
  6. `surprise_improvement_batter_shifts_fwd` — Result 3.2: α = 0, β > 0 → q*' > q*.
  7. `improvement_strictly_helps_bowler`      — Result 3.3: α, β ≥ 0, α + β > 0 → v*' < v*.
  8. `wicket_value_comparative_static`        — Result 4: V' > V → (p*(V') > p*(V) ↔ WS*RF > WF*RS).
-/

namespace BowlingMSNE

/-! ### Elementary Order Helpers on `Rat` (Pure Algebra) -/

private theorem div_pos_of_pos {x y : Rat} (hx : 0 < x) (hy : 0 < y) : 0 < x / y := by
  have hyinv : 0 < y⁻¹ := Rat.inv_pos.mpr hy
  have hm : 0 < x * y⁻¹ := Rat.mul_pos hx hyinv
  grind

private theorem div_neg_of_neg_pos {x y : Rat} (hx : x < 0) (hy : 0 < y) : x / y < 0 := by
  have h1 : 0 < (-x) / y := div_pos_of_pos (by grind) hy
  grind

private theorem div_lt_one_of_lt {x y : Rat} (hxy : x < y) (hy : 0 < y) : x / y < 1 := by
  have h : 0 < (y - x) / y := div_pos_of_pos (by grind) hy
  grind

private theorem pos_of_div_pos {x y : Rat} (h : 0 < x / y) (hy : 0 < y) : 0 < x := by
  have hm : 0 < (x / y) * y := Rat.mul_pos h hy
  grind

private theorem neg_of_div_neg {x y : Rat} (h : x / y < 0) (hy : 0 < y) : x < 0 := by
  have h1 : 0 < (-x) / y := by grind
  have h2 : 0 < -x := pos_of_div_pos h1 hy
  grind

private theorem mul_nonneg_of_nonneg {x y : Rat} (hx : 0 ≤ x) (hy : 0 ≤ y) : 0 ≤ x * y := by
  by_cases h1 : x = 0
  · subst h1; grind
  · by_cases h2 : y = 0
    · subst h2; grind
    · have hp : 0 < x * y := Rat.mul_pos (by grind) (by grind)
      grind

private theorem pos_of_mul_pos_left {x y : Rat} (hxy : 0 < x * y) (hx : 0 < x) : 0 < y := by
  have h1 : 0 < (x * y) / x := div_pos_of_pos hxy hx
  grind

private theorem nonpos_of_mul_nonpos {x y : Rat} (hxy : x * y ≤ 0) (hx : 0 < x) : y ≤ 0 := by
  by_cases hy : y ≤ 0
  · exact hy
  · have hy' : 0 < y := by grind
    have hp : 0 < x * y := Rat.mul_pos hx hy'
    grind

private theorem nonneg_of_mul_nonneg {x y : Rat} (hxy : 0 ≤ x * y) (hx : 0 < x) : 0 ≤ y := by
  by_cases hy : 0 ≤ y
  · exact hy
  · have hy' : 0 < -y := by grind
    have hp : 0 < x * (-y) := Rat.mul_pos hx hy'
    grind

/-! ### Game Definition (MBA-Friendly `(a, b, c, d)` Notation) -/

/-- 2x2 zero-sum fast-bowling game with Batter payoffs `(a, b, c, d)`
    and Bowler payoffs `(-a, -b, -c, -d)`. -/
structure BowlingGame where
  a : Rat        -- (Full, Front)
  b : Rat        -- (Full, Back)
  c : Rat        -- (Short, Front)
  d : Rat        -- (Short, Back)
  h1 : a > b     -- (A1) Against Full, Front beats Back
  h2 : d > c     -- (A2) Against Short, Back beats Front
  h3 : a > c     -- (A3) Against Front, Bowler prefers Short
  h4 : d > b     -- (A4) Against Back, Bowler prefers Full

namespace BowlingGame

/-- Common denominator `D = (a - b) + (d - c)`. -/
def D (G : BowlingGame) : Rat := (G.a - G.b) + (G.d - G.c)

/-- Bowler's equilibrium Full-ball probability: `p* = (d - c) / D`. -/
def pStar (G : BowlingGame) : Rat := (G.d - G.c) / G.D

/-- Batter's equilibrium Front-foot probability: `q* = (d - b) / D`. -/
def qStar (G : BowlingGame) : Rat := (G.d - G.b) / G.D

/-- Equilibrium game value `v* = (a*d - b*c) / D` (Batter's expected payoff). -/
def vStar (G : BowlingGame) : Rat := (G.a * G.d - G.b * G.c) / G.D

/-- Batter's expected payoff `U_Batter(p, q)`. -/
def U_Batter (G : BowlingGame) (p q : Rat) : Rat :=
  p * q * G.a + p * (1 - q) * G.b + (1 - p) * q * G.c + (1 - p) * (1 - q) * G.d

/-- Bowler's expected payoff `U_Bowler(p, q) = -U_Batter(p, q)`. -/
def U_Bowler (G : BowlingGame) (p q : Rat) : Rat := -G.U_Batter p q

/-- Definition of a Nash equilibrium `(p, q) ∈ [0, 1]²`. -/
def IsNashEquilibrium (G : BowlingGame) (p q : Rat) : Prop :=
  0 ≤ p ∧ p ≤ 1 ∧ 0 ≤ q ∧ q ≤ 1 ∧
  (∀ p' : Rat, 0 ≤ p' → p' ≤ 1 → G.U_Bowler p q ≥ G.U_Bowler p' q) ∧
  (∀ q' : Rat, 0 ≤ q' → q' ≤ 1 → G.U_Batter p q ≥ G.U_Batter p q')

/-! ### Basic Bounds -/

theorem D_pos (G : BowlingGame) : 0 < G.D := by
  unfold D; have := G.h1; have := G.h2; grind

theorem pStar_bounds (G : BowlingGame) : 0 < G.pStar ∧ G.pStar < 1 := by
  unfold pStar
  have hD := G.D_pos
  have h1 := G.h1
  have h2 := G.h2
  constructor
  · exact div_pos_of_pos (by grind) hD
  · exact div_lt_one_of_lt (by unfold D; grind) hD

theorem qStar_bounds (G : BowlingGame) : 0 < G.qStar ∧ G.qStar < 1 := by
  unfold qStar
  have hD := G.D_pos
  have h3 := G.h3
  have h4 := G.h4
  constructor
  · exact div_pos_of_pos (by grind) hD
  · exact div_lt_one_of_lt (by unfold D; grind) hD

/-! ### Algebraic Factorizations (Equations 1 and 2 in the paper) -/

theorem U_Batter_factor (G : BowlingGame) (p q : Rat) :
    G.U_Batter p q = G.D * (p - G.pStar) * q + (p * G.b + (1 - p) * G.d) := by
  have hD := G.D_pos
  unfold U_Batter pStar D at *
  grind

theorem U_Bowler_factor (G : BowlingGame) (p q : Rat) :
    G.U_Bowler p q = -G.D * (q - G.qStar) * p - (q * G.c + (1 - q) * G.d) := by
  have hD := G.D_pos
  unfold U_Bowler U_Batter qStar D at *
  grind

/-! ### Result 1: No Pure-Strategy Nash Equilibrium -/

theorem no_pure_nash_equilibrium (G : BowlingGame) (p q : Rat)
    (hp : p = 0 ∨ p = 1) (hq : q = 0 ∨ q = 1) :
    ¬ G.IsNashEquilibrium p q := by
  intro ⟨_, _, _, _, hBowler, hBatter⟩
  have h1 := G.h1; have h2 := G.h2; have h3 := G.h3; have h4 := G.h4
  rcases hp with rfl | rfl <;> rcases hq with rfl | rfl
  · -- (Short, Back): Bowler deviates to Full (p' = 1)
    have h := hBowler 1 (by decide) (by decide)
    unfold U_Bowler U_Batter at h; grind
  · -- (Short, Front): Batter deviates to Back (q' = 0)
    have h := hBatter 0 (by decide) (by decide)
    unfold U_Batter at h; grind
  · -- (Full, Back): Batter deviates to Front (q' = 1)
    have h := hBatter 1 (by decide) (by decide)
    unfold U_Batter at h; grind
  · -- (Full, Front): Bowler deviates to Short (p' = 0)
    have h := hBowler 0 (by decide) (by decide)
    unfold U_Bowler U_Batter at h; grind

/-! ### Result 2: Existence, Uniqueness, and Equilibrium Value -/

theorem msne_exists (G : BowlingGame) : G.IsNashEquilibrium G.pStar G.qStar := by
  rcases G.pStar_bounds with ⟨hp0, hp1⟩
  rcases G.qStar_bounds with ⟨hq0, hq1⟩
  refine ⟨by grind, by grind, by grind, by grind, ?_, ?_⟩
  · intro p' _ _
    rw [G.U_Bowler_factor G.pStar G.qStar, G.U_Bowler_factor p' G.qStar]
    grind
  · intro q' _ _
    rw [G.U_Batter_factor G.pStar G.qStar, G.U_Batter_factor G.pStar q']
    grind

theorem msne_unique (G : BowlingGame) (p q : Rat) (hNE : G.IsNashEquilibrium p q) :
    p = G.pStar ∧ q = G.qStar := by
  rcases hNE with ⟨hp0, hp1, hq0, hq1, hBowler, hBatter⟩
  rcases G.pStar_bounds with ⟨hpS0, hpS1⟩
  rcases G.qStar_bounds with ⟨hqS0, hqS1⟩
  have hD := G.D_pos
  have hp_eq : p = G.pStar := by
    by_cases hlt : p < G.pStar
    · -- p < p* forces q = 0, which forces p = 1, contradicting p < p* < 1
      have hq_zero : q = 0 := by
        have h := hBatter 0 (by decide) (by decide)
        rw [G.U_Batter_factor p q, G.U_Batter_factor p 0] at h
        have hpos : 0 < G.D * (G.pStar - p) := Rat.mul_pos hD (by grind)
        have hle : (G.D * (G.pStar - p)) * q ≤ 0 := by grind
        have hqle : q ≤ 0 := nonpos_of_mul_nonpos hle hpos
        grind
      have hp_one : p = 1 := by
        have h := hBowler 1 (by decide) (by decide)
        rw [hq_zero, G.U_Bowler_factor p 0, G.U_Bowler_factor 1 0] at h
        have hpos : 0 < G.D * G.qStar := Rat.mul_pos hD hqS0
        have hge : 0 ≤ (G.D * G.qStar) * (p - 1) := by grind
        have hpge : 0 ≤ p - 1 := nonneg_of_mul_nonneg hge hpos
        grind
      grind
    · by_cases hgt : G.pStar < p
      · -- p > p* forces q = 1, which forces p = 0, contradicting 0 < p* < p
        have hq_one : q = 1 := by
          have h := hBatter 1 (by decide) (by decide)
          rw [G.U_Batter_factor p q, G.U_Batter_factor p 1] at h
          have hpos : 0 < G.D * (p - G.pStar) := Rat.mul_pos hD (by grind)
          have hge : 0 ≤ (G.D * (p - G.pStar)) * (q - 1) := by grind
          have hqge : 0 ≤ q - 1 := nonneg_of_mul_nonneg hge hpos
          grind
        have hp_zero : p = 0 := by
          have h := hBowler 0 (by decide) (by decide)
          rw [hq_one, G.U_Bowler_factor p 1, G.U_Bowler_factor 0 1] at h
          have hpos : 0 < G.D * (1 - G.qStar) := Rat.mul_pos hD (by grind)
          have hle : (G.D * (1 - G.qStar)) * p ≤ 0 := by grind
          have hple : p ≤ 0 := nonpos_of_mul_nonpos hle hpos
          grind
        grind
      · grind
  have hq_eq : q = G.qStar := by
    by_cases hlt : q < G.qStar
    · have h := hBowler 1 (by decide) (by decide)
      rw [G.U_Bowler_factor p q, G.U_Bowler_factor 1 q] at h
      have hpos : 0 < G.D * (G.qStar - q) := Rat.mul_pos hD (by grind)
      have hge : 0 ≤ (G.D * (G.qStar - q)) * (p - 1) := by grind
      have hpge : 0 ≤ p - 1 := nonneg_of_mul_nonneg hge hpos
      grind
    · by_cases hgt : G.qStar < q
      · have h := hBowler 0 (by decide) (by decide)
        rw [G.U_Bowler_factor p q, G.U_Bowler_factor 0 q] at h
        have hpos : 0 < G.D * (q - G.qStar) := Rat.mul_pos hD (by grind)
        have hle : (G.D * (q - G.qStar)) * p ≤ 0 := by grind
        have hple : p ≤ 0 := nonpos_of_mul_nonpos hle hpos
        grind
      · grind
  exact ⟨hp_eq, hq_eq⟩

theorem msne_value (G : BowlingGame) : G.U_Batter G.pStar G.qStar = G.vStar := by
  have hD := G.D_pos
  rw [G.U_Batter_factor G.pStar G.qStar]
  unfold vStar pStar D at *
  grind

/-! ### Result 3: The Counterintuitive Effectiveness Effect (Pure Algebra) -/

theorem pStar_diff_formula (G G' : BowlingGame) (α β : Rat)
    (ha : G'.a = G.a - α) (hb : G'.b = G.b - β)
    (hc : G'.c = G.c) (hd : G'.d = G.d) :
    G'.pStar - G.pStar = -((G.d - G.c) * (β - α)) / (G.D * G'.D) := by
  have hD := G.D_pos
  have hD' := G'.D_pos
  unfold pStar D at *
  grind

/-- Result 3.1: Improving the Full ball lowers `p*` if and only if `β > α`. -/
theorem counterintuitive_effectiveness_iff (G G' : BowlingGame) (α β : Rat)
    (ha : G'.a = G.a - α) (hb : G'.b = G.b - β)
    (hc : G'.c = G.c) (hd : G'.d = G.d) :
    G'.pStar < G.pStar ↔ β > α := by
  have hdiff := pStar_diff_formula G G' α β ha hb hc hd
  have hdc : 0 < G.d - G.c := by have := G.h2; grind
  have hDD' : 0 < G.D * G'.D := Rat.mul_pos G.D_pos G'.D_pos
  constructor
  · intro hlt
    have hdiv : -((G.d - G.c) * (β - α)) / (G.D * G'.D) < 0 := by grind
    have hnum : -((G.d - G.c) * (β - α)) < 0 := neg_of_div_neg hdiv hDD'
    have hmul : 0 < (G.d - G.c) * (β - α) := by grind
    have hba : 0 < β - α := pos_of_mul_pos_left hmul hdc
    grind
  · intro hba
    have hmul : 0 < (G.d - G.c) * (β - α) := Rat.mul_pos hdc (by grind)
    have hdiv : -((G.d - G.c) * (β - α)) / (G.D * G'.D) < 0 :=
      div_neg_of_neg_pos (by grind) hDD'
    grind

/-- Result 3.2: Under a pure surprise improvement (`α = 0, β > 0`), `q*' > q*`. -/
theorem surprise_improvement_batter_shifts_fwd (G G' : BowlingGame) (β : Rat)
    (hβ : β > 0)
    (ha : G'.a = G.a) (hb : G'.b = G.b - β)
    (hc : G'.c = G.c) (hd : G'.d = G.d) :
    G'.qStar > G.qStar := by
  have hD := G.D_pos
  have hD' := G'.D_pos
  have hDD' : 0 < G.D * G'.D := Rat.mul_pos hD hD'
  have hq_diff : G'.qStar - G.qStar = (β * (G.a - G.c)) / (G.D * G'.D) := by
    unfold qStar D at *; grind
  have hac : 0 < G.a - G.c := by have := G.h3; grind
  have hpos : 0 < (β * (G.a - G.c)) / (G.D * G'.D) :=
    div_pos_of_pos (Rat.mul_pos hβ hac) hDD'
  grind

/-- Result 3.3: Any improvement (`α, β ≥ 0`, `α + β > 0`) lowers `v*` (helps Bowler). -/
theorem improvement_strictly_helps_bowler (G G' : BowlingGame) (α β : Rat)
    (hα : α ≥ 0) (hβ : β ≥ 0) (hpos : α + β > 0)
    (ha : G'.a = G.a - α) (hb : G'.b = G.b - β)
    (hc : G'.c = G.c) (hd : G'.d = G.d) :
    G'.vStar < G.vStar := by
  have hD := G.D_pos
  have hD' := G'.D_pos
  have hDD' : 0 < G.D * G'.D := Rat.mul_pos hD hD'
  have hv_diff :
      G'.vStar - G.vStar =
        -((G.d - G.c) * (β * (G.a - G.c) + α * (G.d - G.b))) / (G.D * G'.D) := by
    unfold vStar D at *; grind
  have hac : 0 < G.a - G.c := by have := G.h3; grind
  have hdb : 0 < G.d - G.b := by have := G.h4; grind
  have hterm : 0 < β * (G.a - G.c) + α * (G.d - G.b) := by
    by_cases hα0 : α = 0
    · have hβp : 0 < β := by grind
      have h1 : 0 < β * (G.a - G.c) := Rat.mul_pos hβp hac
      grind
    · have hαp : 0 < α := by grind
      have h1 : 0 < α * (G.d - G.b) := Rat.mul_pos hαp hdb
      have h2 : 0 ≤ β * (G.a - G.c) := mul_nonneg_of_nonneg hβ (by grind)
      grind
  have hdc : 0 < G.d - G.c := by have := G.h2; grind
  have hnum : 0 < (G.d - G.c) * (β * (G.a - G.c) + α * (G.d - G.b)) := Rat.mul_pos hdc hterm
  have hneg : G'.vStar - G.vStar < 0 := by
    rw [hv_diff]
    exact div_neg_of_neg_pos (by grind) hDD'
  grind

end BowlingGame

/-! ### Result 4: Effect of Match Context (Wicket Value `V`) -/

theorem wicket_value_comparative_static
    (RF WF RS WS V V' : Rat) (hVV' : V' > V)
    (hF : RF + V * WF > 0) (hS : RS + V * WS > 0)
    (hF' : RF + V' * WF > 0) (hS' : RS + V' * WS > 0) :
    (RS + V' * WS) / ((RF + V' * WF) + (RS + V' * WS)) >
    (RS + V * WS) / ((RF + V * WF) + (RS + V * WS)) ↔
    WS * RF > WF * RS := by
  have hD : 0 < (RF + V * WF) + (RS + V * WS) := by grind
  have hD' : 0 < (RF + V' * WF) + (RS + V' * WS) := by grind
  have hDD' : 0 < ((RF + V' * WF) + (RS + V' * WS)) *
                  ((RF + V * WF) + (RS + V * WS)) := Rat.mul_pos hD' hD
  have hdiff :
      (RS + V' * WS) / ((RF + V' * WF) + (RS + V' * WS)) -
      (RS + V * WS) / ((RF + V * WF) + (RS + V * WS)) =
      ((V' - V) * (WS * RF - WF * RS)) /
      (((RF + V' * WF) + (RS + V' * WS)) * ((RF + V * WF) + (RS + V * WS))) := by
    grind
  constructor
  · intro hgt
    have hdiv : 0 < ((V' - V) * (WS * RF - WF * RS)) /
        (((RF + V' * WF) + (RS + V' * WS)) * ((RF + V * WF) + (RS + V * WS))) := by grind
    have hnum : 0 < (V' - V) * (WS * RF - WF * RS) := pos_of_div_pos hdiv hDD'
    have hcross : 0 < WS * RF - WF * RS := pos_of_mul_pos_left hnum (by grind)
    grind
  · intro hcross
    have hnum : 0 < (V' - V) * (WS * RF - WF * RS) :=
      Rat.mul_pos (by grind) (by grind)
    have hdiv : 0 < ((V' - V) * (WS * RF - WF * RS)) /
        (((RF + V' * WF) + (RS + V' * WS)) * ((RF + V * WF) + (RS + V * WS))) :=
      div_pos_of_pos hnum hDD'
    grind

end BowlingMSNE
