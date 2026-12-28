import Init
/-! Arithmetic lemmas for the last endpoint obstruction, with signed
integer budgets after clearing denominators. Coefficients p and q are
the unnormalized positive and negative prices. -/
namespace Band

/-- If the late value has not increased, preserving the weighted sum
implies preservation of the early value. -/
theorem restore (p q a b x y : Int) (hp : 0 < p) (hq : 0 < q)
    (h : p*a + q*b ≤ p*x + q*y) (hy : y ≤ b) : a ≤ x := by
  have t := Int.mul_le_mul_of_nonneg_left hy (show 0 ≤ q by omega)
  by_cases lt : x < a
  · have k := Int.mul_lt_mul_of_pos_left lt hp
    omega
  · omega

/-- Exchanging late-unmarked for newly marked mass raises the combined score. -/
theorem swap (p q d s : Int) :
    p*(q*(d-s)) + q*(q*d+p*s) = q*(p+q)*d := by grind

/-- Raising a high column that has one full long negative row. P and Q are
unnormalized prices; h,r and unit are masses at a common integer scale. -/
theorem upperMove (p q h r unit : Int)
    (_hp : 0 < p) (hq : 0 < q) (hu : 0 < unit)
    (hlim : p*(h-r) ≤ (p+q)*unit) :
    p*max 0 (h-unit-r) ≤ q*unit := by
  by_cases v : 0 ≤ h-unit-r
  · rw [Int.max_eq_right v]
    grind
  · rw [Int.max_eq_left (show h-unit-r ≤ 0 by omega)]
    rw [Int.mul_zero]
    exact Int.mul_nonneg (by omega) (by omega)

/-- High-column rebate. A common mass rho can be charged at each column,
the remaining total excess is paid at price w. -/
theorem rebate (e u rho w : Int) (hu : 0 ≤ u) (hw : u ≤ w) :
    e*u ≤ rho*u + w*max 0 (e-rho) := by
  by_cases hb : rho ≤ e
  · rw [Int.max_eq_right (show 0 ≤ e-rho by omega)]
    have t := Int.mul_le_mul_of_nonneg_left hw (show 0 ≤ e-rho by omega)
    grind
  · rw [Int.max_eq_left (show e-rho ≤ 0 by omega)]
    have t := Int.mul_le_mul_of_nonneg_right (show e ≤ rho by omega) hu
    omega

/-- The scalar support certificate in compressed units.
A is C beta, B is C q and L is lambda p w. -/
theorem absorb (A B L R S : Int) (hr : 0 ≤ R) (hs : R ≤ S)
    (hl : 0 ≤ L) (hab : L*S ≤ A) (hbc : A < B*S) :
    max (A-B*R) 0 + L*R ≤ A := by
  by_cases h : 0 ≤ A-B*R
  · rw [Int.max_eq_left h]
    have bl : L ≤ B := by
      by_cases b : B ≤ L
      · have e := Int.mul_le_mul_of_nonneg_right b (show 0 ≤ S by omega)
        omega
      · omega
    have z := Int.mul_le_mul_of_nonneg_right bl hr
    omega
  · rw [Int.max_eq_right (show A-B*R ≤ 0 by omega)]
    have z := Int.mul_le_mul_of_nonneg_left hs hl
    omega

/-- The two edges of the closed forbidden interval imply failure of
the necessary capacity inequality. M is treated size, n is control size.
s is the integer part of (p+q)/p. The count bound follows from h<s+1. -/
theorem bandExclusion (M n p q k e s : Int)
    (hn : 0 < n) (hp : 0 < p) (hq : 0 < q)
    (hk : k ≤ s-1)
    (he : q*(M-n*e) < (p+q)*n*k)
    (left : (p+q)*n*(s-1) ≤ q*(M-n))
    (right : 2*p*M ≤ p*n*(s+1)+(p+q)*n) :
    p*(M-max 0 (n*(k+e)-M)) ≤ (p+q)*n := by
  have ge : s+1 ≤ k+e := by
    by_cases h : k+e ≤ s
    · have v := Int.mul_le_mul_of_nonneg_left hk (Int.mul_nonneg (by omega : 0 ≤ p) (by omega : 0 ≤ n))
      have w := Int.mul_le_mul_of_nonneg_left h (Int.mul_nonneg (by omega : 0 ≤ q) (by omega : 0 ≤ n))
      grind
    · omega
  have v := Int.mul_le_mul_of_nonneg_left ge (Int.mul_nonneg (by omega : 0 ≤ p) (by omega : 0 ≤ n))
  have w := Int.mul_le_mul_of_nonneg_left (Int.le_max_right (0:Int) (n*(k+e)-M)) (show 0 ≤ p by omega)
  grind

/-- At the excluded size m=27,n=10,q=3/5 the count conditions cannot
be satisfied, for any integer k,e with the displayed inequalities. -/
theorem gap27 (k e : Int) (hk : 50*k < 81) (he : 3*(27-10*e)<50*k) :
    2*(27-max 0 (10*(k+e)-27)) ≤ 50 :=
  bandExclusion 27 10 2 3 k e 2 (by decide) (by decide) (by decide)
    (by omega) he (by decide) (by decide)



/-- With both crude size bounds met, the endpoint equalities are excluded too.
The condition on k in bandExclusion follows from these inequalities. -/
theorem closedBand (M n p q k e s : Int) (hn : 0 < n) (hp : 0 < p) (hq : 0 < q)
    (size : (p+q)*n < p*M) (hk : (p+q)*n*k < q*M)
    (he : q*(M-n*e) < (p+q)*n*k)
    (left : (p+q)*n*(s-1) ≤ q*(M-n))
    (right : 2*p*M ≤ p*n*(s+1)+(p+q)*n) :
    p*(M-max 0 (n*(k+e)-M)) ≤ (p+q)*n := by
  have bound : M < n*(s+1) := by
    by_cases g : n*(s+1) ≤ M
    · have z := Int.mul_le_mul_of_nonneg_left g (show 0 ≤ p by omega)
      grind
    · omega
  have a := Int.mul_lt_mul_of_pos_left bound hq
  have b := Int.mul_lt_mul_of_pos_left bound hp
  have le : k ≤ s-1 := by
    by_cases g : s ≤ k
    · have z := Int.mul_le_mul_of_nonneg_left g
          (Int.mul_nonneg (by omega : 0 ≤ p+q) (by omega : 0 ≤ n))
      grind
    · omega
  exact bandExclusion M n p q k e s hn hp hq le he left right

/-- Outside the excluded band, the canonical integer k,e leave enough capacity.
Two inequalities per floor specify the ceiling/floor convention without division. -/
theorem outsideBand (M n p q k e s : Int)
    (hn : 0 < n) (hp : 0 < p) (hq : p < q)
    (slo : s*p ≤ p+q) (shi : p+q < (s+1)*p)
    (size : (p+q)*n < p*M)
    (ka : (p+q)*n*k < q*M) (kb : q*M ≤ (p+q)*n*(k+1))
    (ea : q*(M-n*e) < (p+q)*n*k) (eb : (p+q)*n*k ≤ q*(M-n*(e-1)))
    (out : q*(M-n) < (p+q)*n*(s-1) ∨ p*n*(s+1)+(p+q)*n < 2*p*M) :
    s-1 ≤ k ∧ 1 ≤ e ∧ e ≤ 2 ∧
    (p+q)*n < p*(M-max 0 (n*(k+e)-M)) := by
  have h1 := Int.mul_le_mul_of_nonneg_right slo (show 0 ≤ n by omega)
  have h2 := Int.mul_lt_mul_of_pos_right shi hn
  have h3 : s*n < M := by
    by_cases g : M ≤ s*n
    · have z := Int.mul_le_mul_of_nonneg_left g (show 0 ≤ p by omega)
      grind
    · omega
  have h4 := Int.mul_lt_mul_of_pos_left h3 (show 0 < q by omega)
  have pn : 0 < p*n := Int.mul_pos hp hn
  have qn : 0 < q*n := Int.mul_pos (by omega) hn
  have kmin : s-1 ≤ k := by
    by_cases g : k+1 ≤ s-1
    · have z := Int.mul_le_mul_of_nonneg_left g (show 0 ≤ (p+q)*n by grind)
      grind
    · omega
  have emin : 1 ≤ e := by
    by_cases g : e ≤ 0
    · have z := Int.mul_le_mul_of_nonneg_left g (show 0 ≤ q*n by omega)
      grind
    · omega
  have emax : e ≤ 2 := by
    by_cases g : 3 ≤ e
    · have z := Int.mul_le_mul_of_nonneg_left g (show 0 ≤ q*n by omega)
      have u := Int.mul_lt_mul_of_pos_right hq hn
      grind
    · omega
  refine ⟨kmin,emin,emax,?_⟩
  by_cases ok : n*(k+e) ≤ M
  · rw [Int.max_eq_left (show n*(k+e)-M ≤ 0 by omega),Int.sub_zero]
    exact size
  have kt : k = s-1 := by
    by_cases g : s ≤ k
    · have z := Int.mul_le_mul_of_nonneg_left g (show 0 ≤ p*n by omega)
      have u := Int.mul_lt_mul_of_pos_left (show M < n*(k+e) by omega) (show 0 < q by omega)
      grind
    · omega
  have et : e = 2 := by
    by_cases g : e = 1
    · have t : k+e=s := by omega
      rw [t,Int.mul_comm] at ok
      omega
    · omega
  rw [kt,et] at eb
  rw [Int.max_eq_right (show 0 ≤ n*(k+e)-M by omega)]
  have t : k+e=s+1 := by omega
  rw [t]
  grind

end Band
