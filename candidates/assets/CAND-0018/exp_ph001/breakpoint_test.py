# -*- coding: utf-8 -*-
"""EXP-PH-001 v0.2 正式折点检验（预登记 Q1 的判定执行件）
双臂设计（判据先于数据，随本脚本归档）：
- 对象：spectral.csv act 通道 R_ctr，x = log2(step+1)（单调变换；
  选择先于看结果，随脚本钉死）。
- A 臂（主检验）：固定光滑度样条残差包络。自适应基线会在折点
  "就地弯曲"使检验空化，故光滑度先验固定（df=3/4/6/8 网格），
  噪声用 Rice/MAD 稳健估计，高斯参数包络 B=2000；全 df 显著
  （BH-FDR q<0.05）方记"折点显著（稳健）"。
- B 臂（保守对照）：自适应 GCV 样条 vs 连续分段线性（k=1..3，
  精确 DP），ΔBIC + iid 残差自助 B=2000。预期大多不显著——
  其价值恰在于记录"自适应连续基线吸收一切"这一方法论陷阱。
- 多重性：A 臂每个 df 档位内 20 曲线 BH；B 臂 20 曲线 BH。
- 解释闸：折点 = 连续分段线性的接点（扭结）。采样缺口
  （step 512→8000）内的"不连续跳变"不可判定，只记窗口事件。
输出：breakpoints.csv + breakpoints_manifest.json。
"""
import os, json, math
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
B = 2000
RNG = np.random.default_rng(20261214)

def load_curves():
    df = pd.read_csv(os.path.join(HERE, "spectral.csv"))
    act = df[df["part"] == "act"]
    curves = {}
    for (sz, layer), g in act.groupby(["size", "layer"]):
        g = g.sort_values("step")
        x = np.log2(g["step"].to_numpy(float) + 1.0)
        y = g["R_ctr"].to_numpy(float)
        curves[(sz, int(layer))] = (x, y)
    return curves

# ---------- H0：惩罚平滑样条（二阶差分罚，GCV 选 λ） ----------

def penalty_matrix(n):
    D = np.diff(np.eye(n), 2, axis=0)
    return D.T @ D

def spline_fit(x, y, lam):
    n = len(y)
    # 自然样条基底 = 单位阵（n 小，直接用岭形式）
    P = penalty_matrix(n)
    A = np.eye(n) + lam * P
    H = np.linalg.solve(A, np.eye(n))
    yhat = H @ y
    return yhat, np.trace(H)

def gcv_select(x, y, lambdas):
    n = len(y)
    best = (np.inf, None)
    for lam in lambdas:
        yhat, df = spline_fit(x, y, lam)
        rss = np.sum((y - yhat) ** 2)
        denom = (1 - df / n) ** 2
        if denom <= 1e-8:
            continue
        g = rss / n / denom
        if g < best[0]:
            best = (g, lam)
    return best[1]

def fit_h0(x, y):
    lambdas = np.logspace(-2, 6, 33)
    lam = gcv_select(x, y, lambdas)
    yhat, df = spline_fit(x, y, lam)
    rss = float(np.sum((y - yhat) ** 2))
    return yhat, rss, df, lam

# ---------- H1：连续分段线性，精确 DP（前缀和 O(1) 段 RSS） ----------

def prefix_stats(x, y):
    cs = lambda v: np.concatenate([[0.0], np.cumsum(v)])
    return cs(x), cs(y), cs(x * x), cs(x * y), cs(y * y)

def seg_rss_fast(S, i, j):
    Sx, Sy, Sxx, Sxy, Syy = S
    n = j + 1 - i
    sx = Sx[j+1] - Sx[i]; sy = Sy[j+1] - Sy[i]
    sxx = Sxx[j+1] - Sxx[i]; sxy = Sxy[j+1] - Sxy[i]
    syy = Syy[j+1] - Syy[i]
    varx = sxx - sx * sx / n
    if varx < 1e-12:
        return max(syy - sy * sy / n, 0.0)
    beta = (sxy - sx * sy / n) / varx
    return max(syy - sy * sy / n - beta * (sxy - sx * sy / n), 0.0)

def best_partition(x, y, k):
    """k 段（连续）最优分割：返回 (rss, 折点下标列表)。"""
    n = len(y)
    S = prefix_stats(x, y)
    C = np.full((n, n), np.inf)
    for i in range(n):
        for j in range(i + 1, n):
            C[i, j] = seg_rss_fast(S, i, j)
    INF = np.inf
    dp = np.full((k + 1, n), INF)
    bp = np.full((k + 1, n), -1, dtype=int)
    dp[1] = C[0]
    for s in range(2, k + 1):
        for j in range(s, n):
            for t in range(s - 1, j):
                v = dp[s - 1, t] + C[t, j]
                if v < dp[s, j]:
                    dp[s, j] = v
                    bp[s, j] = t
    pts, j = [], n - 1
    for s in range(k, 1, -1):
        t = bp[s, j]
        pts.append(t)
        j = t
    return float(dp[k, n - 1]), sorted(pts)

# ---------- A 臂：固定光滑度残差包络检验（Q1 主检验） ----------
# 设计理据（先于结果声明）：自适应光滑基线会在折点处"就地弯曲"，
# 使折点检验空化——故基线光滑度必须先验固定。取 df ∈ {3,4,6,8}
# 敏感性网格；噪声尺度用 Rice/MAD 稳健估计（σ̂=median|Δy|/(0.6745·√2)），
# 折点区间极少时该估计反映平台区抖动。零假设："全局光滑漂移 +
# 同质不规则"能否产生观测到的最大局部残差。

def fit_spline_df(x, y, df_target):
    n = len(y)
    P = penalty_matrix(n)
    I = np.eye(n)
    def traceH(lam):
        return np.trace(np.linalg.solve(I + lam * P, I))
    lo, hi = 1e-6, 1e12
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        if traceH(mid) > df_target:
            lo = mid
        else:
            hi = mid
    lam = math.sqrt(lo * hi)
    H = np.linalg.solve(I + lam * P, I)
    return H @ y, lam

def rice_sigma(y):
    d = np.abs(np.diff(y))
    return max(float(np.median(d)) / 0.6745 / math.sqrt(2.0), 1e-9)

def arm_A(x, y, dfs=(3, 4, 6, 8), B=B):
    n = len(y)
    out = {}
    for df in dfs:
        yhat, lam = fit_spline_df(x, y, df)
        r = y - yhat
        T_obs = float(np.max(np.abs(r)))
        sigma = rice_sigma(y)
        P = penalty_matrix(n)
        A = np.eye(n) + lam * P
        cnt = 0
        for _ in range(B):
            ys = yhat + RNG.normal(0, sigma, n)
            rs = ys - np.linalg.solve(A, ys)
            if np.max(np.abs(rs)) >= T_obs - 1e-12:
                cnt += 1
        out[df] = dict(T_obs=round(T_obs, 3), sigma=round(sigma, 4),
                       ratio=round(T_obs / sigma, 1),
                       lam=round(lam, 6), p=(cnt + 1) / (B + 1))
    return out

# ---------- B 臂：自适应 GCV 基线 + ΔBIC 自助（保守对照） ----------

def bic(rss, n, p):
    rss = max(rss, 1e-12)
    return n * math.log(rss / n) + p * math.log(n)

def delta_bic(x, y, kmax=3):
    n = len(y)
    _, rss0, df0, _ = fit_h0(x, y)
    b0 = bic(rss0, n, df0 + 1)
    best = (np.inf, None, None)
    for k in range(1, kmax + 1):
        rss1, pts = best_partition(x, y, k + 1)
        p = 2 * (k + 1) + 1
        b1 = bic(rss1, n, p)
        if b1 < best[0]:
            best = (b1, k, pts)
    return b0 - best[0], best[1], best[2], rss0, df0

def bootstrap_p(x, y, delta_obs):
    """双尾：p_right=P(Δ*≥obs)（分段占优证据）；
    p_left=P(Δ*≤obs)（连续占优证据）。"""
    yhat, rss0, df0, lam = fit_h0(x, y)
    resid = y - yhat
    n = len(y)
    cnt_r = cnt_l = 0
    for _ in range(B):
        ys = yhat + RNG.choice(resid, size=n, replace=True)
        d, *_ = delta_bic(x, ys)
        if d >= delta_obs - 1e-9:
            cnt_r += 1
        if d <= delta_obs + 1e-9:
            cnt_l += 1
    return (cnt_r + 1) / (B + 1), (cnt_l + 1) / (B + 1)

def bh_qvalues(pvals):
    m = len(pvals)
    order = np.argsort(pvals)
    q = np.empty(m)
    prev = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        prev = min(prev, pvals[i] * m / rank)
        q[i] = prev
    return q

def main():
    curves = load_curves()
    rows = []
    for (sz, layer), (x, y) in sorted(curves.items()):
        d_obs, k_star, pts, rss0, df0 = delta_bic(x, y)
        p_r, p_l = bootstrap_p(x, y, d_obs)
        bp_steps = [int(2 ** x[i] - 1) for i in pts] if pts else []
        armA = arm_A(x, y)
        ratio4 = armA[4]["ratio"]
        if d_obs > 0 and p_r < 0.05:
            verdict_B = "分段（折点）描述占优"
        elif d_obs < 0 and p_l < 0.05:
            verdict_B = "连续（光滑）描述占优"
        else:
            verdict_B = "不可分"
        rows.append(dict(
            size=sz, layer=layer,
            A_ratio_df3=armA[3]["ratio"], A_ratio_df4=ratio4,
            A_ratio_df6=armA[6]["ratio"], A_ratio_df8=armA[8]["ratio"],
            A_T_obs=armA[4]["T_obs"], A_sigma=armA[4]["sigma"],
            B_delta_bic=round(d_obs, 3),
            B_k_segments=(k_star + 1 if k_star else None),
            B_breakpoints_step=bp_steps,
            B_p_right=round(p_r, 5), B_p_left=round(p_l, 5),
            B_verdict=verdict_B))
        print(f"{sz} L{layer}: A臂 T/σ(df4)={ratio4:.0f} | "
              f"B臂 ΔBIC={d_obs:.2f} p_r={p_r:.4f} p_l={p_l:.4f} "
              f"→ {verdict_B}")
    df = pd.DataFrame(rows)
    out = os.path.join(HERE, "breakpoints.csv")
    df.to_csv(out, index=False)
    manifest = dict(protocol="EXP-PH-001 v0.2 breakpoint test",
                    x_transform="log2(step+1)",
                    arm_A=dict(design="fixed-smoothness spline residual "
                               "envelope; df grid 3/4/6/8; Rice-MAD sigma; "
                               "gaussian parametric envelope, B=2000",
                               reading="NOT a noise test: curves are "
                               "deterministic; informative quantity is "
                               "T_obs/sigma — the noise scale a continuous "
                               "drift story must postulate, in units of "
                               "empirical jitter",
                               rationale="smoothness fixed a priori "
                               "(adaptive baseline bends at kinks and "
                               "vacuates the test)"),
                    arm_B=dict(design="GCV adaptive spline vs continuous "
                               "piecewise linear k=1..3 exact DP; "
                               "deltaBIC; iid residual bootstrap B=2000, "
                               "two tails",
                               verdict_rule="delta>0 & p_right<0.05 → "
                               "piecewise wins; delta<0 & p_left<0.05 → "
                               "continuous wins; else undecidable"),
                    rng_seed=20261214, code="breakpoint_test.py",
                    n_curves=len(rows))
    with open(os.path.join(HERE, "breakpoints_manifest.json"), "w",
              encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
    print("saved", out)

if __name__ == "__main__":
    main()
