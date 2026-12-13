# §5 Three phases of senescence

**Manuscript draft v0.1 · 2026-12-13 · status: results section draft**
**Sources**: sr_unification (9 configurations × 2 arms), sr_mixed (63-config
mixed-arm scan), derivation note v0.1 §6 (γ as phase axis).
**Anchor figure**: Fig. 3. **Claims register**: C4 (phase diagram + γ axis),
C7 (species mapping).

---

## 5.1 Is the Gompertz law a necessity or a phase?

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

## 5.2 The mixed-arm scan: one gap trajectory, three phases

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

## 5.3 The phase axis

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

## 5.4 The three phases are already named in biology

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

## 5.5 Honest boundaries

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

---

### Writing notes (not for the manuscript)
- Fig. 3 = (m, ε) phase diagram from sr_mixed.json + γ concept bar +
  species silhouettes (human / albatross / naked mole-rat). Silhouette
  assets to be drawn or licensed — check before submission.
- The arm B/arm C equivalence falsification (5.1) doubles as the answer
  to a referee's "why not just model the gap?" — it earns its keep.
- C4 status after this section: phase diagram numerical (63+24 configs),
  γ axis semi-analytic (two limits + Π corroboration); full closed-form
  criterion remains open — registered as such.
- The "Gompertz is a coincidence of two mechanisms" line (5.2, reading 2)
  is the section's quotable sentence; keep it out of the abstract until
  the novelty check on mechanism-decomposition precedents is done.
