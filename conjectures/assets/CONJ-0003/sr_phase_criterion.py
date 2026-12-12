# -*- coding: utf-8 -*-
"""
CONJ-0003 相判据无量纲组合反解 v0.1
====================================
从已有数值实验反解：哪个无量纲组合最好地分隔 Gompertz 相 / 尖峰相？
数据源：
  sr_mixed.json      （63 配置：m × ε，含 λ 轨迹降解）
  sr_spikewidth.json （24 配置：纯边界臂，全是尖峰相——作对照）
候选无量纲数（物理动机）：
  Π1 = σ_x0/GAP0              初始波动/初始间隙（越小越晚开始死）
  Π2 = ε·c^{-1}·λ0^{1/2} 类   每闭合单位间隙注入的波动量
  Π3 = σ_x,end/σ_x,0 = √(λ0/λ_end)   λ 降解放大倍数（仅混合臂）
  Π4 = N_kick = 死亡区穿越窗内累积涨落动作 ~ (σ_x,eff/c)·λ̄
  Π5 = ε²·m / c²  类复合
方法：对每个候选 Π，算 Gompertz/尖峰两组的可分性
  （Mann-Whitney U + 最佳阈值准确率），报告排序。
诚实声明：混合臂 63 点里 Gompertz 只出现在 ε=0.28 一行，
  样本结构单一，结论是"假设生成"而非"判据确立"。
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BETA = 0.27; KAPPA = 1.1; XC = 17.0
A0 = 0.8; C_RATE = 0.016
NA0 = 0.15 * A0
X0 = NA0 * KAPPA / (BETA - NA0)
GAP0 = XC - X0
LAM0 = BETA * KAPPA / (KAPPA + X0) ** 2

def lam_of_xb(xb):
    return BETA * KAPPA / (KAPPA + xb) ** 2

rows = []
mix = json.load(open(os.path.join(HERE, "sr_mixed.json"), encoding="utf-8"))
for r in mix["rows"]:
    if r["phase"] == "failed":
        continue
    eps, m = r["eps"], r["m"]
    xb_end = min(X0 + m * C_RATE * 1095, 16.5)
    lam_end = lam_of_xb(xb_end)
    sx0 = eps / np.sqrt(2 * LAM0)
    sx_end = eps / np.sqrt(2 * lam_end)
    rows.append(dict(src="mixed", phase=r["phase"], eps=eps, m=m,
                     Pi1=sx0 / GAP0,
                     Pi2=eps / (C_RATE) * np.sqrt(LAM0),
                     Pi3=sx_end / sx0,
                     Pi4=(sx_end / C_RATE) * LAM0,
                     Pi5=eps ** 2 * max(m, 1e-9) / C_RATE ** 2,
                     w90=r.get("width90", np.nan)))
spk = json.load(open(os.path.join(HERE, "sr_spikewidth.json"), encoding="utf-8"))
for r in spk["rows"]:
    if "z" not in r:
        continue
    eps, c = r["eps"], r["c"]
    sx0 = eps / np.sqrt(2 * LAM0)
    rows.append(dict(src="spike", phase="spike", eps=eps, m=0.0,
                     Pi1=sx0 / GAP0, Pi2=eps / c * np.sqrt(LAM0),
                     Pi3=1.0, Pi4=(sx0 / c) * LAM0, Pi5=0.0,
                     w90=r["width90"]))

print(f"样本：{len(rows)} 点（Gompertz {sum(1 for r in rows if r['phase']=='gompertz')}，"
      f"尖峰 {sum(1 for r in rows if r['phase']=='spike')}）")
from scipy import stats
for pi in ["Pi1", "Pi2", "Pi3", "Pi4", "Pi5"]:
    g = np.array([r[pi] for r in rows if r["phase"] == "gompertz"])
    s = np.array([r[pi] for r in rows if r["phase"] == "spike"])
    if len(g) < 2:
        continue
    u, p = stats.mannwhitneyu(g, s, alternative="two-sided")
    # 最佳阈值分离准确率
    allv = np.concatenate([g, s]); lab = np.array([1] * len(g) + [0] * len(s))
    best = max(((np.mean((allv > t) == lab.astype(bool)),
                 np.mean((allv <= t) == lab.astype(bool))) for t in allv),
               key=lambda z: max(z))
    print(f"{pi}: gompertz 中位={np.median(g):.3g} [{g.min():.2g},{g.max():.2g}]  "
          f"spike 中位={np.median(s):.3g} [{s.min():.2g},{s.max():.2g}]  "
          f"U检验 p={p:.2e}  最佳分离准确率={max(best):.2f}")
# 连续视角：w90（危险窗宽度）对候选的回归，绕开二值相标签的阈值敏感性
print("\n连续视角：log10(w90) 与各 Π 的 Spearman 相关（全样本，w90 有效行）")
ok = [r for r in rows if np.isfinite(r["w90"])]
w = np.array([np.log10(r["w90"]) for r in ok])
for pi in ["Pi1", "Pi2", "Pi3", "Pi4", "Pi5"]:
    v = np.array([np.log10(max(r[pi], 1e-12)) for r in ok])
    rho, p = stats.spearmanr(v, w)
    print(f"  log {pi}: rho={rho:+.3f} p={p:.1e}")
