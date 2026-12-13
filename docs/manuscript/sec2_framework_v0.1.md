# §2 The viability-kernel framework

**Manuscript draft v0.1 · 2026-12-13 · status: framework section draft**
**Sources**: CAND-0009 terminology anchor; CONJ-0003 v0.4 §1, §7, §7b
(difference paragraphs, after full-text reading of the two core precedents).

---

## 2.1 States, boundaries, and the kernel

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

## 2.2 The local OU reduction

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

## 2.3 Three channels, and an observational degeneracy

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

## 2.4 Death as flux, and the mortality law

With death as first passage, the hazard rate is the probability flux
across the boundary, and a mortality *law* is whatever that flux's time
course turns out to be. Nothing in the framework assumes Gompertz; the
shape of $h(t)$ is a derived, phase-dependent output (§5, §5b, §6).
The framework's unifying claim is exactly this: **one geometric object
(the kernel) plus one stochastic mechanism (first passage) generates the
full zoo of mortality curves — and each curve shape diagnoses the channel
that produced it.**

## 2.5 Relation to prior work (the difference paragraphs)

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

## 2.6 Standing terminology

Throughout: *kernel* = viability kernel (never the cell nucleus; never a
statistical margin); *channel* = one of λ / σ / boundary; *mechanism
typing* = the act of locating an aging process on the discriminant
plane; *shadow* = any CSD statistic; *object* = the kernel. Claims and
their evidence status are tracked in the public claims register
(registry link in Methods).

---

### Writing notes (not for the manuscript)
- The difference paragraphs are the section's referee armor: every "how
  is this new?" question has a pre-committed answer. Order: Aubin →
  Scheffer → Karin → Zhavoronkov → Lamiral → Dai → Gompertz tradition.
- Citations pending formal verification before submission (project
  discipline): Scheffer 2009 and Gavrilov entries are background-layer
  until verified against originals; flag for the bibliography pass.
- "Viable Zone Theory" (informal 2026 publication) intentionally
  omitted from the main text — non-archival; mention only if a referee
  raises it.
