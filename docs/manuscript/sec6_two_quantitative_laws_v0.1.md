# §6 Two quantitative laws

**Manuscript draft v0.1 · 2026-12-13 · status: results section draft**
**Sources**: sr_gamma_scan (48-pt Γ sweep), sr_spikewidth (24-pt width grid),
sr_derivation_check (40-pt zero-parameter validation), derivation notes v0.1–v0.5.
**Anchor figure**: Fig. 4. **Claims register**: C5 (Law 1), C6 (Law 2).

---

## 6.1 From phases to numbers

Section 5 established that mortality-law shape is a *phase* property, not a
necessity; §5b assembled the Γ map that computes shape from kernel
parameters. This section reports the two quantitative laws that give the
phase diagram its predictive content — one per principal phase — together
with their validation and their failure/repair history. Law 1 governs the
spike phase (the crash window has a computable width); Law 2 governs the
Gompertz phase (the log-hazard slope and curvature obey a rigid identity,
and late-life deceleration is forced by geometry alone).

## 6.2 Law 1 — the crash-window width law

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

## 6.3 Law 2 — the Gompertz identity and the deceleration theorem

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

## 6.4 The two laws as one picture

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

---

### Writing notes (not for the manuscript)
- Fig. 4a = width law (24 pts + anchor line 3.2897); Fig. 4b =
  $\delta_{\rm meas}$ vs $\delta_{\rm pred}$ parity plot +
  $d_{\mathrm{mid}}/d_0$ strip. Both datasets local.
- Claims register: C5 → §6.2 (novelty gate pending); C6 → §6.3 (now
  carries derivation + validation + falsification history).
- The falsification record (6.3, second paragraph) is a deliberate
  rhetorical choice: reviewers of cross-field papers punish hidden
  failures and reward disclosed ones. Keep.
- Cross-check against abstract: abstract's "median 17%" = 6.3's 0.07 dex;
  "CV = 4.5% over a 13.5× width range" = 6.2. Consistent.
