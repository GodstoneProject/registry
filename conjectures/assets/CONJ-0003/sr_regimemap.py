# -*- coding: utf-8 -*-
"""
CONJ-0003 阶梯⑤：三区边界数值测绘 v0.1
====================================================================
目标：在 (u0, γ) 平面上测绘"哪一层公式最准"的经验边界，
细化 v0.3 §4 的解析第一猜测（τ*=0.3、u0≈2–3），
并填补 v0.3 §6 承认的中间带 0.3<τ*<1。

方法：100 格（u0 10 档 × γ 10 档）× N=20000 直接模拟标准化 OU，
Z_mc = γ·width90_τ 为真值；两个候选预测：
  IG 层：Z_IG（Bachelier-Lévy 精确逆高斯，τ*→0 极限）；
  云扫掠层：Z_cloud = 3.2897（快扫掠/云图像锚点）。
归属判据：|Z_mc − 预测| 较小者；边界 = 两误差相等的等值线。
输出：sr_regimemap.json + sr_regimemap.png + 终端摘要。
"""
import json, time
import numpy as np
from scipy import stats as st

rng = np.random.default_rng(20261215)
N = 20000
Z_CLOUD = 3.289707282902101

U0S = np.round(np.linspace(0.5, 5.0, 10), 2)
GAMS = np.round(np.linspace(0.3, 10.0, 10), 2)

def simulate(u0, g):
    dt = min(0.005, u0 / (25.0 * g))
    t_max = 4.0 * u0 / g + 20.0
    steps = int(t_max / dt)
    y = np.zeros(N); alive = np.ones(N, bool); fpt = np.full(N, np.nan)
    sdt = np.sqrt(2.0 * dt)
    for i in range(1, steps + 1):
        tau = i * dt
        y[alive] += -y[alive] * dt + sdt * rng.standard_normal(alive.sum())
        hit = alive & (y >= u0 - g * tau)
        fpt[hit] = tau
        alive &= ~hit
        if alive.sum() < N * 0.0005:
            break
    return fpt[np.isfinite(fpt)], np.isfinite(fpt).mean()

def z_ig(u0, g):
    lam_ig = u0 ** 2 / 2.0
    q = st.invgauss.ppf([0.05, 0.95], (u0 / g) / lam_ig, scale=lam_ig)
    return float(g * (q[1] - q[0]))

t0 = time.time(); rows = []
for u0 in U0S:
    for g in GAMS:
        dead, cov = simulate(u0, g)
        if cov < 0.95:
            rows.append(dict(u0=float(u0), gamma=float(g), coverage=float(cov)))
            continue
        w90 = float(np.percentile(dead, 95) - np.percentile(dead, 5))
        z_mc = g * w90
        zi = z_ig(u0, g)
        e_ig = abs(z_mc - zi) / z_mc
        e_cl = abs(z_mc - Z_CLOUD) / z_mc
        owner = "IG" if e_ig < e_cl else "CLOUD"
        rows.append(dict(u0=float(u0), gamma=float(g), tau_star=float(u0 / g),
                         coverage=float(cov), z_mc=float(z_mc), z_ig=float(zi),
                         err_ig=float(e_ig), err_cloud=float(e_cl), owner=owner))
    print(f"[{time.time()-t0:6.0f}s] u0={u0:.1f} 行完成", flush=True)

ok = [r for r in rows if "z_mc" in r]
n_ig = sum(1 for r in ok if r["owner"] == "IG")
# 边界提取：对每个 u0，找 owner 从 IG 翻转到 CLOUD 的 γ 位置
bound = []
for u0 in U0S:
    col = sorted([r for r in ok if abs(r["u0"] - u0) < 1e-9], key=lambda r: r["gamma"])
    for a, b in zip(col, col[1:]):
        if a["owner"] != b["owner"]:
            bound.append(dict(u0=float(u0),
                              gamma_cross=float((a["gamma"] + b["gamma"]) / 2),
                              tau_star_cross=float(u0 / ((a["gamma"] + b["gamma"]) / 2))))
            break
ts_cross = [b["tau_star_cross"] for b in bound]
summary = dict(
    grid=f"u0 {U0S[0]}–{U0S[-1]} × γ {GAMS[0]}–{GAMS[-1]}，{len(ok)} 有效格",
    ig_cells=n_ig, cloud_cells=len(ok) - n_ig,
    boundary_points=bound,
    tau_star_at_boundary=dict(median=float(np.median(ts_cross)) if ts_cross else None,
                              min=float(min(ts_cross)) if ts_cross else None,
                              max=float(max(ts_cross)) if ts_cross else None),
    interpretation="若边界 τ* 近似常数 ⟹ v0.3 的 τ*≈0.3 判据升级为测绘定律；"
                   "若 τ* 随 u0 系统性漂移 ⟹ 边界有第二维结构（u0 依赖）。")
with open("sr_regimemap.json", "w", encoding="utf-8") as f:
    json.dump(dict(experiment="CONJ-0003 阶梯⑤ 三区边界测绘 v0.1",
                   date="2026-12-13", N=N, rows=rows, summary=summary),
              f, ensure_ascii=False, indent=2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False
ug = sorted({r["u0"] for r in ok}); gg = sorted({r["gamma"] for r in ok})
own = np.full((len(gg), len(ug)), np.nan)
for r in ok:
    own[gg.index(r["gamma"]), ug.index(r["u0"])] = 1 if r["owner"] == "IG" else 0
fig, ax = plt.subplots(figsize=(8, 6))
ax.imshow(own, origin="lower", aspect="auto", cmap="RdYlGn", alpha=0.75,
          extent=[ug[0], ug[-1], gg[0], gg[-1]])
uu = np.linspace(ug[0], ug[-1], 100)
for ts_, lb, c in [(0.1, "τ*=0.1", "b--"), (0.3, "τ*=0.3", "k--"), (1.0, "τ*=1", "r--")]:
    ax.plot(uu, uu / ts_, c, lw=1.2, label=lb)
if bound:
    ax.plot([b["u0"] for b in bound], [b["gamma_cross"] for b in bound],
            "ko-", ms=6, lw=2, label="实测边界")
ax.set_xlabel("u0（间隙，以 σ_x 计）"); ax.set_ylabel("γ（墙速，弛豫单位）")
ax.set_title("阶梯⑤：IG 层（绿）vs 云扫掠层（红）归属图")
ax.legend(loc="lower right", fontsize=9); ax.grid(alpha=.3)
fig.tight_layout()
fig.savefig("sr_regimemap.png", dpi=150)
print(json.dumps(summary, ensure_ascii=False, indent=1))
print("saved sr_regimemap.json + .png")
