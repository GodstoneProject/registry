# -*- coding: utf-8 -*-
"""
CONJ-0003 判别实验 v0.1：SR 动力学上的可行性核计算
=================================================
基础模型：Karin et al. 2019 (Nat. Commun. 10:5495) 的 SR 模型
  dX = (η·a - β·X/(κ+X)) dt + ε dW     （X=衰老细胞丰度, a=年龄(年), t 单位=天）
  死亡 = X 首达 X_C。
参数（小鼠，原文最大似然值）：η=0.15 /day/yr, β=0.27 /day, κ=1.1, ε=0.14, X_C=17。

两段实验：
  Stage 1（1-D，测量通道验证）：
    解析不动点 X_u(a) = ηa·κ/(β-ηa)（ηa<β 时稳定）；
    核裕度 m(a) = X_C - X_u(a)（最坏情形噪声带修正）；
    理论恢复率 λ(a) = βκ/(κ+X_u(a))²；
    蒙特卡洛扰动实验测经验恢复时间/AC1/方差，
    检验"经验 CSD 指标 ⟹ 核裕度"反问题的单调性（1-D 下预期成立——价值在
    验证管线 + 量化反演误差，非验证猜想本身）。
  Stage 2（2-D，判别实验本体）：
    玩具身体双室：X=损伤, R=修复资源（译码器）。
    dX = (ηa - νR·X/(κ+X))dt + εdW（最坏情形噪声带 ±nb）
    dR = (-γ·R·X/(κ+X) + ρ(R0-R))dt     （修复机器被自身负荷磨损——Daly 式译码器损伤）
    控制 u∈[0,u_max]：senolytic 式外源清除增益。
    网格值迭代算各年龄切片的可行性核（有限时域 H），
    检验：只观测 X 的 CSD 指标是否追踪真正的核面积/边界——
    猜想在此处可能失败（二维几何非平凡）。
输出：sr_kernel_results.json + sr_kernel_fig.png + 终端摘要
"""
import json
import numpy as np

rng = np.random.default_rng(20261212)

# ---------- Karin 2019 小鼠参数 ----------
ETA = 0.15      # /day/yr 产生率随龄斜率
BETA = 0.27     # /day 最大清除率
KAPPA = 1.1     # 半饱和点
EPS = 0.14      # 噪声幅度 /day^0.5
XC = 17.0       # 死亡阈值
DAY = 1.0       # dt（天），与原文一致
YR = 365.0

# ---------- Stage 1：1-D 解析 + 蒙特卡洛 ----------
def Xu(a):
    na = ETA * a
    return na * KAPPA / (BETA - na) if na < BETA else np.inf

def lam(a):
    x = Xu(a)
    return BETA * KAPPA / (KAPPA + x) ** 2 if np.isfinite(x) else 0.0

def margin(a, nb):
    x = Xu(a)
    return XC - x - nb if np.isfinite(x) else -np.inf

AGES = [0.3, 0.6, 0.9, 1.1, 1.3, 1.45, 1.55, 1.62]
NB1 = 2.0 * EPS * np.sqrt(DAY)   # 最坏情形噪声带（2σ）

def simulate_stationary(a, days=365, x0=None, n=40):
    """准稳态轨迹：返回 (n × days) 的 X 序列（反射边界 X>=0）。"""
    na = ETA * a
    x = np.full(n, Xu(a) if x0 is None else x0)
    out = np.empty((n, days))
    for t in range(days):
        drift = na - BETA * x / (KAPPA + x)
        x = x + drift * DAY + EPS * np.sqrt(DAY) * rng.standard_normal(n)
        x = np.maximum(x, 0.0)
        out[:, t] = x
    return out

def recovery_time(a, pulse=2.0, reps=120, maxdays=250):
    """扰动实验：稳态 + pulse，测回到稳态+10% 带内的天数。"""
    na = ETA * a
    xu = Xu(a)
    ts = []
    for _ in range(reps):
        x = xu + pulse
        for t in range(1, maxdays + 1):
            x += (na - BETA * x / (KAPPA + x)) * DAY + EPS * np.sqrt(DAY) * rng.standard_normal()
            x = max(x, 0.0)
            if x <= xu * 1.1 + 1e-9:
                ts.append(t)
                break
    return float(np.median(ts)) if ts else float("nan")

s1 = []
for a in AGES:
    xu, la, mg = Xu(a), lam(a), margin(a, NB1)
    if not np.isfinite(xu):
        continue
    trajs = simulate_stationary(a)
    var = float(trajs.var())
    ac1 = float(np.mean([np.corrcoef(tr[:-1], tr[1:])[0, 1] for tr in trajs]))
    rt = recovery_time(a)
    s1.append(dict(age=a, X_u=xu, lambda_theory=la, tau_theory=1.0 / la,
                   margin=mg, var_emp=var, ac1_emp=ac1, tau_emp=rt))

from scipy.stats import spearmanr  # noqa: E402  (scipy 不可用则退化为皮尔逊)
m_arr = np.array([r["margin"] for r in s1])
s1_stats = dict(
    spearman_margin_vs_tau_emp=float(spearmanr(m_arr, [r["tau_emp"] for r in s1]).statistic),
    spearman_margin_vs_ac1=float(spearmanr(m_arr, [r["ac1_emp"] for r in s1]).statistic),
    spearman_margin_vs_var=float(spearmanr(m_arr, [r["var_emp"] for r in s1]).statistic),
    tau_theory_vs_emp=[(r["age"], round(r["tau_theory"], 1), round(r["tau_emp"], 1)) for r in s1],
)

# ---------- Stage 2：2-D 玩具身体核计算 ----------
NU = 0.27       # /day：R=1 时复现 Karin 的 β
GAMMA = 0.005   # 译码器磨损系数 /day
RHO = 0.01      # 修复资源再生率 /day
R0 = 1.0        # 年轻基线
UMAX = 0.10     # 外源清除增益上限 /day
H = 365         # 有限时域（天）

NX, NR = 340, 60
XS = np.linspace(0.0, XC * 0.999, NX)      # 核内部网格（不含死亡线）
RS = np.linspace(0.0, 1.2, NR)
dX, dR = XS[1] - XS[0], RS[1] - RS[0]
XX, RR = np.meshgrid(XS, RS)               # 形状 (NR, NX)

# 噪声离散化：5 点 Gauss-Hermite 求积（期望口径的随机可行性核，
# 避免最坏情形带逐日累积成系统性漂移——那是 DP 的形式缺陷）
GH_x, GH_w = np.polynomial.hermite_e.hermegauss(5)
GH_w = GH_w / GH_w.sum()
NOISE = EPS * np.sqrt(DAY) * GH_x          # 5 个噪声节点

def kernel_2d(a):
    """准静态年龄切片：随机可行性核 S(s)=P(365 天内存活 | 最优控制)，
    向后 Bellman 期望迭代；返回 (存活概率场, 0.99-核掩码)。"""
    na = ETA * a
    S = np.ones((NR, NX))                  # 终端：X < X_C 全体存活
    for _ in range(H):
        Sn = np.zeros((NR, NX))
        for w, nz in zip(GH_w, NOISE):
            best = np.zeros((NR, NX))
            for u in (0.0, UMAX):
                rem = (NU * RR + u) * XX / (KAPPA + XX)
                x1 = XX + (na - rem) * DAY + nz
                r1 = RR + (-GAMMA * RR * XX / (KAPPA + XX) + RHO * (R0 - RR)) * DAY
                x1r = np.maximum(x1, 0.0)              # X<0 非死亡：反射边界（同 Karin 原文）
                xi = np.clip(np.round(x1r / dX).astype(int), 0, NX - 1)
                ri = np.clip(np.round(r1 / dR).astype(int), 0, NR - 1)
                ok = (x1 < XC) & (r1 >= 0.0) & (r1 <= 1.2)
                val = np.where(ok, S[ri, xi], 0.0)
                best = np.maximum(best, val)
            Sn += w * best
        if np.abs(Sn - S).max() < 1e-12:
            S = Sn
            break
        S = Sn
    return S, S >= 0.99

s2 = []
for a in [0.3, 0.6, 0.9, 1.1, 1.3, 1.5]:
    S, K = kernel_2d(a)
    frac = float(K.mean())
    # 观测侧：在同一 a 下模拟 2-D 动力学（R 慢变量），只测 X 的 CSD 指标
    na = ETA * a
    n, days = 30, 365
    x = np.full(n, min(Xu(a), XC * 0.5))
    r = np.full(n, R0)
    xs = np.empty((n, days))
    for t in range(days):
        rem = NU * r * x / (KAPPA + x)
        x = np.maximum(x + (na - rem) * DAY + EPS * np.sqrt(DAY) * rng.standard_normal(n), 0.0)
        r = np.clip(r + (-GAMMA * r * x / (KAPPA + x) + RHO * (R0 - r)) * DAY, 0.0, 1.2)
        xs[:, t] = x
    ac1 = float(np.mean([np.corrcoef(tr[:-1], tr[1:])[0, 1] for tr in xs]))
    s2.append(dict(age=a, kernel_frac=frac, ac1_X_only=ac1,
                   Xmean=float(xs[:, -30:].mean()), Rmean=float(r.mean())))

s2_stats = dict(
    spearman_kernelfrac_vs_ac1=float(spearmanr([r["kernel_frac"] for r in s2],
                                               [r["ac1_X_only"] for r in s2]).statistic),
    table=[(r["age"], round(r["kernel_frac"], 4), round(r["ac1_X_only"], 4),
            round(r["Rmean"], 3)) for r in s2],
)

# ---------- 汇总 ----------
verdict = []
verdict.append("Stage1(1-D)：经验 CSD 指标与核裕度的 Spearman 相关见 s1_stats；"
               "1-D 下反问题预期成立（单变量几何平凡），价值在管线验证。")
verdict.append("Stage2(2-D)：核面积随龄收缩 vs 仅观测 X 的 AC1——相关强度决定弱形式在"
               "非平凡几何下的命运；若 AC1 不追踪核面积，弱形式适用域需限定。")

out = dict(experiment="CONJ-0003 判别实验 v0.1", date="2026-12-12",
           params_1d=dict(eta=ETA, beta=BETA, kappa=KAPPA, eps=EPS, XC=XC, noise_band=NB1),
           params_2d=dict(nu=NU, gamma=GAMMA, rho=RHO, R0=R0, umax=UMAX, H=H,
                          grid=(NX, NR), noise="5点Gauss-Hermite期望口径"),
           stage1_rows=s1, stage1_stats=s1_stats,
           stage2_rows=s2, stage2_stats=s2_stats, verdict=verdict)

with open("registry/conjectures/assets/CONJ-0003/sr_kernel_results.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

# ---------- 图 ----------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False

fig, ax = plt.subplots(1, 3, figsize=(15, 4.5))
ag = [r["age"] for r in s1]
ax[0].plot(ag, [r["margin"] for r in s1], "o-", label="核裕度 m(a)")
ax[0].set_ylabel("核裕度"); ax[0].set_xlabel("年龄（年）"); ax[0].legend()
ax[0].set_title("Stage 1：核裕度随龄收缩")
ax[1].plot(ag, [r["tau_theory"] for r in s1], "s-", label="理论 1/λ(a)")
ax[1].plot(ag, [r["tau_emp"] for r in s1], "o--", label="蒙特卡洛恢复时间")
ax[1].set_ylabel("恢复时间（天）"); ax[1].set_xlabel("年龄（年）"); ax[1].legend()
ax[1].set_title("CSD：恢复时间发散")
ag2 = [r["age"] for r in s2]
ax[2].plot(ag2, [r["kernel_frac"] for r in s2], "o-", label="2-D 核面积占比")
ax[2].set_ylabel("核面积占比"); ax[2].set_xlabel("年龄（年）")
ax2 = ax[2].twinx()
ax2.plot(ag2, [r["ac1_X_only"] for r in s2], "s--", color="crimson", label="仅观测 X 的 AC1")
ax2.set_ylabel("AC1", color="crimson")
ax[2].set_title("Stage 2：核收缩 vs CSD 指标")
h1, l1 = ax[2].get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax[2].legend(h1 + h2, l1 + l2, loc="best")
fig.tight_layout()
fig.savefig("registry/conjectures/assets/CONJ-0003/sr_kernel_fig.png", dpi=150)

print(json.dumps(dict(stage1_stats=s1_stats, stage2=s2_stats), ensure_ascii=False, indent=1))
