# §5b The strong form: an explicit map from kernel dynamics to mortality-law shape

**Manuscript draft v0.1 · 2026-12-13 · status: results section draft**
**Sources**: derivation notes v0.1–v0.5 (registry/conjectures/), Figs. 2 & 4.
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

---

### Writing notes (not for the manuscript)
- Placement: this section supplies §6's theorem spine; Fig. 2 (regime map +
  error law) and Fig. 4 (two quantitative laws) anchor it.
- Claims register mapping: C5 (width law), C6 (deceleration + identity) —
  both now carry derivation chains; C4 (phase criterion $\gamma$) partially
  analytic via ladder ① §6 of note v0.1.
- Novelty due diligence still open: (i) constant 3 / width law in the
  moving-boundary literature; (ii) two-mechanism decomposition precedent —
  downgrade to "to our knowledge" if unresolved before submission.
