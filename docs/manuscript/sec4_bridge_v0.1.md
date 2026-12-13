# §4 The bridge: when does the shadow track the object?

**Manuscript draft v0.1 · 2026-12-13 · status: results section draft**
**Sources**: CONJ-0003 v0.4 (conjecture statement + coupling clause),
SR discriminant-experiment report v0.1, parameter-sweep & counterexample
report v0.1.
**Anchor figure**: Fig. 2. **Claims register**: C3 (bridge conjecture,
coupling-clause version).

---

## 4.1 "Slower recovery" has two different mathematical causes

Critical slowing down (CSD) — the triplet of rising recovery time,
variance, and lag-1 autocorrelation (AC1) — is the standard early-warning
signature of approaching tipping points, and it has a published
manifestation in human aging: the DOSI recovery time grows monotonically
with age while variance rises in step (Pyrkov et al. 2021). But the same
triplet can be produced by two mechanistically different geometries:

- **mechanism (i), parameter drift**: the viability kernel is fixed while
  the dynamics' leading eigenvalue drifts toward zero — the organism
  *loses recovery strength*;
- **mechanism (ii), state drift**: recovery strength is unchanged while
  the physiological state approaches the kernel boundary — the organism
  *runs out of room*.

The distinction is not academic: the interventions differ (stabilize the
fixed point vs. move away from the wall), and only in the second case do
CSD indicators carry information about the kernel's geometry. The bridge
conjecture asks when — and in what sense — the shadow (CSD) tracks the
object (the kernel).

## 4.2 The weak form, with its coupling clause

**Weak form (duality).** In senescent physiological dynamics, the CSD
triplet is a monotone function of the distance to the kernel boundary,
dist$(X(t),\,\partial\mathrm{Viab}_a(K))$ — an empirical probe of kernel
geometry exists.

**Coupling clause** (forced by counterexample CE-4b, §4.4): the monotone
relation holds **if and only if the kernel's shrinkage changes the
Jacobian — the recovery rate λ — at the observed channel's fixed point**.
The clause comes with a measured division of labor among indicators
(counterexample-automated-search v0.2):

- **AC1 reads the λ channel only** (production drift / clearance decay);
  it is blind to the σ channel (noise growth) and to pure boundary motion;
- **variance reads λ and σ**;
- **pure boundary motion is visible only in the hazard rate**.

No single indicator tomographs the kernel; jointly they do. This division
of labor is exactly what the two human channels of §3 display: the DOSI
channel (λ motion coupled) shows the full CSD signature, while the
activity channel (σ and B collapsing, λ rising) shows fluctuation
contraction without approaching any boundary.

## 4.3 The discriminant experiment on the SR dynamics

We test the weak form on a controlled extension of the senescent-cell
turnover (SR) model of Karin et al. (2019), chosen because it is the
published 1-D system that already produces Gompertz mortality from
mechanism (i) alone — the hardest test bed for a kernel claim.

**Stage 1 (1-D, pipeline validation).** Along the model's age axis, the
kernel margin shrinks monotonically; empirical CSD indicators order
perfectly against it (Spearman: margin × AC1 = −0.93, × variance = −1.00,
× recovery time = −0.79). Expected in 1-D — its value is calibration:
the theoretical 1/λ recovery time and the Monte-Carlo median diverge
systematically near criticality (407 vs 63 days at a = 1.45 yr), pinning
a measurement-protocol warning (§4.6).

**Stage 2 (2-D toy body, the test proper).** Damage X and repair resource
R in two compartments; R wears under its own load (decoder damage,
γ = 0.005) and slowly regenerates (ρ = 0.01); control u ∈ {0, 0.1}. The
stochastic viability kernel is computed by backward Bellman iteration
(5-point Gauss–Hermite expectation, 365-day horizon, survival ≥ 0.99,
340×60 grid). Across the age slices:

| age (yr) | kernel area share | AC1 (X only) |
|---|---|---|
| 0.3 | 0.985 | 0.821 |
| 0.9 | 0.847 | 0.968 |
| 1.3 | 0.649 | 0.998 |
| 1.5 | 0.550 | 0.9995 |

The kernel shrinks monotonically (0.985 → 0.550); AC1 of the *observed
channel only* rises monotonically (0.82 → 0.9995); Spearman = **−1.0**.
The weak form holds in the toy body: CSD carries ordinal information
about kernel shrinkage. Status: **TOY-CONFIRMED — one parameter point,
generality unproved**, reported as such.

## 4.4 Stress tests: 81 confirmations and one scope-cutting counterexample

Generality was probed two ways. A parameter sweep (γ, ρ, u_max, ε, three
levels each — 81 points) confirmed the monotone relation at **81/81**
points with no transition or failure region. More decisively, an
automated counterexample search (six targeted constructions) produced
**CE-4b**: a system whose kernel area collapses (0.738 → 0.192) while AC1
stays flat (±0.005) — pure boundary motion that changes nothing in the
observed channel's Jacobian. The weak form survived, but its domain was
cut out: fluctuation-based indicators are blind to pure boundary motion;
only the hazard-rate channel sees it. The coupling clause of §4.2 is this
counterexample written as a theorem-shaped restriction. We regard CE-4b
as the experiment's most valuable output — it converted a vague
"conjecture" into a domain-bounded statement with a named boundary.

## 4.5 The strong form, precisely stated (and precisely weakened)

**Strong form (simultaneity with coupling).** In aging, mechanisms (i)
and (ii) occur *simultaneously and coupled*: the survival set's boundary
is the dynamics' tipping manifold, and the Gompertz hazard law is the
first-passage flux across the shrinking boundary — with the exponent Γ
given explicitly by the closure rate, noise, and recovery parameters.

Two honest downgrades are built into the statement. First, Karin et al.
(2019) prove that mechanism (i) *alone* suffices for Gompertz (fixed
threshold, parameter drift only) — so "identical" was weakened to
"simultaneous and coupled", with the discrimination assigned to
experiment. Second, the naive geometry-only equivalence (drift and
boundary motion are interchangeable) was falsified numerically (§5.1):
the hazard depends on (gap, λ, σ) jointly. The explicit Γ map that the
strong form promises is constructed and validated in §5b; its phase
dependence is §5's three-phase diagram.

## 4.6 A measurement-protocol warning

Near criticality, standard CSD estimation breaks in two ways: the
linearization underlying 1/λ recovery-time conversion fails, and common
return-threshold criteria truncate the tail (in Stage 1, theory and
simulation diverge 6× at the oldest ages). CSD measurement protocols in
the near-critical regime — exactly where aging data live — need dedicated
design; we flag this as a methodological caveat for the whole biomarker
literature and record it in Methods.

## 4.7 Honest boundaries

1. Stage 2 is one parameter point of one toy system; the 81-point sweep
   covers a neighborhood, not the space. The counterexample search
   continues (CE-4b's siblings for variance and hazard channels).
2. The kernel is measured by area share; the conjecture speaks of
   boundary distance — in 2-D these are not synonymous, and a
   dist-based criterion is the next computation (CE-4b raised its
   priority: area cannot see distance gradients).
3. Age-slice quasi-statics: the kernel is computed with age frozen
   within each 365-day horizon.
4. AC1 saturates (0.9995): ordinal information truncates at the ceiling;
   near-critical regimes need the hazard-rate channel as the
   tiebreaker (§3's division of labor).
5. Two implementation bugs were found and fixed mid-experiment
   (expectation vs. worst-case noise banding; reflective boundary at
   X<0), with the full repair trail in the repository history — we
   disclose this because the certificate culture of the project
   requires it, and because both fixes *strengthened* the reported
   monotonicity.

**Figure 2. The bridge conjecture and its discriminant experiment.**
(a) The viability-kernel concept: physiological state space, survival
set K, kernel boundary, and death as first passage. (b) Stage-2
experiment on the SR model: as the kernel area shrinks (0.985 → 0.550),
AC1 of the observed channel rises monotonically (0.82 → 0.9995);
Spearman(kernel margin × AC1) = −1.0, while kernel margin × variance
yields −0.93 — the shadow tracks the object only through the coupled
channel. (c) The coupling clause: contraction couples into the
observed channel's Jacobian (left) vs. the CE-4b counterexample, where
kernel area collapses (0.738 → 0.192) while AC1 changes within ±0.005.

![Figure 2](../../conjectures/assets/CONJ-0003/fig2_regime_map.png)

---

### Writing notes (not for the manuscript)
- Fig. 2a = kernel concept diagram; Fig. 2b = Stage-2 kernel area vs AC1
  (Spearman −1.0); Fig. 2c = coupling-clause schematic (three channels,
  who sees what).
- The CE-4b paragraph is the section's center of gravity — referee-proof
  the claim by leading with the counterexample, not burying it.
- Lamiral 2026 (stochastic kernel + negative result on kernel-margin
  proxies) must be answered in Methods/Discussion per the due-diligence
  report — add a sentence when the citation block is assembled.
- C3 status after this section: TOY-CONFIRMED + sweep 81/81 + domain
  cut by CE-4b; dist-version pending; strong form pointer to §5b.
