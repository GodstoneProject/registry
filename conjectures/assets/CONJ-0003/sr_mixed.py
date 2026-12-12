# -*- coding: utf-8 -*-
"""
CONJ-0003 相图补全 v0.2：混合臂扫描（c 与 η 同时非零，规定线性闭合）
====================================================================
v0.1 设计缺陷（已废弃）：边界镜像锚定发散的 X̄(a) 路径 → 发散后 B=−∞，
  m=1 不还原臂 B；且间隙全程悬在 ~45σ_x、末段瞬时闭合 → 全相图被迫尖峰。
v0.2 修正：规定间隙线性闭合 gap(t) = GAP0 − c·t（c=0.016/天，t*≈1008d），
  混合参数 m 决定闭合的几何来源：
    X̄ 目标轨迹  x̄_t(t) = x0 + m·c·t        （漂移承担 m 份，na(t)=βx̄/(κ+x̄) 反解）
    边界轨迹    B(t)   = XC − (1−m)·c·t     （边界承担 1−m 份）
  ⇒ 任意 m 下确定性间隙轨迹完全相同；只有 λ(t)=βκ/(κ+x̄_t)² 不同：
    m=0 → λ 恒定 0.0758（纯边界臂）；m=1 → λ 末端跌至 0.00096（纯漂移臂）。
判决：相 = f(m, ε)，找 Gompertz→尖峰临界线 m*(ε)。
扫描：m 21 档 × ε 3 档 = 63 配置 × N=20000。
输出：sr_mixed.json（v0.2 覆盖 v0.1，JSON 内记录设计修正史）
"""
import json, time
import numpy as np

rng = np.random.default_rng(20261215)
BETA = 0.27; KAPPA = 1.1; XC = 17.0
DT = 1.0; N = 20000; T_DAYS = 3 * 365
A0 = 0.8; BIN = 10.0
C_RATE = 0.016
EPSS = [0.07, 0.14, 0.28]
MS = np.linspace(0.0, 1.0, 21)

NA0 = 0.15 * A0
X0 = NA0 * KAPPA / (BETA - NA0)          # 0.88
GAP0 = XC - X0                            # 16.12
XBAR_MAX = 16.5                           # 钳位，na<β 保持漂移有界

def prod_of_xbar(xb):
    return BETA * xb / (KAPPA + xb)

def simulate_mixed(m, eps):
    x = np.full(N, X0); alive = np.ones(N, bool); death = np.full(N, np.nan)
    for t in range(1, T_DAYS + 1):
        xb_t = min(X0 + m * C_RATE * t, XBAR_MAX)
        prod = prod_of_xbar(xb_t)
        B = XC - (1.0 - m) * C_RATE * t
        x[alive] += (prod - BETA * x[alive] / (KAPPA + x[alive])) * DT \
            + eps * np.sqrt(DT) * rng.standard_normal(alive.sum())
        x[alive] = np.maximum(x[alive], 0.0)
        hit = alive & (x >= B)
        death[hit] = t * DT
        alive &= ~hit
        if alive.sum() < N * 0.001:
            break
    return death[np.isfinite(death)]

def fit_gamma(dead):
    edges = np.arange(0, T_DAYS + BIN, BIN)
    dc, _ = np.histogram(dead, bins=edges)
    cen = edges[:-1] + BIN / 2
    S = 1.0 - np.concatenate([[0], np.cumsum(dc)[:-1]]) / N
    win = (S <= 0.90) & (S >= 0.05) & (dc >= 20)
    if win.sum() < 5:
        return None
    h = dc[win] / ((S[win] * N) * BIN)
    t_w = cen[win]
    A = np.vstack([np.ones_like(t_w), t_w, t_w ** 2]).T
    coef, *_ = np.linalg.lstsq(A, np.log(h), rcond=None)
    pred = A @ coef
    r2 = 1.0 - ((np.log(h) - pred) ** 2).sum() / ((np.log(h) - np.log(h).mean()) ** 2).sum()
    return dict(Gamma=float(coef[1]), delta=float(coef[2]), r2=float(r2),
                win=[float(t_w[0]), float(t_w[-1])])

t0 = time.time(); rows = []
for eps in EPSS:
    for m in MS:
        dead = simulate_mixed(float(m), eps)
        rec = dict(eps=eps, m=round(float(m), 3), deaths=int(len(dead)))
        if len(dead) >= 2000:
            f = fit_gamma(dead)
            rec["width90"] = float(np.percentile(dead, 95) - np.percentile(dead, 5))
            rec["median"] = float(np.median(dead))
            if f is not None:
                rec.update(f)
                rec["phase"] = "gompertz" if (f["win"][1] - f["win"][0] >= 200
                                              and f["Gamma"] > 1e-5) else "spike"
            else:
                rec["phase"] = "spike"
        else:
            rec["phase"] = "failed"
        rows.append(rec)
        print(f"[{time.time()-t0:6.1f}s] ε={eps} m={m:.2f}: {rec['phase']}"
              + (f" Γ={rec['Gamma']:.2e} win={rec['win']}" if rec.get("phase") == "gompertz" else
                 (f" w90={rec.get('width90', float('nan')):.0f}d" if rec["phase"] == "spike" else "")),
              flush=True)

boundaries = {}
for eps in EPSS:
    sub = sorted([r for r in rows if r["eps"] == eps], key=lambda r: r["m"])
    gom = [r["m"] for r in sub if r["phase"] == "gompertz"]
    spi = [r["m"] for r in sub if r["phase"] == "spike"]
    cross = [g for g in gom if spi and g > max(spi)]
    if gom and spi and cross:
        boundaries[str(eps)] = dict(m_star_between=[max(spi), min(cross)])
    else:
        boundaries[str(eps)] = dict(m_star_between=None,
                                    note="全 Gompertz" if gom else "全尖峰" if spi else "无有效点")

summary = dict(c_rate=C_RATE, N=N, points=len(rows), design_version="v0.2 线性闭合规约",
               v01_flaw="v0.1 边界锚定发散 X̄ 路径：发散后 B=−∞ 且间隙末段瞬时闭合 → 全相图被迫尖峰（63/63），已废弃",
               phase_counts={p: sum(1 for r in rows if r["phase"] == p)
                             for p in ("gompertz", "spike", "failed")},
               phase_boundaries=boundaries,
               note="同一确定性间隙轨迹下仅改变闭合来源 m：相由 λ 轨迹（动力学）决定，"
                    "而非间隙轨迹（运动学）。m*(ε) 即 Gompertz 相的边界。")
with open("registry/conjectures/assets/CONJ-0003/sr_mixed.json", "w", encoding="utf-8") as f:
    json.dump(dict(experiment="CONJ-0003 混合臂相图 v0.2", date="2026-12-12",
                   rows=rows, summary=summary), f, ensure_ascii=False, indent=2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
cmap = {"gompertz": "steelblue", "spike": "crimson", "failed": "gray"}
for r in rows:
    ax[0].scatter(r["m"], r["eps"], c=cmap[r["phase"]], s=90, marker="s")
ax[0].set_xlabel("混合参数 m（1=纯漂移臂，0=纯边界臂）"); ax[0].set_ylabel("噪声 ε")
ax[0].set_title("相图 v0.2：蓝=Gompertz 红=尖峰 灰=失败")
for eps, mk in zip(EPSS, "o^s"):
    sub = sorted([r for r in rows if r["eps"] == eps and r["phase"] != "failed"],
                 key=lambda r: r["m"])
    ax[1].semilogy([r["m"] for r in sub],
                   [max(r.get("Gamma", 0), 1e-9) if r["phase"] == "gompertz" else 1e-9
                    for r in sub], mk + "-", label=f"ε={eps}")
ax[1].set_xlabel("m"); ax[1].set_ylabel("Γ（尖峰相画在 1e-9）")
ax[1].legend(); ax[1].set_title("Γ 随混合参数的变化"); ax[1].grid(alpha=0.3)
fig.tight_layout()
fig.savefig("registry/conjectures/assets/CONJ-0003/sr_mixed_phase.png", dpi=150)
print(json.dumps(summary, ensure_ascii=False, indent=1))
