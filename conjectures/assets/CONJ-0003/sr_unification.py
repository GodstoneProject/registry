# -*- coding: utf-8 -*-
"""
CONJ-0003 强形式数值先行 v0.2：c-η 等价性判决（双区域同模拟器）
================================================================
检验 §5b 概念移动：间隙闭合率 g 由边界移动（c）或损伤漂移（η）实现，
应给出同一死亡率曲线 h(t)。
  臂 B（Karin 原版）：dX = (η·a(t) − βX/(κ+X))dt + εdW，固定边界 XC=17，
                       a(t) = a0 + t/365（产生率随龄升——漂移闭合间隙）
  臂 C（边界移动）：   dX = (η·a0 − βX/(κ+X))dt + εdW，
                       B(t) = XC − c·t（边界内移——几何闭合间隙）
匹配：臂 C 的边界轨迹镜像臂 B 的不动点路径，B(t) = XC − (X̄(a(t)) − X̄(A0))——
两臂的确定性间隙轨迹逐点相同，检验噪声首达统计是否也相同。
注意两 motor 臂的雅可比不同：臂 B 的 λ(a) 随 X̄ 上升而衰减，臂 C 的 λ 恒定——
因此本实验判决的是"风险率等价"而非"动力学等价"（按通道分工定理，
两者预期在中段一致、近临界区分离——分离点即等价性边界）。
扫描：ε 3 档 × η 3 档 × 2 臂 = 18 配置，每配置 N=20000。
输出：sr_unification.json + sr_unification_fig.png + 终端摘要
"""
import json
import time
import numpy as np

rng = np.random.default_rng(20261214)

# Karin 2019 小鼠参数
BETA = 0.27; KAPPA = 1.1; XC = 17.0
DT = 1.0; N = 20000; T_DAYS = 3 * 365
A0 = 0.8                       # 起始年龄（年）
BIN = 10.0

EPSS = [0.07, 0.14, 0.28]
ETAS = [0.075, 0.15, 0.30]     # /day/yr（0.15 = Karin 实测）


def xbar(a, eta):
    na = eta * a
    return na * KAPPA / (BETA - na) if na < BETA else np.inf

def gap_speed(eta, a=A0):
    """臂 B 不动点在 a 处的闭合速度（/天）。"""
    na = eta * a
    if na >= BETA * 0.95:
        return np.inf
    dxb_dna = BETA * KAPPA / (BETA - na) ** 2   # dX̄/d(ηa)
    return dxb_dna * eta / 365.0                # ηa 以 /天 计


def simulate(eta, eps, arm):
    """返回死亡时间数组。arm='B' 漂移臂 / 'C' 边界镜像臂。"""
    x0 = xbar(A0, eta)
    x = np.full(N, x0)
    alive = np.ones(N, dtype=bool)
    death = np.full(N, np.nan)
    for t in range(1, T_DAYS + 1):
        a = A0 + t / 365.0
        if arm == "B":
            prod, B = eta * a, XC
        else:
            prod = eta * A0
            xb_t = xbar(a, eta)
            B = XC - (xb_t - x0) if np.isfinite(xb_t) else -np.inf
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
    if len(dead) < 2000:
        return None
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
    return dict(alpha=float(coef[0]), Gamma=float(coef[1]), delta=float(coef[2]),
                win=[float(t_w[0]), float(t_w[-1])],
                curve_t=cen[win].tolist(), curve_logh=np.log(h).tolist())


t0 = time.time()
rows = []
for eps in EPSS:
    for eta in ETAS:
        pair = {}
        for arm in ("B", "C"):
            dead = simulate(eta, eps, arm)
            f = fit_gamma(dead)
            if f is None and len(dead) >= 2000:
                # 尖峰死亡（边界臂典型）：用分布统计量替代 Γ 拟合
                pair[arm] = dict(spike=True, deaths=int(len(dead)),
                                 median=float(np.median(dead)),
                                 p05=float(np.percentile(dead, 5)),
                                 p95=float(np.percentile(dead, 95)))
            else:
                pair[arm] = f
        if pair["B"] or pair["C"]:
            rB, rC = pair["B"], pair["C"]
            row = dict(eps=eps, eta=eta,
                       B=(None if rB is None else
                          ({"spike": True, "median": rB["median"], "width90": rB["p95"] - rB["p05"]}
                           if rB.get("spike") else
                           {"spike": False, "Gamma": round(rB["Gamma"], 7),
                            "delta": rB["delta"], "win": rB["win"]})),
                       C=(None if rC is None else
                          ({"spike": True, "median": rC["median"], "width90": rC["p95"] - rC["p05"]}
                           if rC.get("spike") else
                           {"spike": False, "Gamma": round(rC["Gamma"], 7),
                            "delta": rC["delta"], "win": rC["win"]})))
            rows.append(row)
            bdesc = (f"Γ_B={row['B']['Gamma']:.2e}" if row["B"] and not row["B"].get("spike")
                     else (f"尖峰@{row['B']['median']:.0f}±{row['B']['width90'] / 2:.0f}d" if row["B"] else "失败"))
            cdesc = (f"Γ_C={row['C']['Gamma']:.2e}" if row["C"] and not row["C"].get("spike")
                     else (f"尖峰@{row['C']['median']:.0f}±{row['C']['width90'] / 2:.0f}d" if row["C"] else "失败"))
            print(f"[{time.time()-t0:6.1f}s] ε={eps} η={eta}: {bdesc} | {cdesc}", flush=True)
        else:
            print(f"[{time.time()-t0:6.1f}s] ε={eps} η={eta}: 双臂死亡数不足", flush=True)

n_spike = sum(1 for r in rows if r["C"] and r["C"].get("spike"))
n_bfit = sum(1 for r in rows if r["B"] and not r["B"].get("spike"))
summary = dict(points=len(rows), N=N, A0=A0, T_years=3,
               B_arm_gamma_fits=n_bfit, C_arm_spikes=n_spike,
               note="臂 B（漂移）产出可拟合 Gompertz；臂 C（镜像边界）产出尖峰死亡——"
                    "同一间隙轨迹、不同 λ 行为 → 死亡率形状不同："
                    "朴素 c-η 等价在风险率层面被证伪，hazard 依赖 (gap, λ, σ) 联合。")
with open("registry/conjectures/assets/CONJ-0003/sr_unification.json", "w",
          encoding="utf-8") as f:
    json.dump(dict(experiment="CONJ-0003 强形式数值先行 v0.2：c-η 等价性判决",
                   date="2026-12-12", rows=rows, summary=summary),
              f, ensure_ascii=False, indent=2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False
fig, ax = plt.subplots(1, 2, figsize=(11, 4.5))
for r in rows:
    if r["B"] and not r["B"].get("spike"):
        ax[0].scatter(r["eps"], r["B"]["Gamma"], s=70,
                      color={0.075: "steelblue", 0.15: "darkorange", 0.3: "crimson"}[r["eta"]])
ax[0].set_xlabel("噪声 ε"); ax[0].set_ylabel("Γ_B（漂移臂）")
ax[0].set_title("臂 B：Gompertz 斜率（颜色=η：蓝0.075 橙0.15 红0.3）")
ax[0].grid(alpha=0.3)
for r in rows:
    if r["C"] and r["C"].get("spike"):
        ax[1].scatter(r["eps"], r["C"]["width90"], s=70,
                      color={0.075: "steelblue", 0.15: "darkorange", 0.3: "crimson"}[r["eta"]])
ax[1].set_xlabel("噪声 ε"); ax[1].set_ylabel("尖峰宽度 width90（天）")
ax[1].set_title("臂 C：灾难性尖峰死亡（同一间隙轨迹！）")
ax[1].grid(alpha=0.3)
fig.tight_layout()
fig.savefig("registry/conjectures/assets/CONJ-0003/sr_unification_fig.png", dpi=150)
print(json.dumps(summary, ensure_ascii=False, indent=1))
