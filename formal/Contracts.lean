import OrderWindow
import Band

/-!
Uses after import. These signatures specify what is checked independently
of the elaboration of the proofs. No claims about the empirical input parser.
-/
open Window

example (x y c d : Int) (h : c ≤ d) : g x y d = min (g x y c) (max (x-d) 0) :=
  cap x y c d h

example (x z y v c : Int) (hx : z ≤ x) (hy : y ≤ v) :
    g x v c + g z y c ≤ g x y c + g z v c :=
  rectangle x z y v c hx hy

example (m l u : Int) : u = min m l ↔ (m ≤ l → m-u = 0) ∧ (l ≤ m → l-u = 0) :=
  high m l u

example (n l v s : Int) : v = max (n+l-s) 0 ↔
    (n ≤ s-l → v = 0) ∧ (s-l ≤ n → (s-l)-(n-v) = 0) :=
  low n l v s

example (a b c d f e : Int) (he : 0 ≤ e) :
    (∃ u v w s t : Int, a-e ≤ u ∧ u ≤ a+e ∧ b-e ≤ v ∧ v ≤ b+e ∧
        c-e ≤ w ∧ w ≤ c+e ∧ d-e ≤ s ∧ s ≤ d+e ∧ f-e ≤ t ∧ t ≤ f+e ∧
        min v w < u ∧ u ≤ min s t) ↔
    a-e ≤ min (min a d) f + e ∧ min b c - e < min (min a d) f + e :=
  soft a b c d f e he

example (m S s k y : Int) :
    let B := 2*S+4
    let h := S+1
    let early := m*(5*y-S) - 5*m*y + 2*m*S - s +
      (m-k)*B + 2*s + k*(h+1) - (4*m-k)*h
    let late := m*(5*y-S) - 5*m*y + 2*m*S - s
    early = s-m*S-k ∧ late = m*S-s :=
  embedding m S s k y

example (s r k : Int) (hk : 0 ≤ k) :
    (0 ≤ s-r-k ∧ 0 ≤ r-s) ↔ k=0 ∧ s=r :=
  opposing s r k hk

example (m z : Int) (hm : 0 < m) :
    0 < (m+1)*z+m ↔ 0 ≤ z :=
  Window.strict m z hm

example (k r a M : Int) (hk : 1 ≤ k) (h : 3*a < r)
    (ha : 0 ≤ a) (pos : 0 < M)
    (es : List Edge) (ok : ∀ e ∈ es, 0 ≤ e.w ∧ 0 ≤ e.y ∧ e.y ≤ 4*k*r+r)
    (ma : total es (ofClass .always)=M)
    (mb : total es (ofClass .switch)=k*M)
    (mc : total es (ofClass .never)=M)
    (early : 0 ≤ total es (fstGain k r a)) (late : 0 ≤ total es (sndGain k r a)) :
    total es (atEnd k r) < M :=
  interior k r a M hk h ha pos es ok ma mb mc early late

open OrderWindow

example (ms ns : List Slot) (c d : Int) (h : c ≤ d)
    (hp : ∀ e ∈ ms, 0 ≤ e.mass)
    (ord : ∀ e ∈ ms, ∀ f ∈ ns, 0 ≤ f.mass ∧ e.x ≤ f.x ∧ e.y ≤ f.y) :
    sumG ms d * sumG ns c ≤ sumG ms c * sumG ns d :=
  aggregate ms ns c d h hp ord

example (z t : Int) (ht : 0 < t) :
    (25*(15*t-z) ≥ 13*(29*t-2*z) ∧ 23*(13*t-z) ≥ 11*(27*t-2*z)) ↔ z=2*t :=
  interiorOnly z t ht

example (p q g l S h k s y : Int) :
    let late := l*q*((1+g)*y-S) - q*((g+1)*l*y-(2*l*S-s))
    let early := late + (l-k)*q*(g*h-2*S) + 2*q*s + p*k*(h+1) - q*(g*l-k)*h
    let penalty := (q*g-(p+q))*h-2*q*S-p
    late=q*(l*S-s) ∧ early=q*(s-l*S)-penalty*k :=
  reduction p q g l S h k s y

example (p q g S : Int) (hp : 0 < p) (hq : 0 < q)
    (hs : 0 < S) (hg : 2*(p+q) ≤ q*g) :
    0 < (q*g-(p+q))*(2*S+2)-2*q*S-p :=
  penaltyPos p q g S hp hq hs hg

example (q D H R K L N : Int) (hq : 0 < q) (hd : q < D) (he : q*H=D*K)
    (hr : K ≤ R) (hl : L < K) (hn : 0 ≤ N)
    (h : q*N < (D-q)*L) :
    0 < L ∧ 0 < K-L ∧ K-L ≤ R-L ∧ K-L < H-L-N :=
  exchangeRoom q D H R K L N hq hd he hr hl hn h

example (q D H K L d : Int) (hd : 0 < D) (he : q*H=D*K)
    (h : K ≤ L) (hu : 0 ≤ d) :
    0 ≤ (D-q)*L*d-q*(H-L)*d :=
  quotaMove q D H K L d hd he h hu

example (m n e r q D : Int) (hn : 2 ≤ n) (he : 1 ≤ e)
    (hr : 0 ≤ r) (ht : r < n) (hm : m=n*(e+1)+r)
    (hq : 0 < q) (hd : 2*q ≤ D) (big : D*n < q*m) :
    D*n < (D-q)*m ∧ n ≤ m-n*e ∧ q*(m-n*e) < D*n ∧ 0 < m-e-2 :=
  sizeChoice m n e r q D hn he hr ht hm hq hd big

example (p q a b x y : Int) (hp : 0 < p) (hq : 0 < q)
    (h : p*a + q*b ≤ p*x + q*y) (hy : y ≤ b) : a ≤ x :=
  Band.restore p q a b x y hp hq h hy

example (p q d s : Int) :
    p*(q*(d-s)) + q*(q*d+p*s) = q*(p+q)*d :=
  Band.swap p q d s

example (p q h r u : Int) (hp : 0 < p) (hq : 0 < q) (hu : 0 < u)
    (hlim : p*(h-r) ≤ (p+q)*u) : p*max 0 (h-u-r) ≤ q*u :=
  Band.upperMove p q h r u hp hq hu hlim

example (A B L R S : Int) (hr : 0 ≤ R) (hs : R ≤ S)
    (hl : 0 ≤ L) (hab : L*S ≤ A) (hbc : A < B*S) :
    max (A-B*R) 0 + L*R ≤ A :=
  Band.absorb A B L R S hr hs hl hab hbc

example (k e : Int) (hk : 50*k < 81) (he : 3*(27-10*e)<50*k) :
    2*(27-max 0 (10*(k+e)-27)) ≤ 50 :=
  Band.gap27 k e hk he

example (M n p q k e s : Int) (hn : 0 < n) (hp : 0 < p) (hq : 0 < q)
    (size : (p+q)*n < p*M) (hk : (p+q)*n*k < q*M)
    (he : q*(M-n*e) < (p+q)*n*k)
    (left : (p+q)*n*(s-1) ≤ q*(M-n))
    (right : 2*p*M ≤ p*n*(s+1)+(p+q)*n) :
    p*(M-max 0 (n*(k+e)-M)) ≤ (p+q)*n :=
  Band.closedBand M n p q k e s hn hp hq size hk he left right

example (M n p q k e s : Int)
    (hn : 0 < n) (hp : 0 < p) (hq : p < q)
    (slo : s*p ≤ p+q) (shi : p+q < (s+1)*p)
    (size : (p+q)*n < p*M)
    (ka : (p+q)*n*k < q*M) (kb : q*M ≤ (p+q)*n*(k+1))
    (ea : q*(M-n*e) < (p+q)*n*k) (eb : (p+q)*n*k ≤ q*(M-n*(e-1)))
    (out : q*(M-n) < (p+q)*n*(s-1) ∨ p*n*(s+1)+(p+q)*n < 2*p*M) :
    s-1 ≤ k ∧ 1 ≤ e ∧ e ≤ 2 ∧
    (p+q)*n < p*(M-max 0 (n*(k+e)-M)) :=
  Band.outsideBand M n p q k e s hn hp hq slo shi size ka kb ea eb out

#print axioms Band.restore
#print axioms Band.swap
#print axioms Band.rebate
#print axioms Band.upperMove
#print axioms Band.absorb
#print axioms Band.bandExclusion
#print axioms Band.gap27
#print axioms Band.closedBand
#print axioms Band.outsideBand
#print axioms OrderWindow.retained
#print axioms OrderWindow.against
#print axioms OrderWindow.aggregate
#print axioms OrderWindow.interiorOnly
#print axioms OrderWindow.reduction
#print axioms OrderWindow.penaltyPos
#print axioms OrderWindow.exchangeRoom
#print axioms OrderWindow.quotaMove
#print axioms OrderWindow.sizeChoice
#print axioms Window.cap
#print axioms Window.rectangle
#print axioms Window.high
#print axioms Window.low
#print axioms Window.earlier
#print axioms Window.soft
#print axioms Window.embedding
#print axioms Window.opposing
#print axioms Window.strict
#print axioms Window.losses
#print axioms Window.witness
#print axioms Window.shortage
#print axioms Window.edgeValues
#print axioms Window.edgeBound
#print axioms Window.sumBound
#print axioms Window.interior

