# -*- coding: utf-8 -*-
"""
CONJ-0003 参数扫描 + 反例搜索 v0.1
==================================
目的：给 TOY-CONFIRMED 画边界——弱形式（核收缩 ⟺ 仅观测 X 的 AC1 上升）
在玩具身体的参数空间里哪里成立、哪里失效、哪类几何必然失效。

A. 参数扫描：γ（译码器磨损）× ρ（修复再生）× u_max（干预上限）× ε（噪声）
   各 3 档 = 81 点；每点算 4 个年龄切片的核面积轨迹 + 仅观测 X 的 AC1 轨迹，
   记 Spearman(kernel_frac, AC1)。判级：≤ −0.9 CONFIRMED 区，
   (−0.9, −0.5] 过渡区，> −0.5 失效区。

B. 反例搜索（证伪优先，登记处纪律）：
   CE-1 特异性对照：ETA=0（无衰老）→ 核应静止且 AC1 应平；
        若 AC1 仍升 = 管线伪影，全部结论作废。
   CE-2 σ 饱和：ε 放大 4 倍 → AC1 是否饱和脱钩。
   CE-3 σ 饥饿：ε≈0.03 → AC1 估计是否退化（测量学边界）。
   CE-4 正交轴反例（构造性）：X 的清除与 R 解耦（NU·R→NU·R0 常数），
        死亡约束加 R≤0.15，ETA=0 → 核沿 R 轴收缩而 X 动力学静止；
        若 AC1 不升而核缩 = 弱形式在此几何下不成立（预期如此——
        这定义适用域：收缩必须耦合进观测通道的恢复力）。
   CE-5 准静态破坏：γ=0.05（核在观测窗口内塌缩）。
   CE-6 无干预：u_max=0，核=纯生存核，检验控制变量角色。

输出：sr_sweep_results.json + 终端摘要
"""
import json
import time
import numpy as np
from scipy.stats import spearmanr

rng = np.random.default_rng(20261212)

# ---------- Karin 2019 小鼠基线参数 ----------
ETA = 0.15; BETA = 0.27; KAPPA = 1.1; XC = 17.0
DAY = 1.0
NU = 0.27
R0 = 1.0
H = 365

# 扫描用降分辨率网格（保趋势、省 3 倍时间）
NX, NR = 220, 42
XS = np.linspace(0.0, XC * 0.999, NX)
RS = np.linspace(0.0, 1.2, NR)
dX = XS[1] - XS[0]; dR = RS[1] - RS[0]
XX, RR = np.meshgrid(XS, RS)

GH_x, GH_w = np.polynomial.hermite_e.hermegauss(5)
GH_w = GH_w / GH_w.sum()

AGES = [0.3, 0.8, 1.2, 1.5]


def kernel_2d(a, eta=ETA, eps=0.14, gamma=0.005, rho=0.01, umax=0.10,
              decouple_R=False, r_floor=None):
    """准静态年龄切片的随机可行性核（0.99 掩码面积占比）。
    decouple_R=True 时 X 的清除用常数 NU*R0（切断 R→X 耦合，CE-4 专用）；
    r_floor 非 None 时追加死亡约束 R ≤ r_floor（CE-4 专用）。"""
    na = eta * a
    noise = eps * np.sqrt(DAY) * GH_x
    S = np.ones((NR, NX))
    for _ in range(H):
        Sn = np.zeros((NR, NX))
        for w, nz in zip(GH_w, noise):
            best = np.zeros((NR, NX))
            for u in ((0.0, umax) if umax > 0 else (0.0,)):
                rem_R = R0 if decouple_R else RR
                rem = (NU * rem_R + u) * XX / (KAPPA + XX)
                x1 = XX + (na - rem) * DAY + nz
                r1 = RR + (-gamma * RR * XX / (KAPPA + XX) + rho * (R0 - RR)) * DAY
                x1r = np.maximum(x1, 0.0)
                xi = np.clip(np.round(x1r / dX).astype(int), 0, NX - 1)
                ri = np.clip(np.round(r1 / dR).astype(int), 0, NR - 1)
                ok = (x1 < XC) & (r1 >= 0.0) & (r1 <= 1.2)
                if r_floor is not None:
                    ok &= (r1 > r_floor)
                best = np.maximum(best, np.where(ok, S[ri, xi], 0.0))
            Sn += w * best
        if np.abs(Sn - S).max() < 1e-12:
            S = Sn
            break
        S = Sn
    return float((S >= 0.99).mean())


def ac1_X(a, eta=ETA, eps=0.14, gamma=0.005, rho=0.01, decouple_R=False,
          n=24, days=300):
    """观测侧：模拟 2-D 动力学，只测 X 的滞后一阶自相关。"""
    na = eta * a
    na_x = na
    x = np.full(n, min(na * KAPPA / max(BETA - na, 1e-9), XC * 0.5))
    r = np.full(n, R0)
    xs = np.empty((n, days))
    for t in range(days):
        rem_R = R0 if decouple_R else r
        rem = NU * rem_R * x / (KAPPA + x)
        x = np.maximum(x + (na_x - rem) * DAY + eps * np.sqrt(DAY) * rng.standard_normal(n), 0.0)
        r = np.clip(r + (-gamma * r * x / (KAPPA + x) + rho * (R0 - r)) * DAY, 0.0, 1.2)
        xs[:, t] = x
    return float(np.mean([np.corrcoef(tr[:-1], tr[1:])[0, 1] for tr in xs]))


def run_point(label, **kw):
    """一个参数点：核面积轨迹 + AC1 轨迹 + Spearman。"""
    fr, ac = [], []
    for a in AGES:
        fr.append(kernel_2d(a, **{k: v for k, v in kw.items()
                                  if k in ("eta", "eps", "gamma", "rho", "umax",
                                           "decouple_R", "r_floor")}))
        ac.append(ac1_X(a, **{k: v for k, v in kw.items()
                              if k in ("eta", "eps", "gamma", "rho", "decouple_R")}))
    sp = float(spearmanr(fr, ac).statistic)
    return dict(label=label, params=kw, ages=AGES,
                kernel_frac=[round(v, 4) for v in fr],
                ac1=[round(v, 4) for v in ac],
                spearman=round(sp, 4))


t0 = time.time()
results = dict(sweep=[], counterexamples=[])

# ---------- A. 参数扫描 ----------
for gamma in (0.002, 0.005, 0.02):
    for rho in (0.003, 0.01, 0.03):
        for umax in (0.0, 0.10, 0.30):
            for eps in (0.07, 0.14, 0.28):
                lab = f"g{gamma}/r{rho}/u{umax}/e{eps}"
                results["sweep"].append(
                    run_point(lab, gamma=gamma, rho=rho, umax=umax, eps=eps))
                el = time.time() - t0
                print(f"[{el:7.1f}s] {lab}  sp={results['sweep'][-1]['spearman']}",
                      flush=True)

# ---------- B. 反例搜索 ----------
ce_specs = [
    ("CE-1 特异性对照 ETA=0",        dict(eta=0.0)),
    ("CE-2 σ 饱和 ε=0.56",           dict(eps=0.56)),
    ("CE-3 σ 饥饿 ε=0.03",           dict(eps=0.03)),
    ("CE-4 正交轴：R 轴收缩不可见",   dict(eta=0.0, decouple_R=True, r_floor=0.15)),
    ("CE-5 准静态破坏 γ=0.05",       dict(gamma=0.05)),
    ("CE-6 无干预 u_max=0",          dict(umax=0.0)),
]
for lab, kw in ce_specs:
    results["counterexamples"].append(run_point(lab, **kw))
    print(f"[{time.time()-t0:7.1f}s] {lab}  sp={results['counterexamples'][-1]['spearman']}",
          flush=True)

# ---------- 判级汇总 ----------
def grade(sp):
    if sp <= -0.9:
        return "CONFIRMED 区"
    if sp <= -0.5:
        return "过渡区"
    return "失效区"

for r in results["sweep"] + results["counterexamples"]:
    r["grade"] = grade(r["spearman"])

n_c = sum(1 for r in results["sweep"] if r["grade"] == "CONFIRMED 区")
n_t = sum(1 for r in results["sweep"] if r["grade"] == "过渡区")
n_f = sum(1 for r in results["sweep"] if r["grade"] == "失效区")
results["summary"] = dict(
    sweep_points=len(results["sweep"]),
    confirmed=n_c, transition=n_t, failed=n_f,
    runtime_s=round(time.time() - t0, 1),
    grid=(NX, NR), ages=AGES, H=H,
    note="判级阈值：Spearman≤-0.9 CONFIRMED；(-0.9,-0.5] 过渡；>-0.5 失效。"
         "4 年龄点 Spearman 粒度粗，边界点需 6 点加密复核。")

with open("registry/conjectures/assets/CONJ-0003/sr_sweep_results.json", "w",
          encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(json.dumps(results["summary"], ensure_ascii=False, indent=1))
print("\n反例组：")
for r in results["counterexamples"]:
    print(f"  {r['label']}: sp={r['spearman']}  {r['grade']}  "
          f"核={r['kernel_frac']}  AC1={r['ac1']}")
