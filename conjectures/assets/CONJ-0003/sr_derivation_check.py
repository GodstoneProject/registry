# -*- coding: utf-8 -*-
"""
CONJ-0003 强形式推导笔记配套验证：拟静态理论 vs sr_gamma_scan 40 点
====================================================================
理论（见 CONJ0003_强形式推导笔记_v0.1.md）：
  拟静态 OU 危险率  h(d) = λd/(√π·σ_x)·exp(−d²/2σ_x²),  σ_x²=σ²/(2λ)
  局部 Gompertz 斜率 Γ(t) = g·(d/σ_x² − 1/d)
  危险率对数曲率     δ(t) = −(g²/2)·(1/σ_x² + 1/d²)  ——恒负（晚年减速定理）
验证协议（零自由参数）：
  对每个配置，由**实测 Γ** 反解有效评估点 d_mid（二次方程正根），
  再代入 δ 公式得 δ_pred，与实测 δ_fit 对比符号与量级。
  附带：d_mid/d₀ 的离散度（检验"有效评估点 ≈ 常数 × d₀"）。
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "sr_gamma_scan.json"), encoding="utf-8"))
D0 = d["summary"]["d0"]

rows = []
for r in d["rows"]:
    g, sig, lam = r["g"], r["sigma"], r["lam"]
    sx2 = sig ** 2 / (2 * lam)
    G, dl = r["Gamma"], r["delta"]
    # 由实测 Γ 反解 d_mid： d² − (Γ σ_x²/g) d − σ_x² = 0
    A = G * sx2 / g
    d_mid = (A + np.sqrt(A ** 2 + 4 * sx2)) / 2
    d_pred = -(g ** 2 / 2) * (1 / sx2 + 1 / d_mid ** 2)
    u0 = D0 / np.sqrt(sx2)
    gamma = g / (lam * np.sqrt(sx2))          # 无量纲闭合速度
    rows.append(dict(g=g, sigma=sig, lam=lam, u0=float(u0), gamma=float(gamma),
                     Gamma=G, delta_meas=dl, d_mid=float(d_mid),
                     d_mid_over_d0=float(d_mid / D0),
                     delta_pred=float(d_pred),
                     sign_ok=bool((dl < 0) == (d_pred < 0)),
                     delta_ratio=float(dl / d_pred) if d_pred != 0 else None))

neg_frac = np.mean([r["delta_meas"] < 0 for r in rows])
sign_match = np.mean([r["sign_ok"] for r in rows])
dm = np.array([r["d_mid_over_d0"] for r in rows])
print(f"40 点验证：")
print(f"  δ_meas<0 比例：{neg_frac:.2f}（理论：恒负；正号行应为拟合伪影）")
print(f"  符号一致率（δ_meas vs δ_pred）：{sign_match:.2f}")
print(f"  d_mid/d₀：中位 {np.median(dm):.3f}，IQR [{np.percentile(dm,25):.3f}, {np.percentile(dm,75):.3f}]")
# δ 量级对比（仅符号一致且两者皆负的行取 |log10 比值|）
ok = [r for r in rows if r["delta_meas"] < 0]
lr = np.abs(np.log10(np.abs([r["delta_ratio"] for r in ok])))
print(f"  δ 量级吻合：|log10(δ_meas/δ_pred)| 中位 {np.median(lr):.2f}（0=完美，0.5=差3倍）")
print(f"\nδ_meas>0 的行的参数（拟合伪影画像）：")
for r in rows:
    if r["delta_meas"] >= 0:
        print(f"  g={r['g']} σ={r['sigma']} λ={r['lam']} u0={r['u0']:.2f} "
              f"gamma={r['gamma']:.3f} δ_meas={r['delta_meas']:.2e}")
out = dict(experiment="推导笔记验证 v0.1", date="2026-12-12",
           neg_frac=float(neg_frac), sign_match=float(sign_match),
           d_mid_over_d0_median=float(np.median(dm)),
           delta_log10_absdiff_median=float(np.median(lr)), rows=rows)
json.dump(out, open(os.path.join(HERE, "sr_derivation_check.json"), "w",
                    encoding="utf-8"), ensure_ascii=False, indent=2)
print("\nwritten: sr_derivation_check.json")
