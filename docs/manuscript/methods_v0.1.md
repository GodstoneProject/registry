# Methods（附录化）

**Manuscript draft v0.1 · 2026-12-13 · status: methods draft**
**Sources**: 论文蓝图 v0.1 §4.9; T2 报告; sr_* 数据集头文件; E2 管线注记。

---

## M.1 Simulation models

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

## M.2 Monte Carlo protocol

Trajectories are integrated by Euler–Maruyama with fixed step
$\Delta t = 1$ day over a horizon of $T = 3\times365$ days; absorption
is recorded at step resolution (inter-step crossing probability is
$O(\Delta t^{3/2})$ and negligible at the reported widths). Each
configuration runs $N = 2\times10^4$ independent trajectories
(run manifests: `sr_mixed`, `sr_spikewidth`), with censoring below
0.1% at the horizon. Random seeds are fixed per script and archived
with the run manifests (`sr_*.json`), so every figure in the paper
regenerates from the manifest alone.

## M.3 Sweeps and quality control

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

## M.4 Estimators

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

## M.5 Human data re-analysis (§3)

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

## M.6 Mortality data (E2 / Fig. 5, when included)

Period life-table quantities are derived from UN World Population
Prospects mortality surfaces and Human Mortality Database
single-year-of-age life tables where available. Old-age hazards beyond
open age intervals are completed by the LogQuad extrapolation;
**caveat**: LogQuad is a model, not data — conclusions depending
materially on the extrapolated range are stated with the extrapolation
window explicit, and the δ-term phenomenology (E2) is reported as
phenomenology, not mechanism evidence, until the range restriction is
audited.

## M.7 Code and data availability

All simulation, estimation, and figure code, the run manifests, and
the pre-registration documents are deposited in the project registry
(GitHub, link at submission). Each manuscript figure caption names the
manifest that regenerates it.

---

### Writing notes (not for the manuscript)
- M.1–M.4 参数已于 2026-12-13 逐一对照脚本与清单核实：N=20000、
  DT=1 天、T=3×365 天、β=0.27、κ=1.1、XC=17、c=0.016/天、
  λ=0.0758/天（m=0）、width90=Q95−Q5、Γ/δ 拟合窗=入窗存活率
  [0.05,0.90] 且每箱 ≥30 死、分箱 10 天、QC=≥2000 死且 ≥6 有效箱。
  初稿中三处凭印象写的假参数（N=2×10⁵、43 选 40 的 QC 记录、
  W_est=200 滚动窗）已删除——教训：Methods 只能抄脚本，不能凭记忆。
- M.5's PAXRAW_E replication is complete (T2b 四周期); if GEROLONG
  arrives pre-submission, add M.5b (longitudinal blood panel) and
  upgrade §7.2 per the §7 note.
- M.6's LogQuad caveat mirrors E2 注记 and must stay if Fig. 5 is
  included; dropping the caveat without completing the range-restriction
  audit is a retraction-grade error.
- 组装对表结果（2026-12-13）：摘要 4.5%/13.5×/40/0.07 dex ↔ §6.2/6.3 ✓；
  0.985→0.550、0.82→0.9995、Spearman −1.0、81/81、CE-4b 0.738→0.192 ↔ §4 ✓；
  120–150 yr ↔ §3 ✓；γ=g/(λσ_x) 与 σ_x=ε/√(2λ) 在 §2/§5b/摘要一致 ✓；
  63+24 ↔ §5 与蓝图 ✓。无占位符遗留。
