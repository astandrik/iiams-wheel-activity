import Init

/-!
Selected algebraic implications for the interval-coupling study.
Days and scaled masses in this module are integral. Selection, membership of
NP, the graph argument and the source-data extraction are separate proofs.
-/
namespace Window

/-- Gain charged to one edge after the observation cut. -/
def g (x y c : Int) : Int := max (x - max y c) 0

/-- Starting the same window later caps the initial edge contribution. -/
theorem cap (x y c d : Int) (h : c ≤ d) :
    g x y d = min (g x y c) (max (x-d) 0) := by
  unfold g
  omega

/-- Rectangular exchange for two marked rows. Reverse the order for unmarked rows. -/
theorem rectangle (x z y v c : Int) (hx : z ≤ x) (hy : y ≤ v) :
    g x v c + g z y c ≤ g x y c + g z v c := by
  unfold g
  omega

/-- At one positive layer, equality at the upper Frechet edge. -/
theorem high (m l u : Int) :
    u = min m l ↔ (m ≤ l → m-u = 0) ∧ (l ≤ m → l-u = 0) := by omega

/-- At one negative layer, equality at the lower Frechet edge. -/
theorem low (n l v s : Int) :
    v = max (n+l-s) 0 ↔
    (n ≤ s-l → v = 0) ∧ (s-l ≤ n → (s-l)-(n-v) = 0) := by omega

/-- Choosing a smaller clock for a marked-only column can never reduce a gain. -/
theorem earlier (x y z c : Int) (h : y ≤ z) : g x z c ≤ g x y c := by
  unfold g
  omega

/-- Feasible soft returns in a coordinatewise radius e, after common scaling. -/
theorem soft (a b c d f e : Int) (he : 0 ≤ e) :
    (∃ u v w s t : Int, a-e ≤ u ∧ u ≤ a+e ∧ b-e ≤ v ∧ v ≤ b+e ∧
      c-e ≤ w ∧ w ≤ c+e ∧ d-e ≤ s ∧ s ≤ d+e ∧ f-e ≤ t ∧ t ≤ f+e ∧
      min v w < u ∧ u ≤ min s t) ↔
    a-e ≤ min (min a d) f + e ∧ min b c - e < min (min a d) f + e := by
  constructor
  · rintro ⟨u,v,w,s,t,h⟩
    omega
  · intro h
    refine ⟨min (min a d) f + e,b-e,c-e,d+e,f+e,?_⟩
    omega

/-- The two signed sums for the scaled selection construction. -/
theorem embedding (m S s k y : Int) :
    let B := 2*S+4
    let h := S+1
    let early := m*(5*y-S) - 5*m*y + 2*m*S - s +
      (m-k)*B + 2*s + k*(h+1) - (4*m-k)*h
    let late := m*(5*y-S) - 5*m*y + 2*m*S - s
    early = s-m*S-k ∧ late = m*S-s := by
  dsimp
  constructor <;> grind

/-- Simultaneous feasibility forces no dummies and the target sum. -/
theorem opposing (s r k : Int) (hk : 0 ≤ k) :
    (0 ≤ s-r-k ∧ 0 ≤ r-s) ↔ k=0 ∧ s=r := by omega

/-- Separating the strict and weak decisions using one extra day per marked row. -/
theorem strict (m z : Int) (hm : 0 < m) :
    0 < (m+1)*z+m ↔ 0 ≤ z := by
  constructor
  · intro h
    by_cases h' : 0 ≤ z
    · exact h'
    · have h1 : z ≤ -1 := by omega
      have h2 := Int.mul_le_mul_of_nonneg_left h1 (show 0 ≤ m+1 by omega)
      rw [Int.mul_neg_one] at h2
      omega
  · intro h
    have := Int.mul_nonneg (show 0 ≤ m+1 by omega) h
    omega

/-- Signed two-window objective for an individual edge at half. -/
def score (x y c sign0 sign1 : Int) : Int :=
  sign0 * g x y 0 + 2 * sign1 * g x y c

/-- Loss on each of the three row types, compared with its preferred clock. -/
theorem losses (c r x y : Int) (hc : 0 ≤ c) (hr : 0 ≤ r)
    (hx : c+r ≤ x) (hy : 0 ≤ y) (hz : y ≤ c+r) :
    score x 0 c 1 1 - score x y c 1 1 ≥ 0 ∧
    score x c c (-1) 1 - score x y c (-1) 1 = max (c-y) (y-c) ∧
    score x (c+r) c (-1) (-1) - score x y c (-1) (-1) ≥ 0 := by
  simp only [score,g,Int.one_mul,Int.neg_one_mul]
  omega

/-- Signed sums of the pure allocation for the equal-arm construction. -/
theorem witness (k r a : Int) :
    let c := 4*k*r
    let X := c+2*r
    let Z := c+(2*k+3)*r
    let d := c+r
    ((X+a)-k*(X-c)-(Z-d) = a) ∧
    ((X+a-c)+k*(X-c)-(Z-d) = a) := by
  dsimp
  constructor <;> grind

/-- At half, a shortage of one unit of interior capacity excludes both inequalities. -/
theorem shortage (f j z : Int) (h : f+2*j ≤ 3-4*z) (hz : 1 ≤ z) :
    f < 0 ∨ j < 0 := by omega

/-- Checks of the two exact tolerance breakpoints, scaled in nanounits. -/
theorem edgeValues :
    (-1076899596 : Int) - (-1118208922) = 2*20654663 ∧
    (-1097037984 : Int) - (-1122957188) = 2*12959602 := by decide



/-- The three classes in the equal-arm example. -/
inductive Class where
  | always | switch | never
deriving DecidableEq

/-- A row's type, its partner's duration and a scaled coupling mass. -/
structure Edge where
  side : Class
  y : Int
  w : Int

/-- Sums over an edge list including split partners. -/
def total (es : List Edge) (f : Edge → Int) : Int :=
  (es.map (fun e ↦ e.w * f e)).sum

/-- Age of each type for the whole family. -/
def age (k r a : Int) : Class → Int
  | .always => 4*k*r + 2*r + a
  | .switch => 4*k*r + 2*r
  | .never => 4*k*r + (2*k+3)*r

/-- Early window signed gains, before multiplication by edge mass. -/
def fstGain (k r a : Int) (e : Edge) : Int :=
  (if e.side = .always then 1 else -1) * g (age k r a e.side) e.y 0

/-- Late window signed gains, before multiplication by edge mass. -/
def sndGain (k r a : Int) (e : Edge) : Int :=
  (if e.side = .never then -1 else 1) * g (age k r a e.side) e.y (4*k*r)

/-- Indicator for switch-row mass using a control endpoint. -/
def atEnd (k r : Int) (e : Edge) : Int :=
  if e.side = .switch ∧ (e.y=0 ∨ e.y=4*k*r+r) then 1 else 0

/-- Routing coefficient of one class. -/
def ofClass (j : Class) (e : Edge) : Int := if e.side=j then 1 else 0

/-- Edgewise certificate. Multiplying and summing it uses only row totals. -/
theorem edgeBound (k r a : Int) (hk : 1 ≤ k) (hr : 0 < r) (ha : 0 ≤ a)
    (e : Edge) (hy : 0 ≤ e.y) (hz : e.y ≤ 4*k*r+r) :
    fstGain k r a e + 2*sndGain k r a e + r*atEnd k r e ≤
    (4*k*r+6*r+3*a)*ofClass .always e + 2*r*ofClass .switch e -
    (6*k*r+6*r)*ofClass .never e := by
  have t := Int.mul_le_mul_of_nonneg_right hk (show 0 ≤ r by omega)
  rw [Int.one_mul] at t
  have p : 4*k*r = 4*(k*r) := by grind
  have q : 6*k*r = 6*(k*r) := by grind
  have s : (2*k+3)*r = 2*(k*r)+3*r := by grind
  cases e with
  | mk tag y w =>
    cases tag <;> simp [fstGain,sndGain,ofClass,atEnd,age,g,p,q,s] at *
    · omega
    · split <;> simp only [Int.mul_one, Int.mul_zero] <;> omega
    · omega

/-- A certificate after aggregating over edges. -/
theorem sumBound (k r a : Int) (hk : 1 ≤ k) (hr : 0 < r) (ha : 0 ≤ a)
    (es : List Edge) (ok : ∀ e ∈ es, 0 ≤ e.w ∧ 0 ≤ e.y ∧ e.y ≤ 4*k*r+r) :
    total es (fstGain k r a) + 2*total es (sndGain k r a) + r*total es (atEnd k r) ≤
    (4*k*r+6*r+3*a)*total es (ofClass .always) + 2*r*total es (ofClass .switch) -
    (6*k*r+6*r)*total es (ofClass .never) := by
  induction es with
  | nil => simp [total]
  | cons e es ih =>
    have h := ok e (by simp)
    have u := edgeBound k r a hk hr ha e h.2.1 h.2.2
    have u' := Int.mul_le_mul_of_nonneg_left u h.1
    have i := ih (fun v hv ↦ ok v (by simp [hv]))
    have rew (f : Edge → Int) : total (e::es) f = e.w * f e + total es f := by
      simp [total]
    simp only [rew]
    grind

/-- Every feasible scaled coupling in the equal-arm family puts strictly
less than one row of switch mass on endpoints when r > 3a. -/
theorem interior (k r a M : Int) (hk : 1 ≤ k) (h : 3*a < r)
    (ha : 0 ≤ a) (pos : 0 < M)
    (es : List Edge) (ok : ∀ e ∈ es, 0 ≤ e.w ∧ 0 ≤ e.y ∧ e.y ≤ 4*k*r+r)
    (ma : total es (ofClass .always)=M)
    (mb : total es (ofClass .switch)=k*M)
    (mc : total es (ofClass .never)=M)
    (early : 0 ≤ total es (fstGain k r a)) (late : 0 ≤ total es (sndGain k r a)) :
    total es (atEnd k r) < M := by
  have hr : 0 < r := by omega
  have r1 := sumBound k r a hk hr ha es ok
  rw [ma,mb,mc] at r1
  have r2 : (4*k*r+6*r+3*a)*M + 2*r*(k*M) - (6*k*r+6*r)*M = 3*a*M := by grind
  rw [r2] at r1
  have r3 := Int.mul_lt_mul_of_pos_right h pos
  by_cases hm : total es (atEnd k r) < M
  · exact hm
  · have r4 := Int.mul_le_mul_of_nonneg_left (show M ≤ total es (atEnd k r) by omega)
        (show 0 ≤ r by omega)
    omega

end Window
