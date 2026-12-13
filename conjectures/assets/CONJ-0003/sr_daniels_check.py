# -*- coding: utf-8 -*-
"""sr_daniels_check.py — 阶梯② Daniels 层数值验证

理论预测（推导笔记 v0.2）：
1. 云扫掠极限：γ→∞ 时死亡密度 → γ·φ(u₀−γτ)，
   Z∞ = width90(标准高斯) = 2·Φ⁻¹(0.95) ≈ 3.2897；
2. 有限 γ 修正压低 Z（慢墙端吸收耗竭层），方向：Z 随 γ 减小而下降；
3. 拟合 Z(γ) = Z∞ − A·γ^(−p)，检验 Z∞ 是否回到 3.29 附近（零自由参数锚点）。

γ = c/(λ·σ_x)，λ=0.0758/天（数据自证：σ_x=ε/√(2λ)）。
"""
import json
import numpy as np
from scipy.optimize import curve_fit
from scipy.stats import norm

LAM = 0.07575757575757577
Z_GAUSS = 2 * norm.ppf(0.95)  # 3.2897

d = json.load(open("sr_spikewidth.json", encoding="utf-8"))
rows = [r for r in d["rows"] if "z" in r]
g = np.array([r["c"] / (LAM * r["sigma_x"]) for r in rows])
z = np.array([r["z"] for r in rows])

def model(x, zinf, A, p):
    return zinf - A * x ** (-p)

popt, pcov = curve_fit(model, g, z, p0=[3.29, 0.5, 0.5],
                       bounds=([2.5, 0, 0.01], [4.5, 5, 3]))
zinf, A, p = popt
pred = model(g, *popt)
resid = z - pred
print(f"数据点: {len(rows)}, γ ∈ [{g.min():.2f}, {g.max():.2f}]")
print(f"高斯锚点 Z(高斯) = {Z_GAUSS:.4f}")
print(f"拟合: Z∞ = {zinf:.4f} ± {np.sqrt(pcov[0,0]):.4f}, "
      f"A = {A:.3f}, p = {p:.3f} ± {np.sqrt(pcov[2,2]):.3f}")
print(f"残差: rms = {resid.std():.4f}, max = {np.abs(resid).max():.4f}")
print(f"Z∞ − 高斯锚点 = {zinf - Z_GAUSS:+.4f}")

# 备选：指数修正
def model2(x, zinf, A, q):
    return zinf - A * np.exp(-q * x)

try:
    popt2, _ = curve_fit(model2, g, z, p0=[3.29, 0.3, 0.5],
                         bounds=([2.5, 0, 0.01], [4.5, 5, 5]))
    r2 = z - model2(g, *popt2)
    print(f"指数修正: Z∞={popt2[0]:.4f}, A={popt2[1]:.3f}, q={popt2[2]:.3f}, "
          f"rms={r2.std():.4f}")
except Exception as e:
    print("指数修正拟合失败:", e)

# 约束拟合：Z∞ 钉死高斯锚点，只拟合修正项
def modelC(x, A, p):
    return Z_GAUSS - A * x ** (-p)

poptC, pcovC = curve_fit(modelC, g, z, p0=[0.3, 0.5], bounds=([0, 0.01], [5, 3]))
predC = modelC(g, *poptC)
rC = z - predC
print(f"\n约束拟合（Z∞=3.2897 钉死）: A = {poptC[0]:.3f} ± {np.sqrt(pcovC[0,0]):.3f}, "
      f"p = {poptC[1]:.3f} ± {np.sqrt(pcovC[1,1]):.3f}")
print(f"约束拟合残差: rms = {rC.std():.4f}, max = {np.abs(rC).max():.4f}")
print("（对比：自由拟合 rms = %.4f）" % resid.std())

# 一致性陈述：Z 的全程观测区间 vs 锚点
print(f"\nZ 观测区间: [{z.min():.4f}, {z.max():.4f}]，锚点 3.2897 落在区间内 = "
      f"{z.min() <= Z_GAUSS <= z.max()}")
hi = z[g >= 2.0]
lo = z[g < 1.0]
print(f"快墙端（γ≥2）Z 均值 = {hi.mean():.4f} ± {hi.std():.4f}（n={len(hi)}）")
print(f"慢墙端（γ<1）Z 均值 = {lo.mean():.4f} ± {lo.std():.4f}（n={len(lo)}）")
print(f"两端差 = {hi.mean() - lo.mean():+.4f}（理论符号：正，即快墙更接近锚点）")

# 幂律零截距检验：Z−Z∞(拟合) 与 1/γ^p 的关系表
order = np.argsort(g)
print("\nγ 单调性检查（Z 应随 γ 单调升）:")
for i in order:
    print(f"  γ={g[i]:5.2f}  Z={z[i]:.4f}  pred={pred[i]:.4f}")

out = dict(lambda_per_day=LAM, z_gauss=float(Z_GAUSS),
           fit=dict(zinf=float(zinf), A=float(A), p=float(p),
                    rms=float(resid.std()), zinf_err=float(np.sqrt(pcov[0,0]))),
           constrained_fit=dict(A=float(poptC[0]), p=float(poptC[1]),
                                rms=float(rC.std())),
           z_range=[float(z.min()), float(z.max())],
           z_fast_mean=float(hi.mean()), z_slow_mean=float(lo.mean()),
           n_points=len(rows),
           gamma_range=[float(g.min()), float(g.max())])
json.dump(out, open("sr_daniels_check.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\nsaved sr_daniels_check.json")
