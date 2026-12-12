# -*- coding: utf-8 -*-
"""
Fig 4 出版级：两条定量律
Panel A: 尖峰宽度标度  width90·c vs σ_x（24 配置共线，Z=3.06, CV=4.5%）
Panel B: 减速定理零参数验证  δ_meas vs δ_pred（40 配置，对角线）
输出：fig4_two_laws.png（300 dpi）
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
spk = json.load(open(os.path.join(HERE, "sr_spikewidth.json"), encoding="utf-8"))
chk = json.load(open(os.path.join(HERE, "sr_derivation_check.json"), encoding="utf-8"))

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5,
                     "axes.linewidth": 0.8, "axes.edgecolor": "#444444"})
fig = plt.figure(figsize=(7.6, 3.5))
gs = fig.add_gridspec(1, 2, wspace=0.30, left=0.085, right=0.985,
                      top=0.88, bottom=0.15)

# ---- Panel A ----
axA = fig.add_subplot(gs[0])
CS = sorted({r["c"] for r in spk["rows"] if "z" in r})
marks = {0.016: "o", 0.022: "^", 0.032: "s", 0.044: "v"}
for c in CS:
    sub = sorted([r for r in spk["rows"] if r.get("c") == c and "z" in r],
                 key=lambda r: r["sigma_x"])
    axA.plot([r["sigma_x"] for r in sub], [r["width90"] * r["c"] for r in sub],
             marks[c] + "-", ms=4.5, lw=1.1, label=f"c={c}")
sx = np.array([r["sigma_x"] for r in spk["rows"] if "z" in r])
zm = spk["summary"]["z_median"]
xx = np.linspace(sx.min() * 0.9, sx.max() * 1.05, 50)
axA.plot(xx, zm * xx, "k--", lw=1.2, alpha=0.7,
         label=rf"slope $Z$={zm:.2f}")
axA.set_xlabel(r"fluctuation scale  $\sigma_x=\varepsilon/\sqrt{2\lambda}$")
axA.set_ylabel(r"spatial crash width  $W_{90}\cdot c$")
axA.set_title("A   Spike-phase law:  " + r"$W_{90}\approx 3.06\,\sigma_x/c$",
              loc="left", fontsize=10.5, fontweight="bold")
axA.legend(fontsize=7, frameon=False, loc="upper left")
axA.grid(alpha=0.25, lw=0.5)
cv = spk["summary"]["z_cv"]
axA.text(0.97, 0.06, f"24/24 configs, CV(Z)={cv*100:.1f}%",
         transform=axA.transAxes, ha="right", fontsize=8, color="#555555")

# ---- Panel B ----
axB = fig.add_subplot(gs[1])
rows = [r for r in chk["rows"]]
neg = [r for r in rows if r["delta_meas"] < 0]
pos = [r for r in rows if r["delta_meas"] >= 0]
axB.scatter([-r["delta_pred"] for r in neg], [-r["delta_meas"] for r in neg],
            s=26, c="#2b6cb0", alpha=0.85, label="δ<0 (theory-consistent)", zorder=3)
# δ_meas>=0 的行：画在 x 轴上方作为"理论失效区"标记（u0≈1）
axB.scatter([-r["delta_pred"] for r in pos],
            2.3e-4 * np.ones(len(pos)),
            s=26, c="#c53030", marker="x", label=r"δ≥0 (all at $u_0\!\approx\!1$)", zorder=3)
lim = [3e-7, 3e-4]
axB.plot(lim, lim, "k--", lw=1.2, alpha=0.7, label="perfect prediction")
axB.set_xscale("log"); axB.set_yscale("log")
axB.set_xlim(lim); axB.set_ylim(lim)
axB.set_xlabel(r"$-\delta_{\rm pred}$  (theory, zero free parameters)")
axB.set_ylabel(r"$-\delta_{\rm meas}$  (simulation fit)")
axB.set_title("B   Gompertz-phase law:  " + r"$\delta<0$",
              loc="left", fontsize=10.5, fontweight="bold")
axB.legend(fontsize=7, frameon=False, loc="lower right")
axB.grid(alpha=0.25, lw=0.5, which="both")
med = chk["delta_log10_absdiff_median"]
axB.text(0.04, 0.72, f"median |log₁₀ ratio| = {med:.2f} dex\n"
         rf"$d_{{mid}}/d_0$ = {chk['d_mid_over_d0_median']:.2f}",
         transform=axB.transAxes, ha="left", va="top", fontsize=8,
         color="#555555")

for ax in (axA, axB):
    ax.tick_params(length=2)
fig.savefig(os.path.join(HERE, "fig4_two_laws.png"), dpi=300)
print("saved fig4_two_laws.png")
