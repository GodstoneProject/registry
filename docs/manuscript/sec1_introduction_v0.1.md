# §1 Introduction

**Manuscript draft v0.1 · 2026-12-13 · status: introduction draft**
**Sources**: 论文蓝图 v0.1 §4.1; T2 报告; CONJ-0003; claim register C1–C7.

---

## 1.1 Two traditions that do not talk to each other

Aging research runs on two quantitative traditions that share a subject
and almost nothing else.

The first tradition is dynamical. Critical slowing down (CSD) — the
growth of recovery time and lag-1 autocorrelation as a system approaches
instability — has been imported from ecology and climate science into
biomedicine as a candidate early-warning signal of frailty, disease
onset, and death. Its promise is *state assessment*: from longitudinal
physiological measurements, read out how close an organism is to losing
resilience. The tradition's flagship human result is the dynamic
organism state indicator (DOSI) of Pyrkov et al. (2021), whose
age-dependent recovery time rises along a strikingly tight curve and
extrapolates to a loss of resilience near 120–150 years.

The second tradition is demographic. Since Gompertz (1825), the shape
of the mortality curve — the exponential rise of the hazard rate with
age, its late-life deceleration, and the conspicuous exceptions
(negligible senescence in some turtles and the naked mole-rat,
"maintenance-crash" profiles in seabirds) — has been the quantitative
spine of biodemography and evolutionary theories of aging. Its promise
is *population law*: mortality as a function of age is structured,
measurable, and comparable across species and cohorts.

The two traditions cite different literatures, use different data
(longitudinal individual time series vs. cohort life tables), and answer
different questions (how sick is this organism? vs. when do organisms
like this one die?). A first-passage tradition in demography — the
vitality models descending from Strehler and Mildvan (1960) through
Weitz and Fraser (2001) to Li and Anderson (2009, 2013) — does derive
mortality from stochastic dynamics, but its processes have no restoring
force and therefore no resilience, no recovery rate, and nothing for a
CSD indicator to measure: the bridge to the first tradition is absent
there as well. This paper proposes a framework in which both objects
exist and are provably linked.

## 1.2 The observational degeneracy

The obstacle is not a missing dataset but an ambiguous observable. The
readout of the entire CSD tradition — recovery is slowing — is
**degenerate**: in the class of linearizable stochastic models that
underlies CSD analysis, a rising recovery time $\tau = 1/\lambda$ can
be produced by two physically distinct mechanisms. The recovery rate
$\lambda$ itself may decay (the organism's repair machinery weakens),
or the noise power $B$ driving damage fluctuations may grow (the
environment of insults intensifies). Both mechanisms inflate the
variance-based early-warning indicators in similar ways, and both
produce "slower recovery" readings; but they imply opposite trajectories
for the fluctuation variance relative to baseline, different mortality
laws, and — most consequentially — different interventions. An
organism dying of mechanism 1 needs its recovery rate restored; an
organism dying of mechanism 2 needs its noise suppressed. Treating the
second patient with the first mechanism's medicine does nothing, and
neither the CSD literature nor the demographic literature can currently
tell the two patients apart.

## 1.3 What this paper does

We resolve the degeneracy by changing the object of study from recovery
statistics to geometry. An organism's physiological state wanders inside
a **viability kernel** — the set of states compatible with survival —
and death is first passage across its boundary (§2). Within this
framework the two mechanisms are no longer two readings of one curve
but two distinct deformations of the state space, and the traditions'
objects become two views of one process: CSD indicators track the
kernel's contraction (under an explicit coupling condition, §4), and
the mortality curve is the first-passage hazard of the shrinking kernel
(§5–§6). Our contributions:

1. **A mechanism decomposition with a human verdict.** Re-analyzing the
   published fits of Pyrkov et al. (2021), we show that their curves
   force the noise power to be age-independent: at the DOSI level,
   human aging proceeds purely through mechanism 1, recovery-rate decay
   (§3). The claim carries a stated limitation — population variance is
   not individual noise — and a registered test (§7).
2. **A bridge theorem, stated as a conjecture with its kill condition.**
   CSD indicators track kernel contraction if and only if the
   contraction couples into the Jacobian of the observed channel; a
   one-dimensional reduction confirms the discrimination with
   Spearman $-1.0$ across 81 configurations, and a counterexample
   (CE-4b) delimits the clause (§4).
3. **A phase diagram of mortality.** The shape of the mortality law is
   not universal but falls into three phases — Gompertz, catastrophic
   spike, and negligible senescence — organized by the dimensionless
   closure rate $\gamma = g/(\lambda\sigma_x)$, mapping onto the
   mammalian, seabird, and naked-mole-rat phenotypes (§5).
4. **Two quantitative laws.** A crash-window scaling
   $W \approx 3\sigma_x/c$ (CV $=4.5\%$ over a 13.5$\times$ width
   range) and a late-life curvature identity $\Gamma^2/|\delta| = 2d_{\mathrm{mid}}^2$,
   derived from a five-step asymptotic program and verified
   zero-parameter against 40 simulated configurations — including the
   honest record of an earlier version of the identity that the data
   killed (§5b, §6).
5. **Three registered predictions** with pre-committed falsification
   conditions and the public datasets that can adjudicate them (§7).

## 1.4 What this paper does not do

Three disclaimers, placed early because the paper's genre invites
overreading. We do not claim that the one-dimensional reduction is a
model of any specific organism; it is a theorem-generating device whose
predictions are tested against data, not a fitted description. We do
not claim a new biomarker; DOSI is taken as given, and our contribution
is to interpret what it measures. And we do not claim that human aging
*is* mechanism 1 at every biological level — only that the dominant
longitudinal readout currently available admits no mechanism-2
component. Section 8 discusses what would change our minds.

---

### Writing notes (not for the manuscript)
- 1.2's "two patients" paragraph is the paper's pitch in miniature —
  keep it aligned with the abstract and with §7's intervention
  prediction (E3); if either moves, move this too.
- Contribution list deliberately matches the claim register C1–C7
  one-to-one minus C5/C7 caveats, which live in their own sections;
  do not add claims here that lack a section.
- "To our knowledge" in 1.1 is load-bearing and currently unaudited —
  the two novelty checks (moving-boundary constant 3; two-mechanism
  decomposition precedent) may force a downgrade here as well.
- 1.4 exists because the Müller lesson generalizes: overclaimed
  introductions are how drafts get desk-rejected. Do not soften it.
