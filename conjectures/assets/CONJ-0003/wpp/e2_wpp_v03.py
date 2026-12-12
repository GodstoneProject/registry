# -*- coding: utf-8 -*-
"""
E2 v0.3：拐点年龄地图——判别"减速消失"真假
==================================================
问题（E2 报告 §3）：发达国家 δ_late 七十年上升，是
  解释1（真实形态变化：晚年减速减弱）还是
  解释2（窗口混淆：死亡窗右移，固定窗 [60,100) 越来越多覆盖加速段）？
判别量：**拐点年龄** A* = log₁₀mx 局部曲率由正转负的年龄。
  - 解释2 ⇒ A* 随 e₀（出生预期寿命）同步右移，且锚定死亡窗重算的 δ 无趋势；
  - 解释1 ⇒ A* 不动或滞后，锚定窗 δ 仍上升。
方法：每国家年（Total），Savitzy-Golay 平滑 log₁₀mx（30–99 岁段），
  数值二阶导；A* = [45,95] 内曲率由正持续转负的穿越点（线性插值）。
  锚定窗：众数死亡年龄 M（dx 最大组）± 窗 [M−25, M+5]，重算 δ_anchor。
输出：e2_inflection_v03.json + e2_inflection_v03.png + 终端摘要
"""
import json, os
import numpy as np
import pandas as pd
from scipy import stats
from scipy.signal import savgol_filter

HERE = os.path.dirname(os.path.abspath(__file__))
GZ = os.path.join(HERE, "lifetable.csv.gz")
FOCUS = {"SWE": "瑞典", "JPN": "日本", "FRA": "法国", "USA": "美国", "CHN": "中国"}

def inflection_age(ages, y):
    """平滑后二阶导由正转负的穿越年龄；无则 nan。"""
    if len(ages) < 7:
        return np.nan
    ys = savgol_filter(y, window_length=7, polyorder=3)
    curv = np.gradient(np.gradient(ys, ages), ages)
    # 从 45 岁起找第一个"此前为正、此后持续为负"的穿越
    for i in range(1, len(ages) - 2):
        if ages[i] < 45:
            continue
        if ages[i] > 95:
            break
        if curv[i - 1] > 0 and curv[i] <= 0 and np.all(curv[i:i + 3] <= 0):
            f = curv[i - 1] / (curv[i - 1] - curv[i])
            return float(ages[i - 1] + f * (ages[i] - ages[i - 1]))
    return np.nan

def quad_delta(ages, y, lo, hi):
    m = (ages >= lo) & (ages < hi)
    if m.sum() < 5:
        return np.nan
    x, yy = ages[m], y[m]
    A = np.vstack([np.ones_like(x), x, x ** 2]).T
    coef, *_ = np.linalg.lstsq(A, yy, rcond=None)
    return float(coef[2])

def main():
    use = ["Location", "ISO3_code", "Time", "Sex", "AgeGrpStart", "mx", "dx", "ex"]
    df = pd.read_csv(GZ, usecols=use, low_memory=False)
    df["Time"] = pd.to_numeric(df["Time"], errors="coerce")
    df = df.dropna(subset=["Time", "ISO3_code"])
    df["Time"] = df["Time"].astype(int)
    df = df[(df["Sex"] == "Total") & (df["mx"] > 0)]

    rows = []
    for (iso, loc, yr), g in df.groupby(["ISO3_code", "Location", "Time"]):
        g = g.sort_values("AgeGrpStart")
        ag = g["AgeGrpStart"].values.astype(float)
        e0row = g[g["AgeGrpStart"] == 0]
        if not len(e0row):
            continue
        e0 = float(e0row["ex"].iloc[0])
        # 众数死亡年龄（dx 最大组，排除婴儿组）
        gd = g[g["AgeGrpStart"] >= 30]
        if not len(gd):
            continue
        M = float(gd.loc[gd["dx"].idxmax(), "AgeGrpStart"]) + 2.5
        w = g[(g["AgeGrpStart"] >= 30) & (g["AgeGrpStart"] <= 95)]
        if len(w) < 12:
            continue
        ages = w["AgeGrpStart"].values + 2.5
        y = np.log10(w["mx"].values)
        A_star = inflection_age(ages, y)
        d_anchor = quad_delta(ages, y, M - 25, M + 5)
        rows.append(dict(iso=iso, loc=loc, year=int(yr), e0=e0, M=M,
                         A_star=A_star, delta_anchor=d_anchor))
    R = pd.DataFrame(rows).dropna(subset=["A_star"])
    R.to_csv(os.path.join(HERE, "e2_inflection_v03.csv"), index=False)

    rho_e0, p_e0 = stats.spearmanr(R["e0"], R["A_star"])
    # 组内（国家内）A* 与 e0 的相关：控制国家固定效应
    within = []
    for iso, sub in R.groupby("iso"):
        if len(sub) >= 30:
            r_, _ = stats.spearmanr(sub["e0"], sub["A_star"])
            within.append(r_)
    within = np.array(within)
    # A* 是否随时间上升（发达国家子集：e0>70 的近年行）
    recent = R[(R["year"] >= 1990) & (R["e0"] > 70)]
    rho_t, p_t = stats.spearmanr(recent["year"], recent["A_star"])
    # 锚定窗 δ 的时间趋势（若解释2为真，δ_anchor 应无趋势）
    anchor_tr = {}
    for iso in FOCUS:
        sub = R[R["iso"] == iso].dropna(subset=["delta_anchor"])
        if len(sub) >= 30:
            r_, p_ = stats.spearmanr(sub["year"], sub["delta_anchor"])
            anchor_tr[iso] = dict(rho=float(r_), p=float(p_))
    summ = dict(
        n=int(len(R)),
        A_star_median=float(R["A_star"].median()),
        A_star_iqr=[float(R["A_star"].quantile(.25)), float(R["A_star"].quantile(.75))],
        spearman_A_star_vs_e0=dict(rho=float(rho_e0), p=float(p_e0)),
        within_country_rho_median=float(np.median(within)),
        within_country_n=int(len(within)),
        recent_rich_A_star_trend=dict(rho=float(rho_t), p=float(p_t)),
        anchor_delta_trend_by_country=anchor_tr,
        verdict=("解释2（窗口混淆）为主：A* 随 e0 强正相关且组内一致"
                 if rho_e0 > 0.5 and np.median(within) > 0.5 else
                 "解释1（真实形态变化）嫌疑上升：A* 与 e0 脱钩"),
    )
    with open(os.path.join(HERE, "e2_inflection_v03.json"), "w", encoding="utf-8") as f:
        json.dump(dict(experiment="E2 v0.3 拐点年龄地图", date="2026-12-13",
                       summary=summ), f, ensure_ascii=False, indent=2)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    ax[0].scatter(R["e0"], R["A_star"], s=2, alpha=.25, c="#2b6cb0")
    ax[0].set_xlabel("e0（出生预期寿命）"); ax[0].set_ylabel("拐点年龄 A*")
    ax[0].set_title(f"A* vs e0（ρ={rho_e0:.2f}，组内中位 {np.median(within):.2f}）")
    ax[0].grid(alpha=.3)
    for iso, cn in FOCUS.items():
        sub = R[R["iso"] == iso].sort_values("year")
        ax[1].plot(sub["year"], sub["A_star"], label=cn, lw=1.2)
    ax[1].legend(fontsize=8); ax[1].set_title("A*(t) 重点国家"); ax[1].set_xlabel("年")
    ax[1].grid(alpha=.3)
    for iso, cn in FOCUS.items():
        sub = R[R["iso"] == iso].sort_values("year")
        ax[2].plot(sub["year"], sub["delta_anchor"] * 1e4, label=cn, lw=1.2)
    ax[2].axhline(0, color="k", ls="--"); ax[2].legend(fontsize=8)
    ax[2].set_title("锚定死亡窗的 δ(t)：解释2 为真则应平坦")
    ax[2].set_xlabel("年"); ax[2].grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "e2_inflection_v03.png"), dpi=150)
    print(json.dumps(summ, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
