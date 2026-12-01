import FormalConjectures.ErdosProblems.«1122»

theorem OMA.solution : type_of% @Erdos1122.erdos_1122.variants.monotone := by
  intro f hf hm
  have hf1 : f 1 = 0 := by have := hf 1 (by decide) 1 (by decide) (by decide); linarith
  have hle {a b : ℕ} (ha : 1 ≤ a) (hab : a ≤ b) : f a ≤ f b :=
    Nat.le_induction le_rfl (fun _ hb ih => ih.trans (hm _ (ha.trans hb))) b hab
  have hf2 : 0 ≤ f 2 := hf1 ▸ hle (by decide) (by decide)
  have hf3 : 0 ≤ f 3 := hf1 ▸ hle (by decide) (by decide)
  have hgr (i : ℕ) : f (2 ^ (i + 1) + 1) ≤ i * f 2 + f 3 := by
    induction i with
    | zero => norm_num
    | succ i ih =>
      have := hle (Nat.succ_le_iff.2 (by positivity))
        (show 2 ^ (i + 2) + 1 ≤ 2 * (2 ^ (i + 1) + 1) by rw [pow_succ']; omega)
      rw [hf 2 (by decide) _ (by positivity) (by rw [pow_succ', Nat.coprime_mul_left_add_right]; simp)] at this
      push_cast; linarith
  have hsg (m : ℕ) (e : ℝ) (he : 0 < e) :
      ∃ a, 0 < a ∧ m.Coprime a ∧ f (a + 2 * m) - f a < e := by
    let K := 2 * m; let q (j : ℕ) := 1 + K * j
    by_contra! h
    have hlin (j : ℕ) : (j : ℝ) * e ≤ f (q j) := by
      induction j with
      | zero => simp [q, hf1]
      | succ j ih =>
        have hg := h (q j) (by dsimp [q]; omega)
          (by change m.Coprime (1 + 2 * m * j); rw [show 2 * m * j = 2 * j * m by ring, Nat.coprime_add_mul_right_right]; simp)
        rw [show q j + 2 * m = q (j + 1) by dsimp [q, K]; ring] at hg; push_cast; linarith
    obtain ⟨i, hi⟩ := exists_nat_gt (((2 + K : ℝ) * f 2 + f 3) / e + 1)
    have hK : K ≤ 2 ^ (K + 1) := (Nat.le_succ K).trans (K + 1).lt_two_pow_self.le
    have hcmp : q (2 ^ (2 * i)) ≤ 2 ^ (2 * i + K + 1) + 1 := by
      rw [show 2 * i + K + 1 = K + 1 + 2 * i by omega, pow_add]
      simpa [q, Nat.add_comm 1] using Nat.add_le_add_right (Nat.mul_le_mul_right (2 ^ (2 * i)) hK) 1
    have h1 := hlin (2 ^ (2 * i))
    have h2 := (hle (by dsimp [q]; omega) hcmp).trans (hgr (2 * i + K))
    have hp2 : ((i + 1) * i : ℝ) ≤ (2 ^ (2 * i) : ℕ) := mod_cast
      (Nat.mul_le_mul (show i + 1 ≤ 2 ^ i from i.lt_two_pow_self) (i.le_succ.trans i.lt_two_pow_self)).trans_eq (by rw [← pow_add, ← two_mul])
    push_cast at h1 h2 hp2
    have hi1 : (1 : ℝ) < i := by
      have := div_nonneg (show 0 ≤ (2 + (K : ℝ)) * f 2 + f 3 by positivity) he.le; linarith
    have hei := (div_lt_iff₀ he).1 (by linarith : ((2 + K : ℝ) * f 2 + f 3) / e < i)
    linarith [mul_lt_mul_of_pos_left hei (by linarith : (0 : ℝ) < i + 1),
      mul_le_mul_of_nonneg_right hp2 he.le,
      mul_nonneg (by linarith : (0 : ℝ) ≤ i) (show 0 ≤ (K : ℝ) * f 2 + f 3 by positivity)]
  have hps (m : ℕ) (hm0 : 0 < m) (r : ℕ) : f (m ^ (r + 1)) = f (m ^ r) + f m := by
    obtain rfl | hm2 := eq_or_ne m 1
    · simp [hf1]
    by_contra hne
    let e := |f (m ^ (r + 1)) - (f (m ^ r) + f m)| / 2
    obtain ⟨a, ha, hcop, hgap⟩ := hsg m e (half_pos (abs_pos.2 (sub_ne_zero.2 hne)))
    let x := a + m
    have hx : 0 < x := by omega
    have hmsq : 0 < m * m := mul_pos hm0 hm0
    have hmx : 1 < m * x := (show 1 < m by omega).trans_le (Nat.le_mul_of_pos_right _ hx)
    have hmid := hf (m ^ (r + 1)) (by positivity) x hx ((Nat.coprime_add_self_right.2 hcop).pow_left _)
    have h1 : f m + f a ≤ f (m * x - 1) :=
      hf m hm0 a ha hcop ▸ hle (mul_pos hm0 ha) (by dsimp [x]; rw [mul_add]; omega)
    have h2 := hle (mul_pos (pow_pos hm0 r) (by omega))
      (show m ^ r * (m * x - 1) ≤ m ^ (r + 1) * x by rw [pow_succ, mul_assoc]; exact Nat.mul_le_mul_left _ (Nat.sub_le _ _))
    rw [hf _ (by positivity) _ (by omega) ((Nat.Coprime.of_dvd_left (dvd_mul_right m x)
      ((Nat.coprime_self_sub_right (by omega)).2 (by simp))).pow_left _), hmid] at h2
    have h3 := hle (mul_pos (pow_pos hm0 _) hx)
      (show m ^ (r + 1) * x ≤ m ^ r * (m * x + 1) by rw [pow_succ, mul_assoc]; exact Nat.mul_le_mul_left _ (Nat.le_succ _))
    rw [hmid, hf _ (by positivity) _ (by positivity)
      ((by rw [Nat.coprime_mul_left_add_right]; simp : m.Coprime (m * x + 1)).pow_left _)] at h3
    have h4 : f (m * x + 1) ≤ f m + f (a + 2 * m) :=
      hf m hm0 _ (by omega) ((Nat.coprime_add_mul_right_right m a 2).2 hcop) ▸
        hle (by omega) (by dsimp [x]; nlinarith [show 2 ≤ m by omega])
    have : |f (m ^ (r + 1)) - (f (m ^ r) + f m)| ≤ f (a + 2 * m) - f a :=
      abs_le.2 ⟨by linarith [hle hx (show x ≤ a + 2 * m by omega)], by linarith [hle ha (show a ≤ x by omega)]⟩
    dsimp [e] at hgap; linarith
  have hpow (a : ℕ) (ha : 0 < a) (r : ℕ) : f (a ^ r) = r * f a := by
    induction r with | zero => simp [hf1] | succ r ih => rw [hps a ha r, ih]; push_cast; ring
  have hl2 : 0 < Real.log 2 := Real.log_pos (by norm_num)
  let c := f 2 / Real.log 2
  have hc : 0 ≤ c := div_nonneg hf2 hl2.le
  have hcl : c * Real.log 2 = f 2 := div_mul_cancel₀ _ hl2.ne'
  refine ⟨c, fun n hn => ?_⟩
  by_contra hne
  have hpos := abs_pos.2 (sub_ne_zero.2 hne)
  obtain ⟨t, ht⟩ := exists_nat_gt (f 2 / |f n - c * Real.log n|)
  let k := Nat.log 2 (n ^ t)
  have hlo : 2 ^ k ≤ n ^ t := Nat.pow_log_le_self _ (pow_ne_zero _ hn.ne')
  have hhi : n ^ t ≤ 2 ^ (k + 1) := (Nat.lt_pow_succ_log_self (by decide) _).le
  have hfl := hpow 2 (by decide) k ▸ hpow n hn t ▸ hle (pow_pos (by decide : 0 < 2) k) hlo
  have hfh := hpow n hn t ▸ hpow 2 (by decide) (k + 1) ▸ hle (pow_pos hn t) hhi
  have logs {a b i j : ℕ} (ha : 0 < a) (h : a ^ i ≤ b ^ j) :
      (i : ℝ) * (c * Real.log a) ≤ j * (c * Real.log b) := by
    have hR : (a : ℝ) ^ i ≤ (b : ℝ) ^ j := mod_cast h
    simpa only [Real.log_pow, mul_left_comm] using
      mul_le_mul_of_nonneg_left (Real.log_le_log (pow_pos (Nat.cast_pos.2 ha) i) hR) hc
  have hcl1 := logs (by decide : 0 < 2) hlo; have hch1 := logs hn hhi
  norm_cast at hcl1 hch1; rw [hcl] at hcl1 hch1; push_cast at hfh hch1
  have hbd : |(t : ℝ) * (f n - c * Real.log n)| ≤ f 2 := by rw [mul_sub]; exact abs_le.2 ⟨by nlinarith, by nlinarith⟩
  rw [abs_mul, abs_of_nonneg (Nat.cast_nonneg t)] at hbd
  exact not_lt_of_ge hbd ((div_lt_iff₀ hpos).1 ht)
