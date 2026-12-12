# -*- coding: utf-8 -*-
"""
Fig 3 出版级：衰老相图（混合臂 63 配置 + 三相 + 物种表型映射）
输出：fig3_phase_diagram.png（300 dpi，双面板）
Panel A: (m, ε) 相图网格 + 顶部 λ 降解副轴 + 相区标注
Panel B: 连续视角——w90（尖峰相）与 Γ（Gompertz 相）随 m 的过渡
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import matplotlib.patheffects as pe

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "sr_mixed.json"), encoding="utf-8"))
rows = d["rows"]

BETA, KAPPA, XC = 0.27, 1.1, 17.0
X0 = (0.15 * 0.8) * KAPPA / (BETA - 0.15 * 0.8)
LAM0 = BETA * KAPPA / (KAPPA + X0) ** 2
C_RATE, T = 0.016, 1095

def lam_ratio(m):
    xb = min(X0 + m * C_RATE * T, 16.5)
    return (BETA * KAPPA / (KAPPA + xb) ** 2) / LAM0

EPSS = sorted({r["eps"] for r in rows})
MS = sorted({r["m"] for r in rows})
phase_code = {"gompertz": 0, "spike": 1, "failed": 2}
Z = np.full((len(EPSS), len(MS)), np.nan)
for r in rows:
    Z[EPSS.index(r["eps"]), MS.index(r["m"])] = phase_code[r["phase"]]

cmap = ListedColormap(["#2b6cb0", "#c53030", "#38a169"])
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.5,
    "axes.linewidth": 0.8, "axes.edgecolor": "#444444",
})
fig = plt.figure(figsize=(7.6, 3.6))
gs = fig.add_gridspec(1, 2, width_ratios=[1.25, 1.0], wspace=0.32,
                      left=0.09, right=0.985, top=0.78, bottom=0.14)

# ---- Panel A: phase map ----
axA = fig.add_subplot(gs[0])
dm = MS[1] - MS[0]
de = 0.035
axA.pcolormesh([m - dm / 2 for m in MS] + [MS[-1] + dm / 2],
               [e - de for e in EPSS] + [EPSS[-1] + de],
               Z, cmap=cmap, vmin=-0.5, vmax=2.5, edgecolors="white", linewidth=1.2)
axA.set_xlabel("mixing parameter  m   (0 = boundary arm, 1 = drift arm)")
axA.set_ylabel(r"noise  $\varepsilon$")
axA.set_yticks(EPSS)
axA.set_title("A   Phase map of mortality-law shape", loc="left", fontsize=10.5,
              fontweight="bold")
# 相区标注
axA.text(0.30, 0.14, "SPIKE\n(catastrophic crash)\nseabird-like", ha="center",
         va="center", fontsize=8, color="white", fontweight="bold",
         path_effects=[pe.withStroke(linewidth=2, foreground="#7b1e1e")])
axA.text(0.58, 0.28, "GOMPERTZ\nmammal-like", ha="center", va="center",
         fontsize=8, color="white", fontweight="bold",
         path_effects=[pe.withStroke(linewidth=2, foreground="#1a3a5c")])
axA.text(0.85, 0.105, "LOW-MORTALITY\nCORNER\nnaked mole-rat-like", ha="center",
         va="center", fontsize=7.2, color="white", fontweight="bold",
         path_effects=[pe.withStroke(linewidth=2, foreground="#1e5c34")])
# m* 边界标记
axA.plot([0.125, 0.125], [0.245, 0.315], color="gold", lw=2.2)
axA.text(0.30, 0.245, r"$m^*\!\in[0.10,\,0.15]$", fontsize=8, color="gold",
         fontweight="bold",
         path_effects=[pe.withStroke(linewidth=2.2, foreground="#1a3a5c")])
# 顶部副轴：λ 降解比
axT = axA.twiny()
ticks_m = [0, 0.2, 0.4, 0.6, 0.8, 1.0]
axT.set_xlim(axA.get_xlim())
axT.set_xticks(ticks_m)
axT.set_xticklabels([f"{lam_ratio(m):.2f}" for m in ticks_m], fontsize=7.5)
axT.set_xlabel(r"residual recovery rate  $\lambda_{\rm end}/\lambda_0$", fontsize=8)
axT.tick_params(length=2)

# ---- Panel B: continuous transition ----
axB = fig.add_subplot(gs[1])
colors = {0.07: "#756bb1", 0.14: "#e6550d", 0.28: "#08589f"}
for eps in EPSS:
    sub = sorted([r for r in rows if r["eps"] == eps], key=lambda r: r["m"])
    mk = {0.07: "v", 0.14: "^", 0.28: "o"}[eps]
    ms = [r["m"] for r in sub]
    w = [r.get("width90", np.nan) for r in sub]
    axB.plot(ms, w, mk + "-", color=colors[eps], ms=4, lw=1.2,
             label=rf"$\varepsilon$={eps}")
axB.set_yscale("log")
axB.set_xlabel("mixing parameter  m")
axB.set_ylabel("death window  width90 (days)")
axB.set_title("B   Crash-window width vs m", loc="left",
              fontsize=10.5, fontweight="bold")
axB.legend(fontsize=7.5, frameon=False, loc="lower right")
axB.grid(alpha=0.25, lw=0.5)
# 相区底纹（仅 ε=0.28 行有 Gompertz）
axB.axvspan(0.10, 0.15, color="gold", alpha=0.25, lw=0)
axB.text(0.125, 300, "phase\nboundary", fontsize=7, ha="center", color="#8a6d00")

for ax in (axA, axB):
    ax.tick_params(length=2)
fig.savefig(os.path.join(HERE, "fig3_phase_diagram.png"), dpi=300)
print("saved fig3_phase_diagram.png")
