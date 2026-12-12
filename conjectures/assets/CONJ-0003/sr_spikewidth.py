# -*- coding: utf-8 -*-
"""
CONJ-0003 尖峰宽度理论标度验证 v0.1
====================================
设定：纯边界臂、匀速边界 B(t) = XC − c·t、恒定产生 prod = η·A0
  → λ 恒定 = βκ/(κ+X̄0)²，间隙匀速闭合，OU 平稳标准差 σ_x = ε/√(2λ)。
理论预期（准静态首达）：死亡集中在间隙穿越 ~σ_x 量级"死亡区"的时间窗内，
  空间宽度 W_x ∝ σ_x = ε/√(2λ)  ⇒  时间宽度 W_t ∝ σ_x / c。
检验量：归一化宽度 Z ≡ width90 · c / (ε/√(2λ)) 应在 (ε × c) 网格上近似恒定；
  偏离恒定的区域即准静态近似的失效边界（本身也是结果）。
网格：ε 6 档 × c 4 档 = 24 配置 × N=20000，η=0.15 固定（λ≈0.108/天）。
输出：sr_spikewidth.json + sr_spikewidth.png + 终端摘要
"""
import json, time
import numpy as np

rng = np.random.default_rng(20261216)
BETA = 0.27; KAPPA = 1.1; XC = 17.0
DT = 1.0; N = 20000; T_DAYS = 3 * 365
A0 = 0.8; ETA = 0.15

XBAR0 = (ETA * A0) * KAPPA / (BETA - ETA * A0)          # ≈0.88
LAM = BETA * KAPPA / (KAPPA + XBAR0) ** 2                # 恒定恢复率
GAP0 = XC - XBAR0                                        # ≈16.1
print(f"X̄0={XBAR0:.3f}  λ={LAM:.4f}/天  初始间隙={GAP0:.2f}")

EPSS = [0.05, 0.07, 0.10, 0.14, 0.20, 0.28]
# t* = GAP0/c 须落在 3 年窗内且留尾部余量：c=0.016→1008d, 0.022→733d, 0.032→504d, 0.044→366d
# 准静态失效判据 c/(λσ_x)：本网格覆盖 0.27（深准静态）到 4.4（快边界）
CS = [0.016, 0.022, 0.032, 0.044]                        # 间隙单位/天
PROD = ETA * A0

def simulate_c(eps, c):
    x = np.full(N, XBAR0); alive = np.ones(N, bool); death = np.full(N, np.nan)
    for t in range(1, T_DAYS + 1):
        B = XC - c * t
        x[alive] += (PROD - BETA * x[alive] / (KAPPA + x[alive])) * DT \
            + eps * np.sqrt(DT) * rng.standard_normal(alive.sum())
        x[alive] = np.maximum(x[alive], 0.0)
        hit = alive & (x >= B)
        death[hit] = t * DT
        alive &= ~hit
        if alive.sum() < N * 0.001:
            break
    return death[np.isfinite(death)]

t0 = time.time(); rows = []
for eps in EPSS:
    sig_x = eps / np.sqrt(2 * LAM)
    for c in CS:
        dead = simulate_c(eps, c)
        if len(dead) < 2000:
            print(f"[{time.time()-t0:6.1f}s] ε={eps} c={c}: 死亡数不足 ({len(dead)})", flush=True)
            rows.append(dict(eps=eps, c=c, deaths=int(len(dead))))
            continue
        w90 = float(np.percentile(dead, 95) - np.percentile(dead, 5))
        med = float(np.median(dead))
        z = w90 * c / sig_x                      # 归一化宽度（应为常数）
        # 理论死亡中心时刻：间隙≈0 时 t* ≈ GAP0/c
        rows.append(dict(eps=eps, c=c, deaths=int(len(dead)),
                         sigma_x=float(sig_x), width90=w90, median=med,
                         t_star=GAP0 / c, z=z))
        print(f"[{time.time()-t0:6.1f}s] ε={eps} c={c}: w90={w90:.0f}d "
              f"中位={med:.0f}d (t*={GAP0/c:.0f}d) Z={z:.2f}", flush=True)

ok = [r for r in rows if "z" in r]
zs = np.array([r["z"] for r in ok])
summary = dict(lambda_per_day=float(LAM), xbar0=float(XBAR0), gap0=float(GAP0),
               points=len(ok),
               z_median=float(np.median(zs)), z_iqr=[float(np.percentile(zs, 25)),
                                                      float(np.percentile(zs, 75))],
               z_cv=float(zs.std() / zs.mean()),
               note="Z = width90·c/σ_x；若准静态标度成立则 Z≈常数（CV 小）。"
                    "Z 随 c 系统性漂移 ⇒ 标度失效边界（快边界极限）。")
with open("registry/conjectures/assets/CONJ-0003/sr_spikewidth.json", "w", encoding="utf-8") as f:
    json.dump(dict(experiment="CONJ-0003 尖峰宽度标度验证 v0.1", date="2026-12-12",
                   rows=rows, summary=summary), f, ensure_ascii=False, indent=2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False
fig, ax = plt.subplots(1, 2, figsize=(11, 4.5))
for c, mk in zip(CS, "o^sv"):
    sub = [r for r in ok if r["c"] == c]
    ax[0].plot([r["sigma_x"] for r in sub], [r["width90"] * r["c"] for r in sub],
               mk + "-", label=f"c={c}")
sig = np.array([r["sigma_x"] for r in ok])
zmed = summary["z_median"]
ax[0].plot(sorted(sig), [zmed * s for s in sorted(sig)], "k--", alpha=.5,
           label=f"Z={zmed:.2f} 恒定")
ax[0].set_xlabel("σ_x = ε/√(2λ)"); ax[0].set_ylabel("width90 × c（空间宽度）")
ax[0].legend(fontsize=8); ax[0].grid(alpha=.3); ax[0].set_title("空间宽度 vs σ_x：应共线")
for c, mk in zip(CS, "o^sv"):
    sub = [r for r in ok if r["c"] == c]
    ax[1].semilogy([r["eps"] for r in sub], [r["z"] for r in sub], mk + "-", label=f"c={c}")
ax[1].axhline(zmed, color="k", ls="--", alpha=.5)
ax[1].set_xlabel("ε"); ax[1].set_ylabel("Z = width90·c/σ_x")
ax[1].legend(fontsize=8); ax[1].grid(alpha=.3); ax[1].set_title("归一化宽度的恒定性检验")
fig.tight_layout()
fig.savefig("registry/conjectures/assets/CONJ-0003/sr_spikewidth.png", dpi=150)
print(json.dumps(summary, ensure_ascii=False, indent=1))
