import Window

/-!
Additional integer lemmas. The lists represent edges after clearing
denominators. The cross-product form avoids dividing by a zero edge.
-/
namespace OrderWindow
open Window

/-- The retained fraction is ordered when both coordinates are ordered. -/
theorem retained (x y X Y c d : Int) (hx : x ≤ X) (hy : y ≤ Y) (hc : c ≤ d) :
    g x y d * g X Y c ≤ g x y c * g X Y d := by
  have h1 : 0 ≤ g x y d := by unfold g; omega
  have h2 : g x y d ≤ g x y c := by unfold g; omega
  have h3 : 0 ≤ g X Y c := by unfold g; omega
  have h4 : 0 ≤ g X Y d := by unfold g; omega
  by_cases h : 0 < g x y d
  · by_cases hY : d ≤ Y
    · have he : g X Y d = g X Y c := by unfold g; omega
      rw [he]
      exact Int.mul_le_mul_of_nonneg_right h2 h3
    · have hb : g x y d ≤ g X Y d := by unfold g at *; omega
      have hl : g X Y c - g X Y d ≤ g x y c - g x y d := by unfold g at *; omega
      have k := Int.mul_le_mul_of_nonneg_left hl h1
      have r := Int.mul_le_mul_of_nonneg_right hb (show 0 ≤ g x y c - g x y d by omega)
      grind
  · have e : g x y d = 0 := by omega
    rw [e,Int.zero_mul]
    exact Int.mul_nonneg (show 0 ≤ g x y c by omega) h4

/-- One positive-mass or zero-mass edge in a finite coupling. -/
structure Slot where
  x : Int
  y : Int
  mass : Int

/-- Weighted observed contribution at the indicated cut. -/
def gain (e : Slot) (c : Int) : Int := e.mass * g e.x e.y c

/-- Sum in the same units as the input masses. -/
def sumG (es : List Slot) (c : Int) : Int := (es.map (fun e ↦ gain e c)).sum

/-- Fixed marked edge times an entire unmarked block. -/
theorem against (e : Slot) (es : List Slot) (c d : Int)
    (h : c ≤ d) (hp : 0 ≤ e.mass)
    (ord : ∀ f ∈ es, 0 ≤ f.mass ∧ e.x ≤ f.x ∧ e.y ≤ f.y) :
    gain e d * sumG es c ≤ gain e c * sumG es d := by
  induction es with
  | nil => simp [sumG]
  | cons f fs ih =>
    have t := ord f (by simp)
    have h1 := ih (fun j hj ↦ ord j (by simp [hj]))
    have v := retained e.x e.y f.x f.y c d t.2.1 t.2.2 h
    have k := Int.mul_le_mul_of_nonneg_left v (Int.mul_nonneg hp t.1)
    have eq1 : gain e d * gain f c ≤ gain e c * gain f d := by
      unfold gain
      grind
    have repl (z : Int) : sumG (f::fs) z = gain f z + sumG fs z := by simp [sumG]
    rw [repl, repl,Int.mul_add,Int.mul_add]
    exact Int.add_le_add eq1 h1

/-- For a common ordered pairing with the marked dates weakly earlier,
the share cannot increase as the start moves right. -/
theorem aggregate (ms ns : List Slot) (c d : Int) (h : c ≤ d)
    (hp : ∀ e ∈ ms, 0 ≤ e.mass)
    (ord : ∀ e ∈ ms, ∀ f ∈ ns, 0 ≤ f.mass ∧ e.x ≤ f.x ∧ e.y ≤ f.y) :
    sumG ms d * sumG ns c ≤ sumG ms c * sumG ns d := by
  induction ms with
  | nil => simp [sumG]
  | cons e es ih =>
    have r := against e ns c d h (hp e (by simp)) (ord e (by simp))
    have s := ih (fun j hj ↦ hp j (by simp [hj])) (fun j hj ↦ ord j (by simp [hj]))
    have repl (z : Int) : sumG (e::es) z = gain e z + sumG es z := by simp [sumG]
    rw [repl,repl,Int.add_mul,Int.add_mul]
    exact Int.add_le_add r s

/-- In the unequal-target example, characterize the two half-space tests
after scaling a rational z by a positive denominator t. -/
theorem interiorOnly (z t : Int) (_ht : 0 < t) :
    (25*(15*t-z) ≥ 13*(29*t-2*z) ∧ 23*(13*t-z) ≥ 11*(27*t-2*z)) ↔ z=2*t := by
  omega

/-- The algebra in the general rational-threshold reduction. The inputs are
scaled by the common denominator of p and q. -/
theorem reduction (p q g l S h k s y : Int) :
    let late := l*q*((1+g)*y-S) - q*((g+1)*l*y-(2*l*S-s))
    let early := late + (l-k)*q*(g*h-2*S) + 2*q*s + p*k*(h+1) - q*(g*l-k)*h
    let penalty := (q*g-(p+q))*h-2*q*S-p
    late=q*(l*S-s) ∧ early=q*(s-l*S)-penalty*k := by
  dsimp
  constructor <;> grind

/-- The dummy penalty is positive uniformly over the stated threshold range. -/
theorem penaltyPos (p q g S : Int) (hp : 0 < p) (hq : 0 < q)
    (hs : 0 < S) (hg : 2*(p+q) ≤ q*g) :
    0 < (q*g-(p+q))*(2*S+2)-2*q*S-p := by
  have a := Int.mul_le_mul_of_nonneg_right hg (show 0 ≤ 2*S+2 by omega)
  have b := Int.mul_nonneg (show 0 ≤ p by omega) (show 0 ≤ S by omega)
  grind



/-- In the underfilled-column branch the exchange can source and vacate
all the necessary mass. q is a numerator, D a denominator, H the column
mass, R one row's mass, K the quota q H / D. -/
theorem exchangeRoom (q D H R K L N : Int)
    (hq : 0 < q) (hd : q < D) (he : q*H=D*K)
    (hr : K ≤ R) (hl : L < K) (hn : 0 ≤ N)
    (h : q*N < (D-q)*L) :
    0 < L ∧ 0 < K-L ∧ K-L ≤ R-L ∧ K-L < H-L-N := by
  have hp : 0 < D-q := by omega
  have u := Int.mul_lt_mul_of_pos_left hl hp
  have qn := Int.mul_nonneg (show 0 ≤ q by omega) hn
  have hlp : 0 < L := by
    by_cases g' : L ≤ 0
    · have r := Int.mul_le_mul_of_nonneg_left g' (show 0 ≤ D-q by omega)
      rw [Int.mul_zero] at r
      omega
    · omega
  have hz : N < H-K := by
    by_cases t : H-K ≤ N
    · have v := Int.mul_le_mul_of_nonneg_left t (show 0 ≤ q by omega)
      grind
    · omega
  omega

/-- Moving a column with at least K active marked mass down an amount d
has nonnegative net gain even if all other entries lose d per unit. -/
theorem quotaMove (q D H K L d : Int) (hd : 0 < D) (he : q*H=D*K)
    (h : K ≤ L) (hu : 0 ≤ d) :
    0 ≤ (D-q)*L*d-q*(H-L)*d := by
  have v := Int.mul_le_mul_of_nonneg_left h (show 0 ≤ D by omega)
  have w : 0 ≤ D*L-q*H := by omega
  have p := Int.mul_nonneg w hu
  grind

/-- Specialized integer version of the all-interior lower construction.
m = n*(e+1)+r, with e chosen from the whole column capacity. -/
theorem sizeChoice (m n e r q D : Int) (hn : 2 ≤ n) (he : 1 ≤ e)
    (hr : 0 ≤ r) (ht : r < n) (hm : m=n*(e+1)+r)
    (hq : 0 < q) (hd : 2*q ≤ D) (big : D*n < q*m) :
    D*n < (D-q)*m ∧ n ≤ m-n*e ∧ q*(m-n*e) < D*n ∧ 0 < m-e-2 := by
  have a := Int.mul_le_mul_of_nonneg_right hn (show 0 ≤ e+1 by omega)
  have hpos : 0 ≤ m := by grind
  have b := Int.mul_le_mul_of_nonneg_right hd hpos
  have c := Int.mul_lt_mul_of_pos_left ht hq
  have d := Int.mul_le_mul_of_nonneg_right hd (show 0 ≤ n by omega)
  have t : m-n*e = n+r := by grind
  rw [t]
  grind

end OrderWindow
