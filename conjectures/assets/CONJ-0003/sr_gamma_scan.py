# -*- coding: utf-8 -*-
"""
CONJ-0003 强形式数值先行 v0.1：Γ(g, σ, λ) 蒙特卡洛曲面
======================================================
目标：§5b 阶梯第①级——先猜后证的"猜"。
最小模型（1-D，区域 A 检验场）：
  dX = −λX dt + σ dW   （OU，均值 0 不失一般性）
  死亡 = X 首达移动边界 B(t) = d0 − g·t
  （g = c + η：核收缩与损伤漂移统一为间隙闭合率，§5b 概念移动）
区域 A（Kramers）预测：
  log h(t) ≈ α + Γt + δt²，Γ = 2λd₀g/σ²，δ = −λg²/σ²，
  一致性关系 Γ²/|δ| = 4d₀²。
扫描：g 4 档 × σ 4 档 × λ 3 档 = 48 点；每点 2 万轨迹。
拟合窗：存活率 90%→5% 区间（避开早期瞬态与晚期小样本）。
输出：sr_gamma_scan.json + sr_gamma_fig.png + 终端摘要
"""
import json
import time
import numpy as np

rng = np.random.default_rng(20261213)

D0 = 10.0
DT = 1.0
T_MAX = 4000
N = 20000
BIN = 20.0          # 风险率分箱（天）
GS = [0.005, 0.01, 0.02, 0.04]
SIGMAS = [0.5, 1.0, 2.0, 3.0]
LAMBDAS = [0.05, 0.1, 0.2]


def simulate_gamma(g, sigma, lam):
    """n 条 OU 轨迹对移动边界的首达；分箱估计 h(t)，窗内二次拟合 log h。"""
    x = np.zeros(N)
    alive = np.ones(N, dtype=bool)
    death_t = np.full(N, np.nan)
    steps = int(T_MAX / DT)
    for t in range(1, steps + 1):
        x[alive] += (-lam * x[alive]) * DT + sigma * np.sqrt(DT) * rng.standard_normal(alive.sum())
        B = D0 - g * t * DT
        hit = alive & (x >= B)
        death_t[hit] = t * DT
        alive &= ~hit
        if alive.sum() < N * 0.001:
            break
    dead = death_t[np.isfinite(death_t)]
    if len(dead) < 2000:
        return None
    # 分箱风险率
    edges = np.arange(0, T_MAX + BIN, BIN)
    dcount, _ = np.histogram(dead, bins=edges)
    centers = edges[:-1] + BIN / 2
    at_risk = N - np.concatenate([[0], np.cumsum(dcount)[:-1]])
    with np.errstate(divide="ignore", invalid="ignore"):
        h = dcount / (at_risk * BIN)
    S_start = 1.0 - np.concatenate([[0], np.cumsum(dcount)[:-1]]) / N  # 各箱起始存活率
    win = (S_start <= 0.90) & (S_start >= 0.05) & (dcount >= 30)
    if win.sum() < 6:
        return None
    t_w, logh = centers[win], np.log(h[win])
    A = np.vstack([np.ones_like(t_w), t_w, t_w ** 2]).T
    coef, *_ = np.linalg.lstsq(A, logh, rcond=None)
    alpha, Gamma, delta = coef
    pred_G = 2 * lam * D0 * g / sigma ** 2
    pred_d = -lam * g ** 2 / sigma ** 2
    consist = Gamma ** 2 / abs(delta) if delta < 0 else np.nan
    return dict(g=g, sigma=sigma, lam=lam,
                deaths=int(len(dead)), censor=float(1 - len(dead) / N),
                alpha=round(float(alpha), 5), Gamma=round(float(Gamma), 7),
                delta=round(float(delta), 10),
                pred_Gamma=round(pred_G, 7), pred_delta=round(pred_d, 10),
                ratio_G=float(Gamma / pred_G) if pred_G > 0 else None,
                consist_G2_over_d=(None if np.isnan(consist) else round(float(consist), 2)),
                consist_pred=round(4 * D0 ** 2, 2),
                fit_points=int(win.sum()))


t0 = time.time()
rows = []
for g in GS:
    for s in SIGMAS:
        for lam in LAMBDAS:
            r = simulate_gamma(g, s, lam)
            if r:
                rows.append(r)
                print(f"[{time.time()-t0:6.1f}s] g={g} σ={s} λ={lam}: "
                      f"Γ={r['Gamma']:.2e} 预测={r['pred_Gamma']:.2e} "
                      f"比={r['ratio_G']:.2f} δ={r['delta']:.2e} "
                      f"Γ²/|δ|={r['consist_G2_over_d']}", flush=True)
            else:
                print(f"[{time.time()-t0:6.1f}s] g={g} σ={s} λ={lam}: 死亡数不足，跳过",
                      flush=True)

ok = [r for r in rows if r["ratio_G"]]
summary = dict(
    points=len(ok), d0=D0, N=N, DT=DT, BIN=BIN, fit_window="S∈[5%,90%]",
    ratio_G_median=float(np.median([r["ratio_G"] for r in ok])),
    ratio_G_iqr=[float(np.percentile([r["ratio_G"] for r in ok], 25)),
                 float(np.percentile([r["ratio_G"] for r in ok], 75))],
    delta_negative_frac=float(np.mean([r["delta"] < 0 for r in ok])),
    runtime_s=round(time.time() - t0, 1),
    note="ratio_G = 拟合 Γ / 区域A 预测 2λd₀g/σ²；δ<0 比例检验晚年减速预言；"
         "Γ²/|δ| 对照一致性关系 4d₀²=400。")

with open("registry/conjectures/assets/CONJ-0003/sr_gamma_scan.json", "w",
          encoding="utf-8") as f:
    json.dump(dict(experiment="CONJ-0003 强形式数值先行 v0.1", date="2026-12-12",
                   model="OU(−λX,σ) vs 移动边界 B(t)=d0−g·t",
                   rows=rows, summary=summary), f, ensure_ascii=False, indent=2)

# ---------- 图 ----------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False

fig, ax = plt.subplots(1, 3, figsize=(15, 4.5))
pg = [r["pred_Gamma"] for r in ok]; gg = [r["Gamma"] for r in ok]
ax[0].scatter(pg, gg, c=[r["sigma"] for r in ok], cmap="viridis", s=40)
lo, hi = min(pg + gg), max(pg + gg)
ax[0].plot([lo, hi], [lo, hi], "r--", label="完美吻合")
ax[0].set_xscale("log"); ax[0].set_yscale("log")
ax[0].set_xlabel("区域A 预测 Γ = 2λd₀g/σ²"); ax[0].set_ylabel("蒙特卡洛拟合 Γ")
ax[0].set_title("Γ：预测 vs 数值（颜色=σ）"); ax[0].legend()
ax[1].scatter([r["g"] for r in ok], [r["delta"] for r in ok],
              c=[r["sigma"] for r in ok], cmap="viridis", s=40)
ax[1].axhline(0, color="r", ls="--")
ax[1].set_xlabel("间隙闭合率 g"); ax[1].set_ylabel("δ（log h 二次项）")
ax[1].set_title("晚年减速预言：δ<0 是否普遍")
cs = [r["consist_G2_over_d"] for r in ok if r["consist_G2_over_d"]]
ax[2].hist(cs, bins=20, color="steelblue", alpha=0.7)
ax[2].axvline(4 * D0 ** 2, color="r", ls="--", label="一致性关系 4d₀²=400")
ax[2].set_xlabel("Γ²/|δ|"); ax[2].set_title("一致性关系检验"); ax[2].legend()
fig.tight_layout()
fig.savefig("registry/conjectures/assets/CONJ-0003/sr_gamma_fig.png", dpi=150)

print(json.dumps(summary, ensure_ascii=False, indent=1))
