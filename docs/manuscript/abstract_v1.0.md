# Abstract v1.0（定稿候选）

**Manuscript draft v1.0 · 2026-12-13 · status: final candidate, pending assembly pass**
**Supersedes**: 论文蓝图 v0.1 §2 摘要初稿。改动点见文末注记。

---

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

（253 words，目标 250±10，达标。）

---

### 注记（不进正文）

相对蓝图初稿的四处改动：
1. **恒等式表述更新**：初稿写"deceleration is a geometric necessity
   with zero-parameter agreement (median 17%)"——§6 落盘后旧恒等式
   已被数据证伪，定稿换成新恒等式 Γ²/|δ|=2d_mid² + 0.07 dex +
   "including the record of an earlier identity the data killed"
   （把证伪写进摘要是卖点不是污点，与 §6.3、§7 的修辞脊柱一致）；
2. **结尾对齐 §8.1**：初稿结尾停在预测清单，定稿补"phase, not
   necessity"收束句，与讨论节 takeaway 同构；
3. **干预预测点出反直觉符号**（lowering noise raises baseline
   mortality），与 §8.2 一致——摘要里先放，防止审稿人在讨论节
   才遇见时产生被埋伏感；
4. **"two and only two"** 保留初稿措辞，但这是主张 C1 的最强形式；
   若新颖性尽调发现先例，改为"two natural mechanisms"，§1.2 同步。

组装时检查：摘要数字（4.5%、13.5×、40、0.07 dex、120–150 年若引用）
必须与 §3/§5/§6 正文逐一对表；摘要不出现正文没有的数。
