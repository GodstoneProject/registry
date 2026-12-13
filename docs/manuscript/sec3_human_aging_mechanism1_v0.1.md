# §3 Human aging at the organismal score level is mechanism-1 — and the channel structure underneath

**Manuscript draft v0.1 · 2026-12-13 · status: results section draft**
**Sources**: T2 report v0.1 (Pyrkov 2021 re-analysis); T2b report v0.2
(NHANES PAM, four cycles, pre-registered blind adjudication).
**Anchor figure**: Fig. 1. **Claims register**: C2 (with the stated weakness),
C9 (new: cross-channel mirror structure).

---

## 3.1 The OU identity is a free tripod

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

## 3.2 Three registered predictions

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

## 3.3 The first registered test rejects P-a as stated — and rejects mechanism 2 as well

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

## 3.4 The mirror structure: channels have their own phases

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

## 3.5 Honest boundaries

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

---

### Writing notes (not for the manuscript)
- Fig. 1b = Pyrkov redraw + B(a) ≈ const; Fig. 1a = mechanism schematic.
  A possible Fig. 5b candidate: the mirror table as a graphic (two
  channels, opposite arrows) — decide when Fig. 5 is settled.
- Claims register: C2 now reads "mechanism-1 at DOSI level, channel-scoped;
  population-variance weakness declared; P-c pending GEROLONG". C9 (mirror
  structure) to be added to the blueprint register.
- The pre-registration commits for the blind adjudication
  (7c46217/2774483/a38849c, pipeline cf9f7a5) are citable as the project's
  register-before-touch protocol; one sentence in Methods.
- GEROLONG letter is with the user to send; §3's P-c sentence must stay
  "pending" until data arrives.
