# -*- coding: utf-8 -*-
"""
CONJ-0003 玩具反例自动搜索 v0.2（结构化通道扫描）
=================================================
设计思想：手造反例（CE-1~6/CE-4b，见 sr_sweep.py）只覆盖了猜想到的失效模式。
本脚本把"衰老从哪个通道进入系统"参数化，系统搜索
  「核显著收缩 但 仅观测 X 的 AC1 不追踪」
的配置——即弱形式的自动证伪器。

通道矩阵（衰老进入系统的五种路径，每种 4 档强度）：
  A 产生漂移   na(a) = ETA·a                    【机制1·阳性对照，已知耦合】
  B 边界移动   XC(a) = 17 − c·a                 【CE-4b 类，已知断裂】
  C 磨损加速   γ(a) = γ0·(1 + k·a)              【译码器加速损耗，间接耦合】
  D 噪声增长   ε(a) = ε0·(1 + m·a)              【机制2！纯 σ 通道——OU 理论预言
                                                 AC1 对 σ 不敏感 → 可能断裂；
                                                 直接关联 CAND-0013 鸟/人分型】
  E 清除衰减   NU(a) = NU0·(1 − q·a)            【机制1·λ 直接衰减，阳性对照】

每个（通道 × 强度）配置在 4 个年龄切片上算：
  核面积（0.99 存活掩码，含该通道的龄变参数）+ 仅观测 X 的 AC1。
判决指标：
  shrinkage = 1 − kernel_frac(a_max)/kernel_frac(a_min)   （核缩了多少）
  coupling  = −Spearman(kernel_frac, AC1)                  （AC1 跟没跟）
  真反例候选：shrinkage ≥ 0.3 且 coupling ≤ 0.5

输出：sr_cesearch_results.json + sr_cesearch_fig.png + 终端摘要
"""
import json
import time
import numpy as np
from scipy.stats import spearmanr

rng = np.random.default_rng(20261213)

ETA = 0.15; BETA = 0.27; KAPPA = 1.1; DAY = 1.0
NU0 = 0.27; GAMMA0 = 0.005; RHO = 0.01; R0 = 1.0
UMAX = 0.10; H = 365
XC0 = 17.0

NX, NR = 220, 42
XS = np.linspace(0.0, XC0 * 0.999, NX)
RS = np.linspace(0.0, 1.2, NR)
dX = XS[1] - XS[0]; dR = RS[1] - RS[0]
XX, RR = np.meshgrid(XS, RS)
GH_x, GH_w = np.polynomial.hermite_e.hermegauss(5)
GH_w = GH_w / GH_w.sum()

AGES = [0.3, 0.8, 1.2, 1.5]


def channel_params(channel, k, a):
    """返回该年龄切片下的 (na, xc, eps, gamma, nu)。"""
    na = ETA * 0.8          # 默认固定在中年水平（通道外的龄变关闭）
    xc, eps, gamma, nu = XC0, 0.14, GAMMA0, NU0
    if channel == "A":
        na = ETA * a
    elif channel == "B":
        xc = XC0 - k * a
    elif channel == "C":
        gamma = GAMMA0 * (1 + k * a)
    elif channel == "D":
        eps = 0.14 * (1 + k * a)
    elif channel == "E":
        nu = NU0 * max(1 - k * a, 0.05)
    return na, xc, eps, gamma, nu


def kernel_frac(channel, k, a):
    na, xc, eps, gamma, nu = channel_params(channel, k, a)
    noise = eps * np.sqrt(DAY) * GH_x
    S = np.ones((NR, NX))
    for _ in range(H):
        Sn = np.zeros((NR, NX))
        for w, nz in zip(GH_w, noise):
            best = np.zeros((NR, NX))
            for u in (0.0, UMAX):
                rem = (nu * RR + u) * XX / (KAPPA + XX)
                x1 = XX + (na - rem) * DAY + nz
                r1 = RR + (-gamma * RR * XX / (KAPPA + XX) + RHO * (R0 - RR)) * DAY
                x1r = np.maximum(x1, 0.0)
                xi = np.clip(np.round(x1r / dX).astype(int), 0, NX - 1)
                ri = np.clip(np.round(r1 / dR).astype(int), 0, NR - 1)
                ok = (x1 < xc) & (r1 >= 0.0) & (r1 <= 1.2)
                best = np.maximum(best, np.where(ok, S[ri, xi], 0.0))
            Sn += w * best
        if np.abs(Sn - S).max() < 1e-12:
            S = Sn
            break
        S = Sn
    return float((S >= 0.99).mean())


def ac1_X(channel, k, a, n=24, days=300):
    na, xc, eps, gamma, nu = channel_params(channel, k, a)
    x = np.full(n, min(na * KAPPA / max(BETA - na, 1e-9), XC0 * 0.5))
    r = np.full(n, R0)
    xs = np.empty((n, days))
    for t in range(days):
        rem = nu * r * x / (KAPPA + x)
        x = np.maximum(x + (na - rem) * DAY + eps * np.sqrt(DAY) * rng.standard_normal(n), 0.0)
        r = np.clip(r + (-gamma * r * x / (KAPPA + x) + RHO * (R0 - r)) * DAY, 0.0, 1.2)
        xs[:, t] = x
    return float(np.mean([np.corrcoef(tr[:-1], tr[1:])[0, 1] for tr in xs]))


CHANNELS = {
    "A": ("产生漂移 ηa（机制1 阳性对照）", [0.0]),          # k 无用，单点
    "B": ("边界移动 XC−c·a（CE-4b 类）",   [2.0, 4.0, 8.0, 12.0]),
    "C": ("磨损加速 γ(1+k·a)",             [0.5, 1.0, 2.0, 4.0]),
    "D": ("噪声增长 ε(1+m·a)（机制2）",    [0.3, 0.6, 1.0, 1.5]),
    "E": ("清除衰减 NU(1−q·a)（λ 通道）",  [0.1, 0.2, 0.35, 0.5]),
}

t0 = time.time()
results = []
for ch, (desc, ks) in CHANNELS.items():
    for k in ks:
        fr = [kernel_frac(ch, k, a) for a in AGES]
        ac = [ac1_X(ch, k, a) for a in AGES]
        shrink = 1.0 - fr[-1] / max(fr[0], 1e-12)
        try:
            sp = float(spearmanr(fr, ac).statistic)
        except Exception:
            sp = float("nan")
        coupling = -sp if sp == sp else float("nan")
        verdict = ("真反例候选" if (shrink >= 0.3 and (coupling != coupling or coupling <= 0.5))
                   else ("桥成立" if coupling > 0.9 else "灰区"))
        results.append(dict(channel=ch, desc=desc, k=k, ages=AGES,
                            kernel_frac=[round(v, 4) for v in fr],
                            ac1=[round(v, 4) for v in ac],
                            shrinkage=round(shrink, 4),
                            coupling=(None if coupling != coupling else round(coupling, 4)),
                            verdict=verdict))
        print(f"[{time.time()-t0:6.1f}s] {ch} k={k:<5} 缩={shrink:+.3f} "
              f"coupling={coupling if coupling==coupling else float('nan'):+.3f} → {verdict}",
              flush=True)

out = dict(experiment="CONJ-0003 反例自动搜索 v0.2", date="2026-12-12",
           judge="真反例候选 = 核收缩≥30% 且 |Spearman|≤0.5",
           grid=(NX, NR), ages=AGES, H=H, results=results,
           runtime_s=round(time.time() - t0, 1))
with open("registry/conjectures/assets/CONJ-0003/sr_cesearch_results.json", "w",
          encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

# ---------- 图 ----------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False

fig, ax = plt.subplots(1, 2, figsize=(13, 5))
cmap = {"A": "steelblue", "B": "crimson", "C": "darkorange", "D": "purple", "E": "seagreen"}
for r in results:
    c = cmap[r["channel"]]
    coup = r["coupling"] if r["coupling"] is not None else 0.0
    ax[0].scatter(r["shrinkage"], coup, s=70, color=c, alpha=0.8)
    ax[0].annotate(r["channel"], (r["shrinkage"], coup), fontsize=9,
                   xytext=(4, 4), textcoords="offset points")
ax[0].axvline(0.3, ls="--", color="gray", alpha=0.5)
ax[0].axhline(0.5, ls="--", color="gray", alpha=0.5)
ax[0].axhline(0.9, ls=":", color="seagreen", alpha=0.6)
ax[0].set_xlabel("核收缩幅度 shrinkage"); ax[0].set_ylabel("耦合度 coupling = −Spearman")
ax[0].set_title("通道 × 强度：判决平面（右下象限 = 真反例区）")
for ch, (desc, _) in CHANNELS.items():
    ax[0].scatter([], [], color=cmap[ch], label=f"{ch} {desc.split('（')[0]}")
ax[0].legend(fontsize=8, loc="upper left"); ax[0].grid(alpha=0.3)

for r in results:
    if r["channel"] in ("A", "B", "D", "E"):
        ax[1].plot(r["ages"], r["kernel_frac"], "o-", color=cmap[r["channel"]], alpha=0.6)
        ax[1].plot(r["ages"], [v / 2 for v in r["ac1"]], "s--", color=cmap[r["channel"]], alpha=0.4)
ax[1].set_xlabel("年龄"); ax[1].set_ylabel("核面积（实线）/ AC1÷2（虚线）")
ax[1].set_title("四通道轨迹对比：实线与虚线脱钩处即反例")
ax[1].grid(alpha=0.3)
fig.tight_layout()
fig.savefig("registry/conjectures/assets/CONJ-0003/sr_cesearch_fig.png", dpi=150)

n_ce = sum(1 for r in results if r["verdict"] == "真反例候选")
print(f"\n真反例候选 {n_ce}/{len(results)}：")
for r in results:
    if r["verdict"] != "桥成立":
        print(f"  {r['channel']} k={r['k']} [{r['desc']}] 缩={r['shrinkage']} "
              f"coupling={r['coupling']} → {r['verdict']}")
