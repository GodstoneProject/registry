# §7 Predictions, and how to kill them

**Manuscript draft v0.1 · 2026-12-13 · status: results section draft**
**Sources**: experiment slate v0.1 (E1–E9), T2/T2b reports, CAND-0013.
**Claims register**: P1 (E4 signature), P-a/P-c status, E3 knob signature.

---

A theory that unifies two literatures earns its keep only by exporting
predictions the second literature did not expect. We register three
predictions here, each with an explicit kill condition, a named dataset or
organism, and a cost class — and we report one of them as **already
adjudicated, against our own earlier claim** (§3.3). Registration protocol
throughout: predictions and decision rules are time-stamped and committed
before the corresponding data are touched.

## 7.1 Prediction 1 — the noise dose-response (E4): doubling σ quarters Γ

**Statement.** In the Gompertz phase, Γ ≈ 2λd g/σ² (§5b, §6): the mortality
slope scales as the *inverse square* of the damage noise. Therefore a
graded proteotoxic-stress protocol (raising σ) in C. elegans or Drosophila
must show, across dose levels,

$$\sigma \to 2\sigma \;\Longrightarrow\; \Gamma \to \Gamma/4,
\qquad \text{baseline mortality } m_0 \uparrow .$$

**Why this is the money shot.** Every naïve "more damage, faster aging"
intuition expects the curve to steepen; the theory predicts the opposite —
more noise *flattens* the Gompertz slope while raising the baseline. The
signature is quantitative (a factor of 4, not a direction), unique to the
strong form, and executable in any standard worm or fly lab (cost class:
low). The methodological precedent is the mutation-rate sweep of Crotty
et al. (2001) on the virology side (Eigen-threshold tradition); no
dose-response of σ exists in aging model organisms.

**Kill condition.** Γ unresponsive to the σ dose, or responding in the
wrong direction → the strong form dies in vivo, and §5b–§6 survive only as
in-silico results. We will say so in the revision if that happens.

## 7.2 Prediction 2 — the direct computation of B(a) (P-c, GEROLONG)

**Statement.** At the DOSI level, B(a) = ε(a)·σ²(a) is age-independent
(§3.1). Given the GEROLONG longitudinal blood-count raw data, computing
B(a) per age bin must return a flat curve.

**Status of the prediction family.** The sister prediction P-a
(cross-channel consistency) has already been adjudicated in the activity
channel — and **failed as stated**: activity-channel B collapses with age
(bidirectional rejection of both flatness and mechanism-2 growth, §3.3,
four NHANES cycles, pre-registered blind protocol). That rejection
sharpened the claim to channel scope (§3.4) and raised the stakes of P-c:
it is now the decisive test of whether the DOSI-level mechanism-1 reading
survives contact with raw longitudinal data, and the designed answer to
the population-variance weakness (§3.5, weakest link). Data request is
pending with the Fedichev group.

**Kill condition.** B(a) significantly non-flat in either direction → the
mechanism-1 claim dies at the DOSI level as well, and the paper's Result 1
retracts to "mechanism decomposition is channel-resolved; the DOSI channel
remains to be typed".

## 7.3 Prediction 3 — the intervention-knob signature (E3)

**Statement.** Interventions that lower σ must *raise baseline mortality
less than they steepen Γ*: σ↓ ⟹ m₀ ↓ but Γ steeper (the fluctuation
buffer shrinks, so the closure gradient bites harder per year).
Interventions that slow the closure g flatten Γ instead. The two
signatures are separable in already-published survival curves (ITP
rapamycin and relatives; zero-cost reanalysis).

**Why it matters beyond the theory.** "Does the drug work?" is the only
question current geroprotector trials answer; the knob signature adds
"*which* knob does the drug turn?" — baseline vs. slope, σ vs. g — as a
new endpoint class for intervention studies (E8 generalizes this).

**Kill condition.** All interventions merely translate the survival curve
(Γ invariant across treatments) → the g/σ channels do not respond to
interventions, and the typing program's interventional arm is bounded.

## 7.4 The wider slate (registered, one paragraph)

Four further predictions are registered with the same discipline
(full text: the project's public experiment slate): **E5** — bird vs.
mammal primary-cell panels must show systematically lower σ in birds at
equal mass (the in-vitro signature of the spike phase's "quiet physiology,
sharper crash" reading, §5.4); **E7** — wearable-derived rolling AC1 as a
prospective kernel-distance dial, with the coupling clause's blind spot
declared in advance (pure boundary movers are invisible to AC1; the
protocol must co-collect event endpoints); **E9** — perturbation-response
assays cross-validating directly measured recovery time against
AC1-inferred τ (with the near-critical divergence of §4.6 as the stated
bias to watch); **E1/E2/E6** — zero-cost reanalyses already in the
pipeline (DOSI discriminant-plane decomposition; the HMD/WPP δ-term
phenomenology map, where only sign and Γ–δ correlation are claimed at
this stage; Stroustrup time-scaling re-analysis testing the "shared d₀,
varying g" structure).

## 7.5 The registration discipline

Every prediction above carries: a decision rule fixed before data access,
a rules-hash pinning preprocessing and thresholds, public code and data,
and a pre-committed kill condition. Predictions are the theory's stones:
registering them costs us the right to move the goalposts later — which
is exactly what makes them worth anything to the reader.

---

### Writing notes (not for the manuscript)
- Blueprint rule respected: three headline predictions (E4, P-c, E3);
  the rest demoted to the 7.4 paragraph; E2/E6 stay "in pipeline" until
  their data work completes (E2's WPP LogQuad caveat applies).
- 7.2's "already adjudicated against us" framing mirrors §6.3's
  falsification record — the paper's rhetorical spine is consistency
  about losing. Keep the tone flat, not confessional.
- If GEROLONG arrives before submission, 7.2 upgrades from prediction to
  result (new §3.6) — flag for the assembly pass.
