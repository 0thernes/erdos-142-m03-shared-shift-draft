import Std

/-!
# Merging a pair of masked grids

All sums are ordinary finite sums. The vertex group has arbitrary
dimension over the field with five elements. The two sides of the grid
can have different lengths. Edges are listed, so the construction allows
an empty mask and repeated edges. Integer weights allow a common
denominator to be cleared.

The change of variables writes the second root as x + h and shifts every
vertex on the first side by x. The unused root supplies the factor 5^n.
-/

namespace M03.Merge

abbrev F := Fin 5
abbrev V (n : Nat) := Fin n → F
abbrev Edges (r s : Nat) := List (Fin r × Fin s)

variable {A : Type} {n r s : Nat}

def prepend (a : A) (v : Fin r → A) : Fin (r+1) → A :=
  Fin.cases a v

def tuples (S : (A → Int) → Int) : {k : Nat} → ((Fin k → A) → Int) → Int
  | 0, f => f Fin.elim0
  | k+1, f => S (fun a => tuples S (fun v : Fin k → A => f (prepend a v)))

/-- Independent changes of variables in any finite tuple. -/
theorem reindex (S : (A → Int) → Int) (φ : Fin r → A → A)
    (preserves : ∀ i f, S (fun a => f (φ i a)) = S f)
    (f : (Fin r → A) → Int) :
    tuples S (fun v : Fin r → A => f (fun i => φ i (v i))) = tuples S f := by
  induction r with
  | zero =>
    simp only [tuples]
    apply congrArg f
    funext i
    exact Fin.elim0 i
  | succ r ih =>
    have commute (a : A) (v : Fin r → A) :
        (fun i => φ i (prepend a v i)) =
          prepend (φ 0 a) (fun i => φ i.succ (v i)) := by
      funext i
      cases i using Fin.cases <;> rfl
    have tail (a : A) := ih (fun i => φ i.succ)
      (fun i => preserves i.succ) (fun v => f (prepend (φ 0 a) v))
    simp only [tuples, commute, tail]
    exact preserves 0 (fun b => tuples S (fun v : Fin r → A => f (prepend b v)))

def sum5 (f : F → Int) : Int := f 0 + f 1 + f 2 + f 3 + f 4

theorem sum5_shift (a : F) (f : F → Int) :
    sum5 (fun t => f (a+t)) = sum5 f := by
  have split : ∀ i : F, i=0 ∨ i=1 ∨ i=2 ∨ i=3 ∨ i=4 := by decide
  rcases split a with rfl|rfl|rfl|rfl|rfl
  all_goals simp [sum5, Fin.reduceAdd] <;> omega

def add (x y : V n) : V n := fun i => x i + y i
def sub (x y : V n) : V n := fun i => x i - y i
def total (f : V n → Int) : Int := tuples sum5 f

theorem total_shift (x : V n) (f : V n → Int) :
    total (fun h => f (add x h)) = total f :=
  reindex sum5 (fun i t => x i + t) (fun i => sum5_shift (x i)) f

theorem total_constant (c : Int) :
    total (fun _ : V n => c) = (5 : Int)^n * c := by
  induction n with
  | zero => simp [total, tuples]
  | succ n ih =>
    unfold total at *
    simp only [tuples, ih, sum5, Int.pow_succ]
    grind

def shift (x : V n) (z : Fin r → V n) := fun i => add x (z i)
def unshift (x : V n) (z : Fin r → V n) := fun i => sub (z i) x

theorem inverse_changes (x h : V n) (z : Fin r → V n) :
    sub (add x h) x = h ∧ add x (sub h x) = h ∧
    unshift x (shift x z) = z ∧ shift x (unshift x z) = z := by
  have left : ∀ a b : F, (a+b)-a=b := by decide
  have right : ∀ a b : F, a+(b-a)=b := by decide
  refine ⟨?_, ?_, ?_, ?_⟩
  · funext i
    exact left _ _
  · funext i
    exact right _ _
  · funext i j
    exact left _ _
  · funext i j
    exact right _ _

theorem tuples_shift (x : V n) (f : (Fin r → V n) → Int) :
    tuples total (fun z => f (shift x z)) = tuples total f :=
  reindex total (fun _ a => add x a) (fun _ => total_shift x) f

def grid (f : V n → Int) (z : Fin r → V n) (y : Fin s → V n) :
    Edges r s → Int
  | [] => 1
  | (i,j) :: es => f (add (z i) (y j)) * grid f z y es

def root (f : V n → Int) (x : V n) (z : Fin r → V n)
    (y : Fin s → V n) (es : Edges r s) :=
  grid (fun t => f (add x t)) z y es

def intersection (f g : V n → Int) (h : V n) : V n → Int :=
  fun t => f t * g (add t h)

theorem pair_at_point (f g : V n → Int) (x h : V n) (z : Fin r → V n)
    (y : Fin s → V n) (es : Edges r s) :
    root f x z y es * root g (add x h) z y es =
      grid (intersection f g h) (shift x z) y es := by
  have assoc (a b c : V n) : add a (add b c) = add (add a b) c := by
    have assoc5 : ∀ l m t : F, l+(m+t)=(l+m)+t := by decide
    funext i
    exact assoc5 _ _ _
  have rearrange (a b : V n) : add (add x h) (add a b) = add (add (add x a) b) h := by
    have perm : ∀ i j k l : F, (i+j)+(k+l)=((i+k)+l)+j := by decide
    funext i
    exact perm _ _ _ _
  unfold root
  induction es with
  | nil => simp [grid]
  | cons e es ih =>
    obtain ⟨i,j⟩ := e
    simp only [grid, intersection, shift, rearrange, assoc x (z i) (y j)] at *
    grind

/-- Sum identity for a fixed ordered pair of roots at separation h. -/
theorem pair_fixed (f g : V n → Int) (x h : V n) (es : Edges r s) :
    tuples total (fun z => tuples total (fun y =>
      root f x z y es * root g (add x h) z y es)) =
    tuples total (fun z => tuples total (fun y =>
      grid (intersection f g h) z y es)) := by
  simp only [pair_at_point]
  exact tuples_shift x (fun z => tuples total (fun y => grid (intersection f g h) z y es))

/-- Summing both roots gives one derivative grid per shift, each counted
once per possible first root. All edges share the same h. -/
theorem merged_grid (f g : V n → Int) (es : Edges r s) :
    total (fun x => total (fun x' =>
      tuples total (fun z => tuples total (fun y => root f x z y es * root g x' z y es)))) =
    (5 : Int)^n * total (fun h =>
      tuples total (fun z => tuples total (fun y => grid (intersection f g h) z y es))) := by
  have inner (x : V n) :
      total (fun x' => tuples total (fun z => tuples total (fun y =>
        root f x z y es * root g x' z y es))) =
      total (fun h => tuples total (fun z => tuples total (fun y =>
        grid (intersection f g h) z y es))) := by
    rw [← total_shift x (fun x' => tuples total (fun z => tuples total (fun y =>
      root f x z y es * root g x' z y es)))]
    simp only [pair_fixed]
  simp only [inner, total_constant]

#print axioms reindex
#print axioms inverse_changes
#print axioms pair_at_point
#print axioms pair_fixed
#print axioms merged_grid

end M03.Merge

