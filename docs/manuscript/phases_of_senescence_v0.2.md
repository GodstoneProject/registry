# Phases of senescence: a viability-kernel theory linking critical slowing down to the shape of mortality laws

Yonggang Liu¹ (independent researcher) — GodstoneProject@163.com · Yajun Li² (affiliation TBD — to be confirmed)
Manuscript v0.3 (assembled by assemble.py). Target: arXiv q-bio.QM, cross-list cond-mat.stat-mech.

## Abstract

Aging research carries two quantitative traditions that barely speak to
each other: dynamical-systems biomarkers built on critical slowing
down, and demographic mortality laws epitomized by Gompertz. We propose
a viability-kernel theory that unifies them. An organism's physiological
state wanders inside a viability kernel — the set of states compatible
with survival — and death is first passage across its moving boundary.
Two and only two mechanisms move an organism toward death: the recovery
rate λ decays, or the damage-noise power B grows; they produce identical
"slower recovery" readings but opposite predictions for fluctuation
variance. Re-analyzing the published fits of Pyrkov et al. (2021), we
show that their curves force B to be age-independent: at the level of
their dynamical stability indicator, human aging proceeds purely through
recovery-rate decay. In a one-dimensional reduction with a shrinking
kernel, the shape of the mortality law is not universal but falls into
three phases — Gompertz, catastrophic spike, and negligible senescence —
organized by the dimensionless closure rate γ = g/(λσ_x) and mapping
onto the mammalian, seabird ("maintenance-crash"), and naked-mole-rat
phenotypes. Within the spike phase we find a scaling law for the crash
window, W ≈ 3σ_x/c (CV = 4.5% over a 13.5× width range); within the
Gompertz phase we derive the hazard exponent Γ(t) and a curvature
identity, Γ²/|δ| = 2d_mid², that pins down the late-life mortality
deceleration known to be generic in Markov mortality models (Weitz &
Fraser 2001; Steinsaltz & Evans 2004), verified zero-parameter against
40 simulated configurations (0.07 dex) — including the record of an
earlier identity the data killed. We register three falsifiable
predictions — a noise-dose response, activity- and blood-channel tests
of the mechanism decomposition, and an intervention-knob asymmetry in
which lowering noise raises baseline mortality yet steepens Γ — together
with the public datasets that can decide them. Senescence, we argue, is
not a necessity but a phase: the open question is not why we age, but
where exactly we sit in the phase diagram, and how far the nearest
boundary is.

## 1. Introduction
---

### 1.1 Two traditions that do not talk to each other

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

### 1.2 The observational degeneracy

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

### 1.3 What this paper does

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

### 1.4 What this paper does not do

Three disclaimers, placed early because the paper's genre invites
overreading. We do not claim that the one-dimensional reduction is a
model of any specific organism; it is a theorem-generating device whose
predictions are tested against data, not a fitted description. We do
not claim a new biomarker; DOSI is taken as given, and our contribution
is to interpret what it measures. And we do not claim that human aging
*is* mechanism 1 at every biological level — only that the dominant
longitudinal readout currently available admits no mechanism-2
component. Section 8 discusses what would change our minds.

## 2. The viability-kernel framework
(difference paragraphs, after full-text reading of the two core precedents).

---

### 2.1 States, boundaries, and the kernel

We model an organism's physiology as a controlled diffusion on a state
space $\mathcal{X}\subseteq\mathbb{R}^d$ (damage, repair capacity, and
their covariates),
$$dX = f(X,a,u)\,dt + \sigma(X,a)\,dW_t,$$
with age $a$ entering the drift and diffusion, and damage shocks as a
point process when needed. A **survival set** $K\subset\mathcal{X}$
collects the states compatible with life; death is the first exit
$\tau_K = \inf\{t: X(t)\notin K\}$. The central object is Aubin's
**viability kernel** $\mathrm{Viab}(K)$: the set of initial states from
which *some* admissible control strategy keeps the trajectory inside $K$
for all times and all admissible disturbances. Three intuitions worth
fixing: states deep inside the kernel recover from any perturbation
(the center of the lane); states near its boundary are one shock away
from a crash; states outside are dead regardless of strategy. In this
language, **aging is the time-evolution of the kernel and of the state's
position within it; death is first passage across a (possibly moving)
boundary.**

Two properties of the kernel matter for everything that follows. It is an
*object*, not a statistic: it exists whether or not anyone measures it.
And it is generically unobservable directly — which is why a measurement
theory (§4) is needed at all.

### 2.2 The local OU reduction

Near a homeostatic fixed point the dynamics linearizes to an
Ornstein–Uhlenbeck form,
$$dX = -\lambda X\,dt + \varepsilon\,dW_t,\qquad
\sigma_x \equiv \varepsilon/\sqrt{2\lambda},$$
with recovery rate $\lambda$ and stationary fluctuation scale $\sigma_x$.
Write $d(t)$ for the gap between the operating point and the boundary,
closing at rate $g$ (however produced — boundary motion, drift of the
mean, or both). The dimensionless groups that organize the theory are
$$u = d/\sigma_x \quad(\text{gap in noise units}), \qquad
\gamma = g/(\lambda\sigma_x)\quad(\text{closure per relaxation time}),$$
with $\delta_\lambda = \dot\lambda/\lambda^2$ when $\lambda$ drifts
(§5b, ladder ④). Every quantitative statement of the paper is a
statement about these groups.

### 2.3 Three channels, and an observational degeneracy

Within the OU reduction, aging can act through exactly three channels:

- **λ channel (recovery loss)**: $\lambda\downarrow$. Signatures:
  recovery time $\tau=1/\lambda\uparrow$, AC1 $\uparrow$
  ($\mathrm{AC1}(\Delta t)=e^{-\lambda\Delta t}$), variance
  $\sigma_x^2\uparrow$. In the AC1×variance plane: the **diagonal**.
- **σ channel (noise growth)**: the noise power $B=\varepsilon^2\uparrow$
  with $\lambda$ fixed. Signatures: variance $\uparrow$, AC1 **flat**,
  $\tau$ unchanged. In the plane: the **horizontal**.
- **boundary channel (threshold motion)**: $d(t)$ shrinks with $\lambda$,
  $B$ fixed. Signatures: **no** fluctuation signature at all — only the
  hazard rate rises. In the plane: the **stationary point**.

The degeneracy that has cost the biomarker literature clarity is now
visible: channels 1 and 2 produce the *same* variance rise and are
indistinguishable in any fluctuation-size reading; they are separated
only by AC1 (equivalently, by direct recovery-time measurement). The
boundary channel is invisible to both — it appears only in mortality
itself. This division of labor (measured, not postulated, in §4.2–§4.4)
is what makes the AC1×variance plane a discriminant plane rather than a
scatter plot, and it is why "slower recovery" is not one phenomenon but
(at least) two, with opposite intervention logics.

### 2.4 Death as flux, and the mortality law

With death as first passage, the hazard rate is the probability flux
across the boundary, and a mortality *law* is whatever that flux's time
course turns out to be. Nothing in the framework assumes Gompertz; the
shape of $h(t)$ is a derived, phase-dependent output (§5, §5b, §6).
The framework's unifying claim is exactly this: **one geometric object
(the kernel) plus one stochastic mechanism (first passage) generates the
full zoo of mortality curves — and each curve shape diagnoses the channel
that produced it.**

### 2.5 Relation to prior work (the difference paragraphs)

*Viability theory (Aubin 1991; Martin 2004; Deffuant & Gilbert 2011;
Mathias 2017).* We import the object unchanged. What viability theory
does not do is measurement: it computes kernels forward from dynamics,
and asks design questions. Our question is inverse — given shadow
statistics (CSD), infer the kernel's geometry (§4) — and terminal —
given the kernel's dynamics, derive the mortality law (§5b). To our
knowledge the inverse direction is unoccupied in the aging context.

*CSD methodology (Scheffer et al. 2009; DIOR geriatrics line).* We
import the indicators and their clinical track record. What this
literature lacks is a geometric referent: CSD warns *that* something
approaches, not *what* does. §4 supplies the referent (kernel boundary)
with its coupling clause, and §4.6 flags a protocol failure mode
(near-critical divergence) that applies to the whole indicator family.

*Karin et al. 2019 (SR model).* They proved that one mechanism
(saturating clearance + rising production, fixed threshold) suffices to
generate CSD and Gompertz mortality analytically, with code and
cross-species fits. Three-point boundary: (i) they are the strong form's
pressure point — mechanism (i) alone *can* do it, which forced our
strong form from "identical" to "simultaneous and coupled" (§4.5);
(ii) they never use kernel language, and the mechanism-(i)-vs-(ii)
distinction is outside their frame; (iii) their model is our test bed —
the 1-D special case whose controlled 2-D extension hosts our
discriminant experiment (§4.3).

*Zhavoronkov et al. 2026 (arXiv:2605.16781, Control Theory of Aging).*
They put viability kernels into aging *intervention design*: kernel
relative to a clinical intervention library, forward direction, explicit
disclaimer against deriving Gompertz from first principles. Point-by-
point: their kernel is intervention-relative (what can this medicine
cabinet control), ours is existence-relative (is survival sustainable at
all); CSD is a footnote in their framework, unconnected to kernel
geometry; our weak form and inverse problem have no counterpart there.
Complementary, not overlapping: forward engineering vs. inverse
measurement.

*Lamiral 2026 (Preprints 202611.0640).* The closest definitional
neighbor: health is *defined* as membership in a stochastic,
finite-horizon viability kernel (their H1), with the reserve-solvency
apparatus built around it. The differences are of object and of
direction: their kernel guards an active system's regulatory solvency
over a chosen horizon, ours is the survival set of a passive
physiological diffusion over the lifespan; theirs is a definition to
be applied, ours is an object to be measured — the inverse problem
(inferring the kernel from CSD shadows, §4) and the terminal problem
(deriving the mortality law, §5b) have no counterpart there.

*Formanowicz & Krawczyk 2020 (PLoS ONE 15:e0239953).* The first
medical viability-kernel application we know: kernels of
[age, intima-media thickness] under statin control, forward-computed
for treatment timing. Same object family, opposite question — they
ask what the kernel *is* under a stated model and intervention, we ask
what the kernel *does* under aging and how to see it without fitting
the model. Their existence strengthens the premise that kernels belong
in medicine; our inverse direction remains unoccupied.

*Dai, Korolev & Gore 2015 (PNAS 112:10056–10061); Chekroun &
Lucarini 2026 (arXiv:2607.11350, recovery-vs-escape diagnostics).*
The closest philosophical precedent: indicators that discriminate
"recovery failure" from "escape failure". Our discriminant plane is its
dynamical-systems realization with an explicit third (boundary) channel;
the debt is acknowledged, the difference is mechanism typing with
quantitative mortality-law output.

*The vitality tradition (Strehler & Mildvan 1960; Anderson 1992; Weitz
& Fraser 2001; Aalen & Gjessing 2001; Steinsaltz & Evans 2004; Li &
Anderson 2009, 2013; Zhu, Zhou & Wang 2026).* This is the closest
prior family, and the debt is substantial: death as first passage of a
stochastic survival-capacity process is their founding move, and
late-life mortality deceleration is known to be generic in Markov
mortality models (Weitz & Fraser 2001; Steinsaltz & Evans 2004 — "a
Markov process would need to be fairly pathological to escape such
behavior"). Three differences mark our territory. (i) *Their process
has no restoring force*: vitality is a Wiener process with drift, so
there is no recovery rate $\lambda$, no resilience, and no object on
which CSD indicators (recovery time, AC1) could be defined. Our two
mechanisms decompose the *dynamics parameters* of a mean-reverting
process ($\lambda$ decays vs. $B$ grows); their intrinsic/extrinsic
partition decomposes *mortality event types* (boundary absorption vs.
challenge shocks). The two decompositions are orthogonal, and only the
first hosts CSD observables. (ii) *Our deceleration claim is
quantitative, not qualitative*: that deceleration occurs is theirs;
the zero-parameter identity $\Gamma^2/|\delta| = 2d_{\rm mid}^2$
(§6, Law 2) — which turns the generic phenomenon into a falsifiable
measurement — is, to our knowledge, new. (iii) *The mixed arm unifies
the conventions*: vitality models walk the state toward a fixed wall;
our $m=0$ arm sweeps the wall across a stationary state; the phase
diagram's $m$-axis interpolates between the two conventions with the
deterministic gap trajectory held fixed (§5, Methods M.1). We also
flag Tarkhov, Menshikov & Fedichev (2017), who showed the
Strehler–Mildvan correlation is a degenerate manifold of the Gompertz
fit — the same degeneracy-aware spirit as our §3, one level up.

*Reliability theory and the Gompertz tradition (Gompertz 1825;
Gavrilov & Gavrilova).* First-passage mortality models are classical.
The increment here: Γ is computed from kernel geometry (§5b) rather than
postulated, and the deceleration channel is isolated and quantified
within this model class (§6, Law 2), complementing the frailty-based
accounts.

### 2.6 Standing terminology

Throughout: *kernel* = viability kernel (never the cell nucleus; never a
statistical margin); *channel* = one of λ / σ / boundary; *mechanism
typing* = the act of locating an aging process on the discriminant
plane; *shadow* = any CSD statistic; *object* = the kernel. Claims and
their evidence status are tracked in the public claims register
(registry link in Methods).

## 3. Human aging is mechanism 1
(NHANES PAM, four cycles, pre-registered blind adjudication).
**Anchor figure**: Fig. 1. **Claims register**: C2 (with the stated weakness),
C9 (new: cross-channel mirror structure).

---

### 3.1 The OU identity is a free tripod

Our empirical anchor is the dynamical-organism-state indicator (DOSI) of
Pyrkov et al. (2021, *Nat. Commun.* 12:2765), whose underlying model is
itself an OU process,
$$dx = -\varepsilon\,x\,dt + f(t),\qquad
\langle f(t)f(t')\rangle = B\,\delta(t-t'),\qquad \sigma^2 = B/\varepsilon .$$
Three observables — recovery rate $\varepsilon$, variance $\sigma^2$, noise
power $B$ — are locked by one identity: any two independent measurements
determine the third. Pyrkov et al. published exactly two independent fits:

- recovery rate $\varepsilon(a)$: approximately linear decline with age,
  extrapolating to zero at $a^\* \approx 110$–170 yr (their Fig. 3A);
- inverse variance $1/\sigma^2(a)$: approximately linear decline,
  extrapolating to zero at 120–150 yr (their Fig. 3C, frailty-excluded).

The two lines extrapolate to zero at the *same* age (overlapping intervals).
Substituting into the identity,
$$B(a) = \varepsilon(a)\,\sigma^2(a)
= \frac{\varepsilon_0(1-a/a^\*)}{c\,(1-a/a^\*)} = \frac{\varepsilon_0}{c}
\approx \mathrm{const}.$$

**Result 1 (mechanism decomposition at the DOSI level).** All age-dependence
in the DOSI dynamics is carried by the recovery rate; the noise power is
age-independent. In the language of §2: human aging, at the level of this
mortality-trained score, is **pure mechanism-1** — the diagonal trajectory
of the discriminant plane, with mechanism 2 (noise growth) silent.

Consistency (order of magnitude only): the same fits imply recovery time
$\tau(a) = \tau_0/(1-a/a^\*)$, compatible with the reported ~2 weeks at 40
to 4–8 weeks beyond 90 for $a^\*$ in 115–135. We claim structure, not
precise numbers (Fig. 1b).

### 3.2 Three registered predictions

The decomposition is only as good as its kill conditions. We registered
three before touching any new data:

- **P-a (cross-channel consistency).** If $B$'s flatness is an organism-level
  property, the activity channel (step-count fluctuations) should also show
  age-flat noise power; any variance rise must come entirely from recovery
  loss.
- **P-b (divergence shape).** $\sigma^2(a)$ must diverge hyperbolically as
  $1/(a^\*-a)$, not exponentially — already supported by the linear
  $1/\sigma^2$ decline.
- **P-c (direct computation).** Given the GEROLONG raw data, compute
  $B(a) = \varepsilon(a)\sigma^2(a)$ per age bin and test flatness
  directly — the final adjudication of Result 1 (data request pending
  with the Fedichev group).

### 3.3 The first registered test rejects P-a as stated — and rejects mechanism 2 as well

We tested P-a on the activity channel with NHANES accelerometry
(2003–04 and 2005–06 hip-worn; 2011–12 and 2013–14 wrist-worn; minute-level
and day-level pipelines; QC: ≥600 reliable minutes/day, ≥3 valid days,
age ≥18; OU adjudication sample n ≈ 2,000 per cycle). The pre-registered
decision rule admitted exactly two outcomes: P-a holds ($B$ flat), or
mechanism 2 has infiltrated the channel ($B$ rising with age). The data
chose a third branch we had not registered:

$$\text{slope of } \log_{10} B \text{ on age} < 0 \quad
\text{in every cycle, every device generation, every metric}$$

(−0.0143/yr, 95%CI [−0.0163, −0.0124], 2005–06 steps; −0.0153, 2005–06
activity counts; −0.0156, 2003–04 counts; −0.00512 [−0.00645, −0.00380],
2011–12 MIMS; −0.00597 [−0.00732, −0.00462], 2013–14 MIMS; the last two
under full pre-registration with blinded adjudication, both verdicts
REPLICATE). $B$ is not flat and not rising — it **collapses** (~18× from
teens to 70s in the 2005–06 step channel). P-a is rejected as stated;
mechanism 2 is rejected in the same stroke. The verdict was recorded
AMBIGUOUS by the letter of the protocol and bidirectional-rejection in
substance; we report both.

### 3.4 The mirror structure: channels have their own phases

The rejection carries the section's most valuable finding. Across the two
channels now measured in humans, the OU parameter trajectories point in
**opposite directions**:

| channel | $\lambda(a)$ | variance(a) | $B(a)$ | reading |
|---|---|---|---|---|
| DOSI (mortality score) | declines | rises | ≈ const | mechanism-1, approaching the danger zone |
| physical activity | rises (+40% direction, magnitude not citable) | collapses 30× | collapses 18× | *over*-stabilization, receding from the danger zone |

The activity channel's fluctuation collapse is model-free (median
day-to-day $|\Delta\log_{10}\text{steps}|$ falls monotonically,
0.289 → 0.127) and survives all robustness checks (short-window bias,
AC1-filter composition, transform artifacts). Read biologically: behavior
rigidifies with age — routine crystallization — while the underlying
physiology destabilizes. In the phase language of §5: **channels of the
same organism can occupy different phases**, and the discriminant plane of
CAND-0013 must be upgraded from species-level to channel × species level.

Result 1 therefore survives with a sharpened scope: $B\approx\mathrm{const}$
is a **channel property of the DOSI score**, not an organism-level
universal. Human aging is mechanism-1 *in the channel that mortality
models read* — which is the channel this paper's mortality laws are
about — while the behavioral channel ages in the opposite direction. The
falsification of P-a is kept in the paper because it is what converts a
clean claim into a structural theory.

### 3.5 Honest boundaries

1. **Population variance ≠ individual noise** (weakest link): the DOSI-side
   variance is cross-sectional; changing frailty composition can inflate it
   without any change in individual noise. Pyrkov et al. exclude the
   frailest subgroup; residual selection cannot be excluded. P-c is the
   designed adjudication.
2. DOSI is a mortality-model log-risk score, not a raw physiological
   variable; mechanism typing happens in score space, and organism-level
   extrapolation needs second-channel corroboration (which §3.3–3.4 began,
   with an unexpected answer).
3. The "same zero point" is interval overlap (110–170 vs 120–150), not
   exact equality; strict constancy of $B$ leans on the centers agreeing.
4. Activity-channel $\lambda$: the rising direction is robust (multiple
   checks), the +40% magnitude is **not citable** (short-window AC1 noise,
   57% filter loss, conservative direction).
5. Cross-sectional data: age gradients mix cohort effects; the largest
   single-decade variance drop (20s→30s, 3.4×) likely mixes the
   youth-to-working-adult lifestyle transition with aging proper.
6. Magnitudes differ across device generations (slopes ≈ −0.015 vs
   ≈ −0.006); the pre-registration explicitly declines to adjudicate
   magnitude — direction only. Recorded, not interpreted.

**Figure 1. Two mechanisms, one reading — and the human verdict.**
(a) Schematic: mechanism 1 (recovery rate λ decays) and mechanism 2
(damage-noise power B grows) produce the same slowing of recovery time
but opposite trajectories of the fluctuation variance relative to
baseline. (b) The DOSI fits of Pyrkov et al. (2021) redrawn (recovery
time ε(a) and inverse variance 1/σ²(a), both extrapolating to zero in
overlapping windows), together with the implied noise power
B(a) = 2λ(a)σ_x²(a) from the OU identity — flat within the fits'
uncertainty. Human aging, at the DOSI level, proceeds through
mechanism 1 alone.

![Figure 1](../../conjectures/assets/CONJ-0003/fig1_two_mechanisms.png)

## 4. The bridge: when does the shadow track the object?
SR discriminant-experiment report v0.1, parameter-sweep & counterexample
report v0.1.
**Anchor figure**: Fig. 2. **Claims register**: C3 (bridge conjecture,
coupling-clause version).

---

### 4.1 "Slower recovery" has two different mathematical causes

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

### 4.2 The weak form, with its coupling clause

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

### 4.3 The discriminant experiment on the SR dynamics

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

### 4.4 Stress tests: 81 confirmations and one scope-cutting counterexample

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

### 4.5 The strong form, precisely stated (and precisely weakened)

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

### 4.6 A measurement-protocol warning

Near criticality, standard CSD estimation breaks in two ways: the
linearization underlying 1/λ recovery-time conversion fails, and common
return-threshold criteria truncate the tail (in Stage 1, theory and
simulation diverge 6× at the oldest ages). CSD measurement protocols in
the near-critical regime — exactly where aging data live — need dedicated
design; we flag this as a methodological caveat for the whole biomarker
literature and record it in Methods.

### 4.7 Honest boundaries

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

## 5. Three phases of senescence
mixed-arm scan), derivation note v0.1 §6 (γ as phase axis).
**Anchor figure**: Fig. 3. **Claims register**: C4 (phase diagram + γ axis),
C7 (species mapping).

---

### 5.1 Is the Gompertz law a necessity or a phase?

Demography's default reading treats the Gompertz law as the shape of
aging itself. The viability-kernel framework says something sharper and
more fragile: the mortality-law shape is a *phase* of the underlying
dynamics, and Gompertz is merely one of its phases. The experiment that
forces this conclusion is a controlled equivalence test. In the SR model,
one and the same deterministic gap-closure trajectory can be produced in
two ways: by letting the damage production rate drift upward (arm B —
Karin-type drift) while the boundary stays fixed, or by holding production
fixed and moving the boundary to mirror the same gap (arm C). If mortality
were a function of the gap trajectory alone, the two arms would die
identically.

They do not. **Arm C produced spike mortality in all 9 configurations**
(width90 as low as ±0 days — the tightened distribution is swept through
by the moving wall, catastrophic death with no Gompertz segment); **arm B
spiked at low noise but produced fittable Gompertz hazards at high noise**,
with fitted Γ *decreasing* as noise power ε grows (0.53 → 0.12 → 0.08
/day across the ε grid) — the direction predicted by the region-A scaling
Γ ∝ 1/σ². The naive drift–boundary equivalence is falsified at the hazard
level: mortality shape depends on the joint state (gap, λ, σ), not on the
gap trajectory alone. Kinematics does not determine demography; dynamics
does.

### 5.2 The mixed-arm scan: one gap trajectory, three phases

To map the phase structure we parametrize the *mechanism mixture*:
the gap closes linearly (closure rate c, horizon ≈1008 days), a fraction m
of the closure is carried by drift (λ(t) degrading, m=1 being the pure
drift arm) and 1−m by boundary motion (m=0: λ constant). By construction
the deterministic gap trajectory is **identical for every m** — only the
recovery-rate trajectory differs. 63 configurations (m: 21 levels × ε: 3
levels), 20,000 trajectories each.

| phase | region | phenotype in silico |
|---|---|---|
| **Spike** | ε≤0.14 (all m); ε=0.28 & m≤0.10 | deaths concentrate, width90 = 34–222 days, widening with m |
| **Gompertz** | ε=0.28 & m≥0.15 (boundary m\* ∈ [0.10, 0.15]) | Γ = 2.2–4.1×10⁻²/day over 210–330-day windows |
| **Low-mortality corner** | m≥0.65–0.85 & ε≤0.14 | <10% deaths in the 3-year window |

Three readings:

1. **Phase is set by the λ trajectory, not the gap trajectory.** Along a
   single gap-closure profile, sweeping m from 0 to 1 crosses all three
   phases. What kills you is how the *dynamics* changes, not how the
   *geometry* shrinks.
2. **Gompertz requires the product of two conditions**: noise *and*
   recovery degradation. Noise alone (m=0) gives the spike; degradation
   alone (small ε) gives the low-mortality corner; only their product
   yields Gompertz. The most famous law in demography is a coincidence of
   two aging mechanisms acting together.
3. **The phase boundaries are sharp enough to be useful.** m\* is pinned
   to [0.10, 0.15] at 0.05 resolution at the reference closure rate;
   the low-mortality corner has a clean λ-collapse-without-noise
   signature (recovery gone, nothing left to push the state out).

### 5.3 The phase axis

The mixed-arm diagram organizes along the dimensionless closure rate of
§5b, γ = g/(λσ_x) — noise-units of boundary advance per relaxation time.
The two limits are the two mortality regimes: γ≪1, the hazard tracks the
quasi-static equilibrium and deaths spread across a Gompertz window
(§6 Law 2 territory); γ≳1, the distribution is frozen until the wall
sweeps through, spike width ≈ 3σ_x/c (§6 Law 1 territory). The spike-law
scaling and the Gompertz identity are therefore not two results but the
two ends of one axis (Fig. 3). This reading is corroborated independently
by the Π reverse-solve (the discriminating combination Π4 ∝ 1/γ² scores
highest among candidates), and it makes the phase criterion a target for
the analytic program rather than a post-hoc label (open: the full
criterion surface m\*(ε, c) and its closed form).

### 5.4 The three phases are already named in biology

The phase diagram's three regions map onto the three best-documented
mortality phenotypes across the tree of life (Jones et al. 2014 recorded
the diversity; we supply the dynamical reading):

- **Gompertz phase → mammals** (humans included): joint noise-and-decline,
  exponential hazard with late-life deceleration (§6 Law 2 makes the
  deceleration mandatory, not incidental);
- **Spike phase → seabirds and other "maintenance–crash" species**
  (Ricklefs & Scheuerlein 2001; Jones et al. 2014): physiological
  maintenance until a fast collapse, whose window §6 Law 1 renders
  computable (W ≈ 3σ_x/c);
- **Low-mortality corner → negligible-senescence phenotypes** (naked
  mole-rat and relatives): recovery degradation without the noise to
  exploit it — death rates stay low not because repair is perfect but
  because the noise lever is missing.

The mapping is currently qualitative-plus-order-of-magnitude; the
quantitative program — typing each species' (λ(t), σ(t), boundary(t))
from longitudinal data and *predicting* its curve shape — is registered
as CAND-0013 in the project's stone registry, with the discriminant
plane of §3 as its workbench. We flag the honest gap: biologging-grade
longitudinal physiology for non-model species is the bottleneck, not
the theory.

### 5.5 Honest boundaries

1. The low-mortality corner is a **window statement** (<10% mortality in
   3 years), not an immortality proof; longer horizons may reclassify it.
2. m\* is resolved to 0.05 at a single closure rate; the full boundary
   surface m\*(ε, c) is unmeasured.
3. Phase classification uses a working definition (fit window ≥200 days
   and Γ>10⁻⁵); sensitivity analysis on the classifier is pending.
4. All simulations live in the 1-D OU/SR localization; multi-dimensional
   kernel geometry can shift phase boundaries (the coupling clause of §4
   governs when the 1-D reading transfers).
5. The species mapping cites documented phenotypes; individual species
   placements are hypotheses until channel-resolved data arrive (CAND-0013).

**Figure 3. The phase diagram of senescence.**
Mixed-arm scan (63 configurations: 21 mixing levels m × 3 noise levels
ε): Gompertz, catastrophic-spike, and negligible-senescence phases in
the (m, ε) plane, with the critical line m*(ε). The first axis of the
diagram is the dimensionless closure rate γ = g/(λσ_x) (concept bar,
right). Species phenotypes map morphologically onto the phases:
mammals (Gompertz), seabirds ("maintenance–crash", spike), and
negligible-senescence species such as the naked mole-rat. Manifest:
sr_mixed.json.

![Figure 3](../../conjectures/assets/CONJ-0003/fig3_phase_diagram.png)

## 5b. The strong form: the Γ map
**Notation**: consistent with §2 (framework). All numerical claims carry
(object, domain, source) per project discipline; MC = Monte Carlo.

---

## 5b.1 From geometry to demography: the question

Section 5a established when the shadow (CSD indicators) tracks the object
(viability-kernel shrinkage). We now ask the quantitative follow-up: given a
shrinking kernel, **which mortality law comes out?** Concretely, we derive the
death-time distribution of a locally Ornstein–Uhlenbeck (OU) physiological
state absorbed at a boundary that closes at constant rate, and show that its
shape — Gompertz slope $\Gamma$, late-life deceleration $\delta$, or spike
width — is governed by two dimensionless groups alone. The deliverable is an
explicit algorithm, the **Γ map**, that takes kernel parameters $(u_0, \gamma,
\delta_\lambda)$ as input and returns the mortality-law shape with a known
error budget. The map is assembled from five layers ("ladders"), three of
which are exact or asymptotically controlled, and its regime boundaries are
measured, not assumed.

## 5b.2 Setup and dimensionless groups

Within a relaxation neighborhood of a homeostatic fixed point, the state
obeys
$$dX = -\lambda X\,dt + \varepsilon\,dW_t, \qquad \sigma_x \equiv \varepsilon/\sqrt{2\lambda},$$
with death as first passage across a boundary whose distance to the fixed
point closes linearly, $d(t) = d_0 - g\,t$. Nondimensionalizing distance by
the noise floor and time by the relaxation rate, $u = d/\sigma_x$,
$\tau = \lambda t$, yields standard OU $dY = -Y\,d\tau + \sqrt{2}\,dW_\tau$
absorbed at $u(\tau) = u_0 - \gamma\tau$, with

$$u_0 = d_0/\sigma_x, \qquad \gamma = \frac{g}{\lambda\sigma_x}.$$

$\gamma$ counts how many noise-units the wall advances per relaxation time;
it is the phase diagram's first axis (§5, Fig. 3). A third group,
$\delta_\lambda = \dot\lambda/\lambda^2$, controls time-varying recovery
(ladder ④).

## 5b.3 Ladder ① — the quasi-static layer (slow walls, $\gamma \ll 1$)

**Lemma 1 (quasi-static hazard).** For $u \gg 1$ and $\gamma \ll 1$ the
instantaneous hazard is the Kramers/OU first-passage asymptotic
$$h(u) \approx \frac{\lambda u}{\sqrt{\pi}}\, e^{-u^2/2}.$$
*Derivation.* The standard-OU MFPT has the exact integral form
$E_0[T_u] = \sqrt{\pi/2}\int_0^u e^{s^2/2}\bigl(1+\operatorname{erf}(s/\sqrt2)\bigr)\,ds
\sim (\sqrt{\pi}/u)e^{u^2/2}$; taking $h = 1/T$ (valid at $u\gg1$) and
restoring dimensions gives the claim. Quasi-static legitimacy: the wall moves
$\gamma\sigma_x \ll \sigma_x$ per relaxation time, so first-passage statistics
track the instantaneous equilibrium. ∎

**Corollary 1 (local Gompertz slope).** Along $d(t)=d_0-gt$,
$$\boxed{\ \Gamma(t) \equiv \frac{d\log h}{dt} = \frac{g}{\sigma_x}\Bigl(u - \frac1u\Bigr)\ }$$
reducing at large $u$ to $\Gamma \approx 2\lambda d g/\sigma^2$ — the scaling
found empirically in the Γ sweep (ratio median 0.86). The $1/u$ correction is
the curvature carried by the *power-law prefactor* of $\log h$ — exactly the
term naive derivations drop.

**Corollary 2 (deceleration theorem).** Differentiating again,
$$\delta(t) \equiv \tfrac12\frac{d^2\log h}{dt^2}
= -\frac{g^2}{2\sigma_x^2}\Bigl(1+\frac{1}{u^2}\Bigr) < 0 \quad\text{always.}$$
Within quasi-static OU geometry, **late-life mortality deceleration is a
geometric necessity**, requiring no frailty heterogeneity. (Honesty clause:
the framework assumes homogeneous individuals; observed deceleration is
likely a mixture of this mechanism and frailty.)

**Corollary 3 (the repaired consistency identity).** Eliminating $g$,
$$\frac{\Gamma^2}{|\delta|} = 2\sigma_x^2\,\frac{(u^2-1)^2}{u^2+1}
\;\xrightarrow{u\gg1}\; 2\,d_{\mathrm{mid}}^2 .$$
The naive identity $\Gamma^2/|\delta| = 4d_0^2$ — which our own simulation
data falsified — errs in three places: the factor (4 should be 2), the
evaluation point ($d_0$ should be an effective mid-window gap
$d_{\mathrm{mid}}$), and a finite-$u$ factor that was dropped. A prediction
killed by data and repaired by theorem: the first complete loop of our
"numerics first → falsify → repair" workflow.

**Validation** (sr_derivation_check; 40 configurations, zero free
parameters): solving Corollary 1 backward for $d_{\mathrm{mid}}$ and
predicting $\delta$ independently gives median
$|\log_{10}(\delta_{\rm meas}/\delta_{\rm pred})| = 0.07$ (≈17%); the
recovered $d_{\mathrm{mid}}/d_0$ has median 0.954, IQR [0.86, 1.04]. All 11
configurations with $\delta_{\rm meas}>0$ sit in $u_0\in[1.0,1.6]$ — the deep
non-asymptotic corner where the lemma declares its own failure. The theory
predicts its domain boundary.

## 5b.4 Ladder ② — the Doob–Daniels layer (exact transformation, fast walls)

The OU-plus-linear-wall problem maps **exactly** onto Brownian motion against
a curved wall: with $X = e^{\tau}Y$, $s = e^{2\tau}-1$, $X(s)$ is standard BM
absorbed at
$$\beta(s) = \sqrt{1+s}\,\Bigl[u_0 - \tfrac{\gamma}{2}\ln(1+s)\Bigr],
\qquad \beta''(s) < 0 \ \ \forall\,\gamma \ge 0 .$$
Mean reversion is completely encoded as wall curvature — no approximation.
This places the problem on the standard stage of Daniels' tangent/series
approximation for curved boundaries (Daniels 1996; Lo & Hui 2006).

**Cloud-sweep limit (provable end).** As $\gamma \to \infty$ the death
density converges pointwise to $g(\tau) \to \gamma\,\varphi(u_0-\gamma\tau)$:
the initial position cloud is swept through verbatim. Corollary (anchor for
spike widths):
$$Z_\infty = \mathrm{width90}(\text{standard Gaussian}) = 2\Phi^{-1}(0.95) = 3.2897,$$
zero free parameters.

**Daniels curvature correction.** The first dropped term in Daniels' second
approximation carries a Mills-ratio factor $\approx -1/(4u^2)$; at typical
working points $u^\* \approx 2$–3 this is 1–4%. This *explains* — a
posteriori — why the naive quasi-static layer of ladder ① is accurate to
17%: the higher-order terms are intrinsically small in this parameter
region, not by luck.

**Validation** (sr_daniels_check on 24 spike-width configurations,
$\gamma\in[0.29,4.52]$): $Z$ rises monotonically with $\gamma$ as predicted
(slow-wall mean $2.974\pm0.093$ → fast-wall $3.259\pm0.079$); the fast-wall
mean is consistent with the 3.2897 anchor (within $0.4\sigma$); a fit
constrained to the anchor gives $A = 0.217\pm0.022$, $p = 0.56\pm0.14$
(rms 0.097). We record honestly that the anchor cannot be *independently*
identified from the current $\gamma$ range (free fit hits its boundary):
claim level = direction confirmed, anchor compatible.

## 5b.5 Ladder ③ — the small-gap inverse-Gaussian layer (an exact island)

At the spike center $u_0 \to O(1)$ the Daniels large-$u$ asymptotics fails.
Here the problem *re-formulates exactly*: for $\tau^\* \equiv u_0/\gamma \ll
1$ (first passage much faster than one relaxation time), the OU drift is
negligible within the passage window, $Y(\tau)\approx\sqrt2 W(\tau)$, and the
problem becomes drift-BM first passage to a fixed level — with the closed
**Bachelier–Lévy inverse-Gaussian** solution
$$g(\tau) = \frac{u_0}{\sqrt{4\pi\tau^3}}\,
\exp\!\Bigl(-\frac{(u_0-\gamma\tau)^2}{4\tau}\Bigr),
\qquad \mathrm{IG}\bigl(\mu = u_0/\gamma,\ \lambda_{\rm ig} = u_0^2/2\bigr).$$
This is the only layer needing *no* asymptotic expansion — not a limit of an
approximation but an exact reincarnation of the problem in the small-gap
corner.

**Validation** (sr_smallgap_check; 16 $(u_0,\gamma)$ combinations,
$N=30{,}000$ each): at $\tau^\*=0.05$ the width bias is $+1.0\%$ (inside MC
noise); over the perturbative band $\tau^\*\le 0.3$ the bias is
$k\,\tau^\*$ with $k = -0.653\pm0.04$ (through-origin fit, rms 0.043,
sign always negative); beyond $\tau^\* \approx 0.3$ the bias explodes
($-33\% \to -384\%$) under **single-variable control by $\tau^\*$** —
independent of how $u_0$ and $\gamma$ individually vary. The failure mode is
not a growing correction but a *regime change*: the quasi-static/depletion
mechanism takes over. Practical bounds: 5% accuracy needs $\tau^\*\lesssim
0.1$; 20% needs $\tau^\*\lesssim 0.3$.

## 5b.6 Ladder ④ — the adiabatic (WKB) layer: time-varying $\lambda$

Real aging trajectories have drifting recovery rate (the DOSI channel,
§3). Write the physical-time OU with $\lambda(t)$ and define the
**operational time** $\tau(t) = \int_0^t \lambda(s)\,ds$. An Itô
calculation gives
$$dY = -Y\bigl(1 - \delta_\lambda/2\bigr)\,d\tau + \sqrt2\,dW_\tau,
\qquad \delta_\lambda \equiv \dot\lambda/\lambda^2,$$
with wall equation $\frac{du}{d\tau} = -\gamma(t) + u\,\delta_\lambda/2$.

**Reduction theorem.** Under adiabaticity $|\delta_\lambda| \ll 1$, the
time-varying first-passage problem is equivalent to constant-rate OU in
operational time against a slowly varying wall; ladders ①–③ apply
pointwise. The discarded terms — a drift correction $-Y\delta_\lambda/2$
and an apparent wall recession $+u\delta_\lambda/2$ — encode, at first
order, the full effect of changing repair bandwidth.

**Validation** (sr_wkb_check; $N=20{,}000$/configuration): sinusoidal
modulation $\lambda = 1 + 0.3\sin\omega t$ (first-order cancellation across
the passage window, a favorable case, declared as such): all biases
$\le 1.8\%$; monotone ramp (worst case): width bias $= 0.20\,\delta_\lambda$,
median bias within noise throughout. Practical bound: $|\delta_\lambda|
\lesssim 0.2$ gives ≤3–4% width accuracy at zeroth order. Translating to
human channels: T2's measured gradients give $\delta_\lambda \sim 0.1$–0.2 —
**human aging sits at the inner edge of the adiabatic domain; the operational
-time substitution is the only transformation needed before applying
ladders ①–③ to real data.**

## 5b.7 Ladder ⑤ — the regime map and its boundary law

The three layers partition the $(u_0,\gamma)$ plane. We mapped it directly
(sr_regimemap: 10×10 grid, $N=20{,}000$/cell; each cell assigned to the
closed-form reference with the smaller error). Nine measured boundary points
fit the **boundary law**
$$\tau^\*_{\rm cross} = 0.329 + \frac{0.790}{u_0} \qquad (\mathrm{rms}=0.045),$$
whose large-$u_0$ asymptote $\tau^\*_{\rm cross}\to 0.33$ independently
corroborates ladder ③'s perturbative edge ($\tau^\*\approx0.3$): the IG
layer begins losing to the cloud image exactly where its own error budget
says it must. Two independent criteria, one number.

At the 20% accuracy line the plane divides into: inverse-Gaussian territory
(26/100 cells, $\tau^\* \lesssim 0.34$), cloud-sweep territory (20/100,
$u_0\ge3$ and $\gamma\ge1.4$), and an **intermediate band covering 54/100
cells where neither closed end-point formula reaches 20%**. This is the
map's most important negative finding: the intermediate band — where most
biological parameter estimates live (see below) — requires the Daniels
series numerically tabulated, and cannot be bypassed by either closed form.

**The Γ map, assembled** (Fig. 2): input $(u_0, \gamma, \delta_\lambda)$ →
operational-time substitution (④) → layer selection by the boundary law
(⑤) → death-time distribution and width/slope from the appropriate layer
(①②③). Every layer carries a measured error budget and a stated domain.

## 5b.8 Back-translation to biology

For the SR model's spike-region parameters ($\sigma_x \approx 0.13$–0.72,
$c \approx 0.016$–0.044/day, $\lambda \approx 0.076$–0.108/day):
$\gamma\in[0.3,4.5]$, residual gap at death $u_0 \sim O(1\text{–}3)$, hence
$\tau^\*\in[0.2,10]$ — **most death events land in the intermediate band or
the quasi-static layer**, which is precisely why the 17% quasi-static
accuracy (①) and the $Z$ drift $2.94\to3.43$ (②) coexist in the same
dataset. The IG island governs the extreme corner of very fast closure or
very weak noise — biologically, death by abrupt collapse of repair
bandwidth. The width law $W \approx 3\,\sigma_x/c$ of §6a is the ①+②
interpolation across this band; its constant $Z\approx3.06$ sits between the
slow-wall value 2.97 and the cloud-sweep anchor 3.29, as the layered picture
demands.

## 5b.9 Honest boundaries

1. The intermediate band (54/100 cells) currently has no closed form; a
   tabulated Daniels layer is post-submission v2 engineering. Biological
   parameters partially fall in this band — stated, not hidden.
2. The boundary law is fitted to nine points at grid resolution
   $\Delta\gamma\approx0.5$–1; boundary positions carry ±half-cell
   uncertainty.
3. The lower-left corner ($u_0<2$ *and* $\tau^\*>0.34$) has no tool at all.
4. $k=-0.653$ rests on six points in $\tau^\*\le0.3$; the $\tau^\*$–
   $\delta_\lambda$ cross-term (small gap *plus* drifting $\lambda$) is
   untested — errors of layers ③ and ④ may not add.
5. All derivations live in the 1-D OU localization; nonlinear terms of the
   full SR dynamics enter only through $\lambda$ near the fixed point.
6. The ramp-test $\delta_{\rm eff}$ is estimated at the passage-window
   midpoint — an engineering convention, not a strict definition.

## 6. Two quantitative laws
sr_derivation_check (40-pt zero-parameter validation), derivation notes v0.1–v0.5.
**Anchor figure**: Fig. 4. **Claims register**: C5 (Law 1), C6 (Law 2).

---

### 6.1 From phases to numbers

Section 5 established that mortality-law shape is a *phase* property, not a
necessity; §5b assembled the Γ map that computes shape from kernel
parameters. This section reports the two quantitative laws that give the
phase diagram its predictive content — one per principal phase — together
with their validation and their failure/repair history. Law 1 governs the
spike phase (the crash window has a computable width); Law 2 governs the
Gompertz phase (the log-hazard slope and curvature obey a rigid identity,
and late-life deceleration is forced by geometry alone).

### 6.2 Law 1 — the crash-window width law

**Statement.** In the spike phase (constant-rate boundary closure
$B(t) = d_0 - ct$, constant $\lambda$), the death-time distribution
concentrates in a window whose width obeys

$$\mathrm{width90} \;\approx\; K\,\frac{\sigma_x}{c},
\qquad K = 3.06\;(\mathrm{CV} = 4.5\%),$$

with $\sigma_x = \varepsilon/\sqrt{2\lambda}$ the stationary fluctuation
scale. The *scaling* $W \propto \sigma_x/c$ is the universal content; the
constant $K$ is width90-convention-dependent (width50 carries a different
constant — declared, not hidden).

**Protocol** (sr_spikewidth): pure boundary arm, 24 configurations
($\varepsilon$: 6 levels × $c$: 4 levels), 20,000 trajectories each;
$\lambda = 0.0758$/day throughout. The grid spans width90 over a 13.5×
range (10–135 days), $\sigma_x$ over 5.6×, $c$ over 2.75×.

**Results.** 24/24 configurations valid. The reduced width
$Z \equiv \mathrm{width90}\cdot c/\sigma_x$ has median 3.06,
IQR [3.00, 3.18], CV = 4.5%. A small systematic drift is visible and
*interpreted*, not smoothed over: $Z$ rises from 2.94 at
$c/(\lambda\sigma_x)=0.3$ to 3.19 at $c/(\lambda\sigma_x)=4.4$ — the
slow-wall depletion correction and the fast-wall cloud-sweep limit of §5b
ladder ②, whose zero-parameter anchor is $Z_\infty = 2\Phi^{-1}(0.95) =
3.2897$. The measured drift brackets the anchor exactly where the layered
theory says it should (Fig. 4a).

**Biological content.** The seabird "maintenance–crash" phenotype acquires
a computable crash window: given a species' fluctuation scale $\sigma_x$
and closure rate $c$, the law predicts how fast the end comes — and
predicts that *quieter* physiology (smaller $\sigma_x$) paradoxically means
a *sharper* crash. This is prediction P1 of §7.

**Honest boundaries.** Uniform-speed boundaries only (accelerating closure
untested); constant $\lambda$ (the adiabatic correction of §5b ladder ④
applies at $|\delta_\lambda|\lesssim0.2$); novelty due diligence on the
constant-3 width law in the moving-boundary literature is a
pre-submission gate — if precedent exists, the claim downgrades to
"independent rediscovery + phase-diagram embedding".

### 6.3 Law 2 — the Gompertz identity and the deceleration theorem

**Statement** (derived in §5b ladder ①; restated as the result). In the
Gompertz phase (quasi-static regime, $\gamma \ll 1$):

$$\Gamma(t) = \frac{g}{\sigma_x}\Bigl(u - \frac1u\Bigr), \qquad
\delta(t) \equiv \tfrac12\frac{d^2\log h}{dt^2}
= -\frac{g^2}{2\sigma_x^2}\Bigl(1+\frac1{u^2}\Bigr) < 0 \ \ \text{always},$$

$$\frac{\Gamma^2}{|\delta|} = 2\sigma_x^2\,\frac{(u^2-1)^2}{u^2+1}
\;\xrightarrow{u\gg1}\; 2\,d_{\mathrm{mid}}^2 .$$

Two contents, in order of importance: (i) late-life mortality
deceleration is mandatory in this class — no frailty heterogeneity
required (that deceleration is generic in Markov mortality models is
known since Weitz & Fraser 2001 and Steinsaltz & Evans 2004; what is
added here is an explicit moving-boundary instance with its sign
pinned analytically); (ii) slope and curvature are locked by a
zero-free-parameter identity, with the effective evaluation depth
$d_{\mathrm{mid}}$ replacing the naive initial gap $d_0$ — the
quantitative, falsifiable form of the deceleration statement.

**The falsification record (kept in the paper on purpose).** Our first
numerical sweep (sr_gamma_scan, 48 points) measured
$\Gamma^2/|\delta| \approx 18$ against the naive prediction
$4d_0^2 = 400$ — a 20-fold miss that **falsified the naive identity as
stated**. The same sweep localized the cause (a $\log d(t)$ prefactor
term carrying its own negative curvature) and nominated the repaired
scaling form $\Gamma \propto \lambda d_0 g/\sigma^2$ with a measured
prefactor $0.86$. The derivation then explained the miss in three places
(factor 4→2, $d_0$→$d_{\mathrm{mid}}$, the finite-$u$ factor) and
accounted for the prefactor: with $d_{\mathrm{mid}}/d_0 \approx 0.95$ and
$(1-1/u^2)\approx0.9$ at the working point, $0.95\times0.9\approx0.86$.
Numerics first → falsify → repair by theorem: we report the loop, not
just the endpoint, because the workflow is half the paper's point.

**Validation** (sr_derivation_check; 40 valid configurations, **zero free
parameters**): $d_{\mathrm{mid}}$ is solved backward from the measured
$\Gamma$ (positive root of Corollary 1), $\delta$ is then *predicted* and
compared to the independently fitted $\delta$:

- magnitude agreement: median $|\log_{10}(\delta_{\rm meas}/\delta_{\rm
  pred})| = 0.07$ dex (≈17%);
- tightness of the effective depth: $d_{\mathrm{mid}}/d_0$ median 0.954,
  IQR [0.86, 1.04];
- self-declared failure boundary: all 11 configurations with
  $\delta_{\rm meas}>0$ sit in $u_0\in[1.0,1.6]$ — the deep non-asymptotic
  corner where the Kramers asymptotic and quasi-static assumption fail
  simultaneously. The theory predicts where it breaks (Fig. 4b).

**Circularity clause (declared).** Because $d_{\mathrm{mid}}$ is solved
from measured $\Gamma$, the $\Gamma$-side is not an independent check;
the independent content of the validation is the $\delta$ magnitude
agreement and the tightness of $d_{\mathrm{mid}}/d_0$.

**Honest boundaries.** 1-D OU localization throughout; binning and fitting
-window sensitivity not fully scanned (window $S\in[5\%,90\%]$, 20-day
bins); the 8 collapsed configurations (high $\sigma$, high $g$) were
correctly skipped as non-Gompertz, and their hazard shape is the spike
regime's business, not this law's; observed biological deceleration is
likely a *mixture* of this geometric mechanism and frailty — the theorem
establishes the geometric channel exists and is mandatory here, not that
it is the only one.

### 6.4 The two laws as one picture

The two laws are the same geometry read at two ends of the $\gamma$ axis
(Fig. 3): slow closure ($\gamma\ll1$) lets the hazard track equilibrium —
death spreads over a Gompertz window with mandatory deceleration (Law 2);
fast closure freezes the distribution until the wall sweeps through — death
concentrates in a window of width $\approx3\sigma_x/c$ (Law 1). The
dimensionless closure rate $\gamma = g/(\lambda\sigma_x)$ is thus both the
phase criterion and the interpolation parameter between the two laws;
the measured $Z$ drift 2.94→3.19 is Law 1's own trajectory along that
interpolation, bracketed by the §5b anchors 2.97 (depletion) and 3.29
(cloud sweep). One geometry, two laws, zero free parameters in either.

**Figure 4. Two quantitative laws.**
(a) Law 1 (crash-window scaling): width90·c versus σ_x for the 24
spike-width configurations, collapsing onto the anchor line
Z = width90·c/σ_x = 3.06 (IQR [3.00, 3.18], CV = 4.5%, over a 13.5×
width range). (b) Law 2 (curvature identity): measured deceleration
δ versus the zero-parameter prediction from the Γ map, 40
configurations; points hug the diagonal (median |log₁₀ ratio| = 0.07
dex ≈ 17%), with the falsified naive identity (d_mid → d_0) shown for
reference. Manifests: sr_spikewidth.json, sr_derivation_check.json.

![Figure 4](../../conjectures/assets/CONJ-0003/fig4_two_laws.png)

## 7. Predictions and how to kill them
**Claims register**: P1 (E4 signature), P-a/P-c status, E3 knob signature.

---

A theory that unifies two literatures earns its keep only by exporting
predictions the second literature did not expect. We register three
predictions here, each with an explicit kill condition, a named dataset or
organism, and a cost class — and we report one of them as **already
adjudicated, against our own earlier claim** (§3.3). Registration protocol
throughout: predictions and decision rules are time-stamped and committed
before the corresponding data are touched.

### 7.1 Prediction 1 — the noise dose-response (E4): doubling σ quarters Γ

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

### 7.2 Prediction 2 — the direct computation of B(a) (P-c, GEROLONG)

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

### 7.3 Prediction 3 — the intervention-knob signature (E3)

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

### 7.4 The wider slate (registered, one paragraph)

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

### 7.5 The registration discipline

Every prediction above carries: a decision rule fixed before data access,
a rules-hash pinning preprocessing and thresholds, public code and data,
and a pre-committed kill condition. Predictions are the theory's stones:
registering them costs us the right to move the goalposts later — which
is exactly what makes them worth anything to the reader.

## 8. Discussion
---

### 8.1 Is senescence a necessity or a phase?

The oldest theoretical question in this field is whether aging is
written into the physics of complex self-repairing systems or is a
contingent, evolvable property. The phase diagram of §5 reframes the
question and, we believe, dissolves part of it. In this class of
models, mortality-law shape is not a fixed consequence of stochastic
dynamics under damage; it is a **phase** — a qualitative regime selected
by the dimensionless closure rate $\gamma = g/(\lambda\sigma_x)$ and
the drift parameters. The same equations, with biologically plausible
parameter movements, produce exponential senescence, a maintenance
plateau terminated by a crash, or a hazard curve that never measurably
rises. Senescence, in other words, is neither universally necessary nor
freely avoidable: it is a property an organism can be *displaced
across*, by evolution or by intervention, because the boundary between
phases is a smooth locus in parameter space, not a wall.

This reframing converts a metaphysical question into an engineering
one. The naked mole-rat is not a miracle exempt from the mathematics of
first passage; on our reading it is an organism whose parameters sit on
the far side of the negligible-senescence boundary. The seabird
maintenance-crash profile is not a different theory; it is the spike
phase. If the framework is right, the comparative biology of aging is
the cartography of a phase diagram — and the interesting empirical
question is not "why do we age?" but "where exactly are we, and how far
is the nearest boundary?" The T2 re-analysis (§3) gives an unsettlingly
specific answer for humans: deep in the Gompertz phase, mechanism 1
only, with the kernel's closure driven by decaying recovery rate.

### 8.2 Intervention asymmetry

The phase picture has one intervention consequence sharp enough to be
uncomfortable. Because the two mechanisms enter the mortality law
asymmetrically, the standard intuition "reduce damage and you reduce
mortality" can fail inside the Gompertz phase. Prediction E3 (§7)
states it precisely: lowering the damage-noise power $\sigma$ raises
the baseline hazard slightly — a quieter system random-walks into a
moving boundary it would otherwise have been reflected from — while
steepening the Gompertz slope $\Gamma$. Raising $\lambda$, by contrast,
moves the organism away from the boundary on both counts. If this
asymmetry survives empirical test, a nontrivial fraction of
geroprotector screening, which optimizes damage reduction, may be
optimizing the wrong knob — or rather, a knob whose sign depends on
which side of the phase boundary the patient sits. We flag this as a
prediction, not a recommendation: E3 is exactly the kind of
counterintuitive consequence a theory should be forced to register
before anyone acts on it.

### 8.3 Limitations

The paper's limitations are architectural, not incidental.

1. **Dimensionality.** Everything past §3 is proved or simulated in one
   dimension. The kernel concept is dimension-free, but the phase
   diagram, both laws, and the Γ map inherit the 1-D reduction; whether
   the phase structure survives realistic state-space dimension is an
   open mathematical question (the ladder of §5b marks the rungs).
2. **The DOSI verdict is at indicator level.** Our mechanism-1
   conclusion for humans is forced by the published fits of one
   indicator on one cohort; population variance is not individual
   noise, and the P-c test (longitudinal blood, GEROLONG) that would
   close the gap is registered but not yet executed.
3. **Coupling, observed not proved.** The bridge conjecture's coupling
   clause is confirmed in a toy with one counterexample mapped; a
   general theorem is lacking.
4. **Novelty audit coverage.** Our priority audits (2026-12-13 report,
   registry) found the qualitative deceleration anticipated by
   Weitz & Fraser (2001) and Steinsaltz & Evans (2004) — reflected in
   our claims — and no precedent for the two quantitative laws; but the
   search did not systematically cover the Russian-school
   moving-boundary literature, and all novelty statements carry
   "to our knowledge" for that reason.
5. **Species mapping is qualitative.** The mammalian/seabird/mole-rat
   correspondence is morphological, supported by literature hazard
   curves, not by fitted parameters per species.

### 8.4 What would change our minds

The theory is constructed to be killable, and §7 registers the weapons:
a noise-dose experiment in which doubling $\sigma$ fails to quarter
$\Gamma$ kills the strong form; a GEROLONG-style longitudinal
re-analysis finding an age-growing noise power kills the human
mechanism-1 verdict and demotes the paper to a theory of two possible
agings; a biologging dataset whose recovery statistics fail the bridge
coupling clause outside its stated regime shrinks the conjecture. We
have tried to make each kill cheap for the killer. If the framework
deserves to survive, it will survive these; if it does not, the field
gets a clean negative result and three reusable datasets either way.

### 8.5 Outlook

Two extensions matter most. Mathematically, the closure of the Γ map —
the fifth rung of the ladder, boundary-curve refinement in the small-gap
regime — would promote the phase diagram from numerics with asymptotic
support to a theorem. Empirically, the framework's value scales with
the number of channels it can decompose: activity counts, blood
panels, and continuous biologging each admit the same
variance-versus-recovery test, and each verdict sharpens the phase
coordinates of *Homo sapiens*. The long game is a measured point in
the phase diagram for our species, with an error bar, and a ranked list
of knobs that move it.

## Methods
---

### M.1 Simulation models

Two model classes are used, distinguished by role. The **phase-diagram
and spike-width simulations** (§5, §6a) use the one-dimensional
damage-accumulation model with saturating removal,
$$dx = \Bigl(n_a(t) - \beta\,\frac{x}{\kappa + x}\Bigr)dt
+ \varepsilon\,dW_t,\qquad \beta = 0.27,\ \kappa = 1.1,$$
absorbed at a viability boundary whose position closes linearly in
time. The Ornstein–Uhlenbeck form of §2 is the local linearization of
this model about its deterministic trajectory $\bar x(t)$, with
recovery rate $\lambda(t) = \beta\kappa/(\kappa+\bar x(t))^2$ and
$\sigma_x = \varepsilon/\sqrt{2\lambda}$; the reference value
$\lambda = 0.0758$/day (at $\bar x(0)$) matches the DOSI recovery-time
scale of §3. Mechanism arms are implemented as prescribed allocations
of a fixed deterministic gap-closure trajectory,
$\mathrm{gap}(t) = \mathrm{gap}_0 - ct$ ($c = 0.016$/day,
$t^\* \approx 1008$ days): the mixed parameter $m$ assigns a fraction
$m$ of the closure to drift motion (with $n_a(t)$ back-solved from the
target trajectory) and $1-m$ to boundary motion, so that the
deterministic gap trajectory is identical across $m$ while $\lambda(t)$
ranges from constant ($m=0$, pure boundary arm) to
$\lambda \to 9.6\times10^{-4}$/day ($m=1$, pure drift arm).
Dimensionless conclusions are stated in $u = d/\sigma_x$ and
$\gamma = g/(\lambda\sigma_x)$. An earlier design (v0.1) anchoring the
boundary to the diverging mean path was found to distort the phase
diagram and was discarded; the design history is recorded in the run
manifest (`sr_mixed`). The **Γ-map validation runs** (§5b, §6b;
`sr_gamma_scan`, `sr_derivation_check`) use the linearized model
itself — a pure OU process at fixed $\lambda$ absorbed at a linearly
moving boundary — which is exactly the object of the asymptotic
program and therefore the correct testbed for it.

### M.2 Monte Carlo protocol

Trajectories are integrated by Euler–Maruyama with fixed step
$\Delta t = 1$ day over a horizon of $T = 3\times365$ days; absorption
is recorded at step resolution (inter-step crossing probability is
$O(\Delta t^{3/2})$ and negligible at the reported widths). Each
configuration runs $N = 2\times10^4$ independent trajectories
(run manifests: `sr_mixed`, `sr_spikewidth`), with censoring below
0.1% at the horizon. Random seeds are fixed per script and archived
with the run manifests (`sr_*.json`), so every figure in the paper
regenerates from the manifest alone.

### M.3 Sweeps and quality control

Four families of runs underlie the results: (i) unification arm
(sr_unification, 9 configurations × 2 arms) establishing that single
mechanisms reproduce neither mixed-arm morphology; (ii) the phase scan
(sr_mixed, 63 configurations: 21 $m$ levels × 3 $\varepsilon$ levels);
(iii) the spike-width grid (sr_spikewidth, 24 configurations spanning
width90 over a 13.5× range); (iv) the Γ-map validation set
(sr_gamma_scan / sr_derivation_check, 40 configurations, zero free
parameters). Quality control is minimal and pre-specified: a Γ/δ run is
accepted only if at least 2000 deaths are observed and the fit window
retains at least 6 valid bins (M.4); the 40 reported configurations
are those passing, with the rejected runs logged in the manifests.

### M.4 Estimators

AC1 is estimated per trajectory as the lag-1 autocorrelation of the
observed state series at fixed age, then averaged over trajectories
(`sr_kernel`, `sr_sweep`); Spearman correlations pair kernel margin
(or kernel fraction) with AC1 across ages. width90 is the interquantile
range $Q_{95}-Q_{5}$ of the death-time distribution (not a density
width), which is robust to binning at the spike's peak. The actuarial
hazard is estimated in bins of 10 days as deaths per subject-time at
risk; Γ and δ are the linear and quadratic coefficients of an ordinary
least-squares fit of $\log h(t)$ over bins whose entering survival
lies in $[0.05, 0.90]$ with at least 30 deaths per bin; $d_{\rm mid}$
is the kernel half-width at the window midpoint. Interval estimates in
the human-data re-analysis (M.5) are bootstrap over individuals;
simulation quantities are reported with their Monte Carlo spread
across configurations.

### M.5 Human data re-analysis (§3)

Section 3 uses only *published* objects: the fitted DOSI recovery-time
and variance curves of Pyrkov et al. (2021) (their Fig. 3), digitized
from the article, and the OU identity $B = \varepsilon^2 =
2\lambda\sigma_x^2$ applied pointwise to their reported curves. No
individual-level data were accessed for the main text. The independent
replication arm (T2b) computes DOSI-analogous statistics from NHANES
physical-activity monitor (PAM) raw files (2003–04 PAXRAW_C primary;
2005–06 PAXRAW_E replication), following the preprocessing steps of
the original pipeline as closely as the public documentation permits;
processing is fully scripted and the four-cycle summary (step-count
and activity-count channels, slopes per year with bootstrap CIs) is
archived (`t2b_*.json`). The pre-registered blind-adjudication protocol
for the replication cycle is deposited with the registry.

### M.6 Mortality data (E2 / Fig. 5, when included)

Period life-table quantities are derived from UN World Population
Prospects mortality surfaces and Human Mortality Database
single-year-of-age life tables where available. Old-age hazards beyond
open age intervals are completed by the LogQuad extrapolation;
**caveat**: LogQuad is a model, not data — conclusions depending
materially on the extrapolated range are stated with the extrapolation
window explicit, and the δ-term phenomenology (E2) is reported as
phenomenology, not mechanism evidence, until the range restriction is
audited.

### M.7 Code and data availability

All simulation, estimation, and figure code, the run manifests, and
the pre-registration documents are deposited in the project registry
(GitHub, link at submission). Each manuscript figure caption names the
manifest that regenerates it.

## References

- Aalen OO, Gjessing HK (2001). Understanding the shape of the hazard rate: a process point of view. *Statistical Science* 16(1):1–22.
- Anderson JJ (1992). A vitality-based stochastic model for organism survival. In: DeAngelis DL, Gross LJ (eds.), *Individual-Based Models and Approaches in Ecology: Populations, Communities and Ecosystems*. New York: Chapman & Hall, pp. 256–277.
- Anderson JJ (2000). A vitality-based model relating stressors and environmental properties to organism survival. *Ecological Monographs* 70(3):445–470.
- Anderson JJ, Gildea MC, Williams DW, Li T (2008). Linking growth, survival, and heterogeneity through vitality. *American Naturalist* 171:E20–E43.
- Aubin J-P (1991). *Viability Theory*. Birkhäuser, Boston.
- Chekroun MD, Lucarini V (2026). Beyond critical slowing down: slow modes, extreme tails, and field decoherence in tipping transitions. *arXiv:2607.11350* [math-ph].
- Chhikara RS, Folks JL (1989). *The Inverse Gaussian Distribution: Theory, Methodology, and Applications*. Marcel Dekker, New York.
- Dai L, Korolev KS, Gore J (2015). Relation between stability and resilience determines the performance of early warning signals under different environmental drivers. *PNAS* 112(32):10056–10061. doi:10.1073/pnas.1418415112.
- Dai L, Vorselen D, Korolev KS, Gore J (2012). Generic indicators for loss of resilience before a tipping point leading to population collapse. *Science* 336:1175–1177. doi:10.1126/science.1219805.
- Daniels HE (1996). Approximating the first crossing-time density for a curved boundary. *Bernoulli* 2(2):133–143.
- Deffuant G, Gilbert N, eds. (2011). *Viability and Resilience of Complex Systems*. Springer.
- Formanowicz D, Krawczyk JB (2020). Controlling the thickness of the atherosclerotic plaque by statin medication. *PLoS ONE* 15(10):e0239953. doi:10.1371/journal.pone.0239953.
- Gavrilov LA, Gavrilova NS (2001). The reliability theory of aging and longevity. *J Theor Biol* 213:527–545.
- Ghusinga KR, Srivastava V, Singh A (2019). Driving an Ornstein–Uhlenbeck process to desired first-passage time statistics. *Proc. 58th IEEE Conference on Decision and Control*.
- Gompertz B (1825). On the nature of the function expressive of the law of human mortality. *Phil Trans R Soc* 115:513–583.
- Hawkins GE, Forstmann BU, Wagenmakers E-J, Ratcliff R, Brown SD (2015). Revisiting the evidence for collapsing boundaries and urgency signals in perceptual decision-making. *J Neurosci* 35:2476–2484.
- Jones OR, Scheuerlein A, Salguero-Gómez R, et al. (2014). Diversity of ageing across the tree of life. *Nature* 505:169–173.
- Karin O, Agrawal A, Porat Z, Krizhanovsky V, Alon U (2019). Senescent cell turnover slows with age providing an explanation for the Gompertz law. *Nat Commun* 10:5495.
- Lamiral OL (2026). Dissipative coherence: regulatory solvency and a formal, substrate-independent definition of health for active dissipative systems. *Preprints* 202611.0640. doi:10.20944/preprints202611.0640.v1 [version record to finalize]
- Li T, Anderson JJ (2009). The vitality model: a way to understand population survival and demographic heterogeneity. *Theor Popul Biol* 76:118–131.
- Li T, Anderson JJ (2013). Shaping human mortality patterns through intrinsic and extrinsic vitality processes. *Demographic Research* 28:341–372.
- Lo CF, Hui CH (2006). Computing the first passage time density of a time-dependent Ornstein–Uhlenbeck process to a moving boundary. *Applied Mathematics Letters* 19:1399–1405.
- Martin S (2004). The cost of restoration as a way of defining resilience: a viability approach applied to a model of lake eutrophication. *Ecology and Society* 9(2):8.
- Mathias J-D, Anderies JM, Janssen MA (2017). On our rapidly shrinking capacity to comply with the planetary boundaries on climate change. *Scientific Reports* 7:42061.
- Pyrkov TV, Avchaciov K, Tarkhov AE, et al. (2021). Longitudinal analysis of blood markers reveals progressive loss of resilience and predicts human lifespan limit. *Nat Commun* 12:2765.
- Ricklefs RE, Scheuerlein A (2001). Comparison of aging-related mortality among birds and mammals. *Experimental Gerontology* 36:845–857.
- Ricklefs RE, Scheuerlein A (2002). Biological implications of the Weibull and Gompertz models of aging. *J Gerontol A* 57(2):B69–B76. doi:10.1093/gerona/57.2.B69.
- Scheffer M, Bascompte J, Brock WA, et al. (2009). Early-warning signals for critical transitions. *Nature* 461:53–59.
- Steinsaltz D, Evans SN (2004). Markov mortality models: implications of quasistationarity and varying initial distributions. *Theor Popul Biol* 65:319–337.
- Strehler BL, Mildvan AS (1960). General theory of mortality and aging. *Science* 132:14–21.
- Tarkhov AE, Menshikov LI, Fedichev PO (2017). Strehler-Mildvan correlation is a degenerate manifold of Gompertz fit. *J Theor Biol* 416:180–189.
- Weitz JS, Fraser HB (2001). Explaining mortality rate plateaus. *PNAS* 98:15383–15386.
- Zhavoronkov A, et al. (2026). Control theory of aging. *arXiv:2605.16781*.
- Zhu X, Zhou KQ, Wang Z (2026). Mortality modeling via vitality: model constructions and actuarial applications. *Insurance: Mathematics and Economics* 126:103181.

*状态（2026-12-13）：33 条。31 条已核全记录；Daniels (1996) 与
Lo & Hui (2006) 为方法学传承补充（投稿终核报告 v0.1 §1 建议）。
Lamiral 预印本版本号、Ghusinga 2019 会议论文集页码两处留待投稿前终核。*
