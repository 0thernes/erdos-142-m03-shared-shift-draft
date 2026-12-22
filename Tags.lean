import Std

/-!
# The five-element tag calculation

The coefficient at zero is scaled to 2. Each nonconstant cosine has
two coefficients of magnitude 1 after this scaling. Frequencies 2
and 3 in Fin 5 are the pair ±3.

For three sites, both the slopes and their affine tag values vary.
For four consecutive sites, the three moment equations leave one
parameter. The last computation sums over that parameter and the
two tag coordinates, so its normalization is 16 * 25 = 400.
-/

namespace M03.Tags

abbrev F := Fin 5

/-- Twice the signed Fourier coefficient at a specified tag. -/
def coeff (tag frequency : F) : Int :=
  if frequency = 0 then 2
  else if frequency = 1 ∨ frequency = 4 then
    if tag = 0 then 1 else if tag = 3 then -1 else 0
  else if tag = 1 ∨ tag = 2 then 1 else 0

def atSlope (u d t : F) := u + t * d

theorem one_site (u d t a : F) (hz : a = 0) :
    coeff (atSlope u d t) a = 2 := by
  rw [hz]
  rfl

theorem two_sites :
    ∀ t s a b : F, t ≠ s → a + b = 0 → t * a + s * b = 0 → a = 0 ∧ b = 0 := by
  decide

/-- For the prime five, every three distinct slopes have a midpoint. -/
theorem some_midpoint :
    ∀ t s r : F, t ≠ s → s ≠ r → t ≠ r →
      t + r = s + s ∨ t + s = r + r ∨ s + r = t + t := by
  decide

theorem zero_factor :
    ∀ t s z : F, t ≠ s → t * z = s * z → z = 0 := by
  decide

/-- The surviving triple of frequency labels at an arithmetic progression. -/
theorem midpoint_support :
    ∀ i j k a : F, i + k = j + j →
      coeff i a ≠ 0 → coeff j (-(a + a)) ≠ 0 → coeff k a ≠ 0 → a = 0 := by
  decide

theorem midpoint (u d t s r a b c : F) (hts : t ≠ s) (hm : t + r = s + s)
    (ha : coeff (atSlope u d t) a ≠ 0) (hb : coeff (atSlope u d s) b ≠ 0)
    (hc : coeff (atSlope u d r) c ≠ 0)
    (h0 : a + b + c = 0) (h1 : t * a + s * b + r * c = 0) :
    a = 0 ∧ b = 0 ∧ c = 0 := by
  have heq : t * (a - c) = s * (a - c) := by grind
  have hd := zero_factor t s (a - c) hts heq
  have hc' : c = a := by grind
  have hb' : b = -(a + a) := by grind
  rw [hc'] at hc
  rw [hb'] at hb
  have hm' : atSlope u d t + atSlope u d r = atSlope u d s + atSlope u d s := by
    unfold atSlope
    grind
  have hz := midpoint_support _ _ _ _ hm' ha hb hc
  grind

/-- Constant tag direction d = 0 is included. -/
theorem triple (u d t s r a b c : F) (hts : t ≠ s) (hsr : s ≠ r) (htr : t ≠ r)
    (ha : coeff (atSlope u d t) a ≠ 0) (hb : coeff (atSlope u d s) b ≠ 0)
    (hc : coeff (atSlope u d r) c ≠ 0)
    (h0 : a + b + c = 0) (h1 : t * a + s * b + r * c = 0) :
    a = 0 ∧ b = 0 ∧ c = 0 := by
  rcases some_midpoint t s r hts hsr htr with h | h | h
  · exact midpoint u d t s r a b c hts h ha hb hc h0 h1
  · have z := midpoint u d t r s a c b htr h ha hc hb (by grind) (by grind)
    exact ⟨z.1, z.2.2, z.2.1⟩
  · have z := midpoint u d s t r b a c (Ne.symm hts) h hb ha hc (by grind) (by grind)
    exact ⟨z.2.1, z.1, z.2.2⟩

/-- The zero, linear and quadratic moments for slopes 0, 1, 2, 3. -/
theorem four_shape :
    ∀ a b c d : F,
    (a + b + c + d = 0 ∧ b + 2 * c + 3 * d = 0 ∧ b + 4 * c + 9 * d = 0) ↔
      (b = -(3 * a) ∧ c = 3 * a ∧ d = -a) := by
  decide

def term (u d a : F) : Int :=
  coeff u a * coeff (u + d) (-(3 * a)) *
    coeff (u + 2 * d) (3 * a) * coeff (u + 3 * d) (-a)

def negative (u d a : F) : Prop :=
  (((u = 0 ∧ d = 1) ∨ (u = 3 ∧ d = 4)) ∧ (a = 1 ∨ a = 4)) ∨
  (((u = 1 ∧ d = 2) ∨ (u = 2 ∧ d = 3)) ∧ (a = 2 ∨ a = 3))

instance (u d a : F) : Decidable (negative u d a) := by
  unfold negative
  infer_instance

theorem term_table :
    ∀ u d a : F, term u d a = if a = 0 then 16 else if negative u d a then -1 else 0 := by
  decide

def sum5 (f : F → Int) : Int := f 0 + f 1 + f 2 + f 3 + f 4

def total : Int := sum5 fun u => sum5 fun d => sum5 fun a => term u d a

theorem total_scaled : total = 392 := by
  decide

theorem factor : 50 * total = 49 * (16 * 25) := by
  rw [total_scaled]
  decide

#print axioms two_sites
#print axioms some_midpoint
#print axioms midpoint_support
#print axioms triple
#print axioms four_shape
#print axioms term_table
#print axioms total_scaled
#print axioms factor

end M03.Tags
