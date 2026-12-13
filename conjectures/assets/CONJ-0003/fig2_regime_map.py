# -*- coding: utf-8 -*-
"""
Fig 2 — Regime map of the first-passage library + boundary law (publication)
=============================================================================
Panel (a): three-zone map in (u0, γ). Zone per grid cell (sr_regimemap.json,
100 cells, N=20,000 OU simulations each):
  green  = inverse-Gaussian layer accurate (rel. err. ≤ 20%)
  blue   = cloud-sweep anchor accurate (|Z − 3.2897|/Z ≤ 20%)
  orange = intermediate band (both off by > 20% — Daniels territory)
Overlays: measured boundary points, fitted boundary law
  τ*_cross = 0.329 + 0.790/u0  (i.e. γ = u0²/(0.329·u0 + 0.790)),
and τ* = u0/γ isolines.
Panel (b): IG-layer relative deviation vs τ* (log-log), all 100 cells;
error law ≈ 0.65·τ* in the perturbative band, 5%/20% accuracy lines,
asymptote τ* ≈ 0.33 marked.
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.linewidth": 0.8, "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
    "legend.fontsize": 8, "figure.dpi": 200,
})
d = json.load(open("sr_regimemap.json", encoding="utf-8"))
ok = [r for r in d["rows"] if "z_mc" in r]
U = sorted({r["u0"] for r in ok}); G = sorted({r["gamma"] for r in ok})
zone = np.full((len(G), len(U)), 2)                       # 2 = intermediate
for r in ok:
    i, j = G.index(r["gamma"]), U.index(r["u0"])
    if r["err_ig"] <= 0.2:
        zone[i, j] = 0                                    # IG layer
    elif r["err_cloud"] <= 0.2:
        zone[i, j] = 1                                    # cloud-sweep
bound = d["summary"]["boundary_points"]

fig = plt.figure(figsize=(7.2, 3.2))
gs = fig.add_gridspec(1, 2, width_ratios=[1.15, 1.0], wspace=0.32,
                      left=0.075, right=0.985, top=0.85, bottom=0.17)

# ---------- Panel (a): zone map ----------
axa = fig.add_subplot(gs[0])
du = (U[1] - U[0]) / 2; dg = (G[1] - G[0]) / 2
cmap = matplotlib.colors.ListedColormap(["#8fd19e", "#9ec3e8", "#f2c48d"])
axa.pcolormesh([u - du for u in U] + [U[-1] + du],
               [g - dg for g in G] + [G[-1] + dg],
               zone, cmap=cmap, vmin=0, vmax=2, shading="flat")
uu = np.linspace(U[0], U[-1], 200)
for ts, ls, c in [(0.1, ":", "0.35"), (0.3, "--", "0.35"), (1.0, "-.", "0.35")]:
    axa.plot(uu, uu / ts, ls, color=c, lw=1.0)
axa.plot(uu, uu ** 2 / (0.329 * uu + 0.790), color="#b30000", lw=2.0,
         label="boundary law  τ* = 0.329 + 0.790/u₀")
axa.plot([b["u0"] for b in bound], [b["gamma_cross"] for b in bound],
         "o", ms=5, mfc="white", mec="#b30000", mew=1.6,
         label="measured boundary (9 pts)")
axa.set_xlim(U[0] - du, U[-1] + du); axa.set_ylim(G[0] - dg, G[-1] + dg)
axa.set_xlabel("u₀  (gap in units of σₓ)")
axa.set_ylabel("γ  (wall speed, relaxation units)")
axa.set_title("(a)  Which formula owns the (u₀, γ) plane", loc="left", fontsize=9.5)
handles = [Patch(fc="#8fd19e", label="inverse-Gaussian (exact)"),
           Patch(fc="#9ec3e8", label="cloud sweep (Z = 3.29)"),
           Patch(fc="#f2c48d", label="intermediate (Daniels)")]
axa.legend(handles=handles, loc="upper left", frameon=True, framealpha=0.9,
           edgecolor="0.7", fontsize=7.4)
axa.legend(loc="upper left", frameon=True, framealpha=0.9, edgecolor="0.7",
           fontsize=7.2, handles=handles + [
               Line2D([0], [0], color="#b30000", lw=2,
                      label="boundary law τ*=0.329+0.790/u₀"),
               Line2D([0], [0], marker="o", color="none", mfc="white",
                      mec="#b30000", mew=1.6, ms=5,
                      label="measured boundary"),
               Line2D([0], [0], color="0.35", lw=1, ls=":",
                      label="τ* isolines (0.1, 0.3, 1)")])

# ---------- Panel (b): error law ----------
axb = fig.add_subplot(gs[1])
ts_ = np.array([r["tau_star"] for r in ok])
e_ = np.array([r["err_ig"] for r in ok])
cols = ["#2ca02c" if r["err_ig"] <= 0.2 else "#e6952a" for r in ok]
axb.scatter(ts_, np.clip(e_, 1e-3, None), s=14, c=cols, alpha=0.75,
            edgecolors="none")
tt = np.logspace(np.log10(0.04), np.log10(0.35), 50)
axb.plot(tt, 0.653 * tt, "k--", lw=1.4, label="0.65·τ*  (fitted, τ*≤0.3)")
axb.axhline(0.05, color="0.4", lw=0.9, ls=":")
axb.axhline(0.20, color="0.4", lw=0.9, ls="--")
axb.axvline(0.33, color="#b30000", lw=1.2, ls="-")
axb.text(0.345, 1.3, "τ* ≈ 0.33\n(boundary asymptote)", fontsize=7.4,
         color="#b30000", va="top")
axb.text(0.045, 0.055, "5 %", fontsize=7.5, color="0.4")
axb.text(0.045, 0.23, "20 %", fontsize=7.5, color="0.4")
axb.set_xscale("log"); axb.set_yscale("log")
axb.set_xlim(0.04, 15); axb.set_ylim(0.008, 6)
axb.set_xlabel("τ* = u₀/γ  (hitting time, relaxation units)")
axb.set_ylabel("|Z_MC − Z_IG| / Z_MC")
axb.set_title("(b)  Inverse-Gaussian error law", loc="left", fontsize=9.5)
axb.legend(loc="lower right", frameon=False)
axb.grid(alpha=0.25, which="both")

fig.text(0.075, 0.95, "Fig. 2  Regime map: two exact anchors, "
                      "one measured boundary law",
         fontsize=11, weight="bold")
fig.savefig("fig2_regime_map.png", dpi=300)
fig.savefig("fig2_regime_map.pdf")
print("saved fig2_regime_map.png/.pdf")
