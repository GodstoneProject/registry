# -*- coding: utf-8 -*-
"""
Fig 1 — Two mechanisms and the human evidence (publication grade)
==================================================================
Panel (a): mechanism schematic — same recovery-time readout, opposite
variance drivers (mechanism 1: recovery-rate loss λ(a)↓; mechanism 2:
noise-power growth B(a)↑). For OU: σ² = B/λ, so both raise σ²,
only mechanism 1 slows recovery (AC1 → 1) — that is the discriminator.
Panel (b): redraw of Pyrkov et al. 2021 (Nat. Commun. 12:2765, Fig 3A/3C)
published fit lines — ε(a) → 0 at a* ≈ 110–170; 1/σ²(a) → 0 at 120–150
(non-frail); OU identity B = ε·σ² then gives B(a) ≈ const (mechanism 2
silent in DOSI). Right axis: recovery time τ(a) = τ0/(1−a/a*) hyperbola
anchored at ~2 weeks (age 40), 4–8 weeks (90+). Bands = published
zero-crossing intervals, not new fits.
Source numbers: CONJ0003_T2_人类机制分解报告_v0.1.md.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.linewidth": 0.8, "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
    "legend.fontsize": 8, "figure.dpi": 200,
})
C1, C2, C3 = "#1f77b4", "#d62728", "#2ca02c"

fig = plt.figure(figsize=(7.2, 3.1))
gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.35], wspace=0.30,
                      left=0.07, right=0.985, top=0.86, bottom=0.16)

# ---------------- Panel (a): schematic ----------------
axa = fig.add_subplot(gs[0])
axa.set_xlim(0, 100); axa.set_ylim(0, 10); axa.axis("off")
axa.set_title("(a)  One readout, two drivers", loc="left", fontsize=10)

rng = np.random.default_rng(7)
t = np.linspace(0, 84, 600)
def ou(lam, sig, x0=3.0):
    x = np.zeros_like(t); x[0] = x0
    dt = t[1] - t[0]
    for i in range(1, len(t)):
        x[i] = x[i-1] - lam * x[i-1] * dt + sig * np.sqrt(dt) * rng.standard_normal()
    return x

# mechanism 1: lambda decays (top), mechanism 2: noise grows (bottom)
for k, (lam, sig, y0, col, lab) in enumerate([
        (0.25, 0.30, 7.6, C1, "young: fast λ, low B"),
        (0.06, 0.30, 5.6, "#8cc3e8", "old (M1): λ↓, B same"),
        (0.25, 0.30, 3.2, C2, "young: fast λ, low B"),
        (0.25, 0.85, 1.2, "#f0a3a3", "old (M2): λ same, B↑")]):
    axa.plot(t, y0 + 0.55 * ou(lam, sig), color=col, lw=1.1)
    axa.text(85.5, y0 + 0.15, lab, fontsize=7.4, color=col, va="center")
axa.annotate("", xy=(80, 7.9), xytext=(80, 5.1),
             arrowprops=dict(arrowstyle="-|>", color="k", lw=0.9))
axa.annotate("", xy=(80, 3.5), xytext=(80, 0.7),
             arrowprops=dict(arrowstyle="-|>", color="k", lw=0.9))
axa.text(0.2, 9.4, "recovery time τ ~ 1/λ", fontsize=8.2, style="italic")
axa.text(0.2, 8.8, "variance σ² = B/λ", fontsize=8.2, style="italic")
axa.text(0.2, 0.05, "M1: τ↑ and σ²↑      M2: τ≈const, σ²↑",
         fontsize=8.6, weight="bold")

# ---------------- Panel (b): Pyrkov redraw ----------------
axb = fig.add_subplot(gs[1])
a = np.linspace(20, 180, 400)
astar_eps = (110, 170); astar_var = (120, 150)
a0 = 40.0
# normalized fit lines (linear, zero at a*)
def line_zero(a, a_star, a_ref=40.0):
    return np.clip((a_star - a) / (a_star - a_ref), 0, None)
eps_c = line_zero(a, 140.0)          # ε(a) central
inv_c = line_zero(a, 135.0)          # 1/σ²(a) central
axb.plot(a, eps_c, color=C1, lw=1.8, label=r"$\varepsilon(a)$  recovery rate")
axb.fill_between(a, line_zero(a, astar_eps[0]), line_zero(a, astar_eps[1]),
                 color=C1, alpha=0.15)
axb.plot(a, inv_c, color=C2, lw=1.8, label=r"$1/\sigma^2(a)$  inverse variance")
axb.fill_between(a, line_zero(a, astar_var[0]), line_zero(a, astar_var[1]),
                 color=C2, alpha=0.15)
# B(a) = ε·σ² ≈ const
axb.axhline(1.0, color=C3, lw=2.0, ls="--",
            label=r"$B(a)=\varepsilon\,\sigma^2\approx\mathrm{const}$  (OU identity)")
axb.axvspan(astar_eps[0], astar_var[1], color="gray", alpha=0.10, zorder=0)
axb.text(150, 0.30, "common zero\n$a^*\\approx$ 110–170 yr", fontsize=8,
         ha="center", color="0.3")
axb.set_xlim(20, 180); axb.set_ylim(0, 1.6)
axb.set_xlabel("age (yr)"); axb.set_ylabel("normalized to age-40 value")
axb.set_title("(b)  Human DOSI: one shared zero", loc="left", fontsize=10)
axb.legend(loc="lower left", frameon=False)

# inset: recovery time hyperbola
axin = axb.inset_axes([0.55, 0.50, 0.43, 0.38])
a2 = np.linspace(30, 133, 300)
for a_s, col, lw in [(115, "0.5", 0.9), (125, C3, 1.8), (135, "0.5", 0.9)]:
    axin.plot(a2, 2.0 / (1 - a2 / a_s), color=col, lw=lw)
axin.set_ylim(0, 10); axin.set_xlim(30, 135)
axin.scatter([40], [2.0], s=22, color="k", zorder=5)
axin.text(45, 0.9, "~2 wk (40 yr)", fontsize=7.2)
axin.axhspan(4, 8, xmin=0.72, xmax=1.0, color=C3, alpha=0.2)
axin.text(82, 8.8, "4–8 wk (90+)", fontsize=7.2, color=C3)
axin.set_xlabel("age (yr)", fontsize=7.5, labelpad=1)
axin.set_ylabel("recovery time (wk)", fontsize=7.5, labelpad=1)
axin.tick_params(labelsize=7)
axin.set_title(r"$\tau(a)=\tau_0/(1-a/a^*)$", fontsize=7.6)

fig.text(0.07, 0.955, "Fig. 1  Two ways to age a dynamical system — and which one humans use",
         fontsize=11, weight="bold")
fig.savefig("fig1_two_mechanisms.png", dpi=300)
fig.savefig("fig1_two_mechanisms.pdf")
print("saved fig1_two_mechanisms.png/.pdf")
