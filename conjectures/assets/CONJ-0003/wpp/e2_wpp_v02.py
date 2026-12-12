# -*- coding: utf-8 -*-
"""
E2 v0.2：人类死亡率 δ 项现象学测绘——变窗版
==================================================
v0.1 发现：30–84 窗 δ>0 占 93.6%（log-convex），与拟静态减速定理（δ<0 恒成立）
表面冲突。已知人口学事实：减速发生在 85+，v0.1 窗口恰好没覆盖。
v0.2：分窗拟合，检验"早窗凸 / 晚窗凹"的符号翻转结构：
  W_early = [30,60)，W_late = [60,100)（含 85-99 减速区，LogQuad 外推段需标注）
  全窗 [30,100) 保留作对照。
新量：拐点年龄画像——δ_early>0 且 δ_late<0 的国家年占比；
  δ_late 与 Γ 的协同（强形式预言两者同受 (λ,g,σ) 控制）。
诚实边界：85+ 段为 UN LogQuad 模型外推，δ_late 测的是"UN 模型晚年形状"。
"""
import os, sys, json
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
GZ = os.path.join(HERE, "lifetable.csv.gz")
OUT_JSON = os.path.join(HERE, "e2_delta_results_v02.json")
OUT_PNG = os.path.join(HERE, "e2_delta_map_v02.png")
FOCUS = {"SWE": "瑞典", "JPN": "日本", "FRA": "法国", "USA": "美国", "CHN": "中国"}
WINDOWS = {"early": (30, 60), "late": (60, 100), "full": (30, 100)}

def fit_quad(x, y):
    A = np.vstack([np.ones_like(x), x, x ** 2]).T
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    pred = A @ coef
    ss = ((y - pred) ** 2).sum()
    st_ = ((y - y.mean()) ** 2).sum()
    r2 = 1 - ss / st_ if st_ > 0 else np.nan
    return coef[1], coef[2], r2          # Gamma, delta, r2

def main():
    use = ["Location", "ISO3_code", "Time", "Sex", "AgeGrpStart", "mx"]
    df = pd.read_csv(GZ, usecols=use, low_memory=False)
    df["Time"] = pd.to_numeric(df["Time"], errors="coerce")
    df = df.dropna(subset=["Time", "ISO3_code"])
    df["Time"] = df["Time"].astype(int)
    df = df[(df["Sex"] == "Total") & (df["AgeGrpStart"] >= 30) & (df["mx"] > 0)]
    rows = []
    for (iso, loc, yr), g in df.groupby(["ISO3_code", "Location", "Time"]):
        g = g.sort_values("AgeGrpStart")
        rec = dict(iso=iso, loc=loc, year=int(yr))
        ok = True
        for wname, (lo, hi) in WINDOWS.items():
            sub = g[(g["AgeGrpStart"] >= lo) & (g["AgeGrpStart"] < hi)]
            if len(sub) < 5:
                ok = False
                break
            x = sub["AgeGrpStart"].values + 2.5
            y = np.log10(sub["mx"].values)
            G, dl, r2 = fit_quad(x, y)
            rec[f"Gamma_{wname}"], rec[f"delta_{wname}"], rec[f"r2_{wname}"] = \
                float(G), float(dl), float(r2)
        if ok:
            rows.append(rec)
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(HERE, "e2_fits_v02.csv"), index=False)

    summ = dict(n_country_years=int(len(R)),
                fit_windows={k: list(v) for k, v in WINDOWS.items()})
    for w in WINDOWS:
        d = R[f"delta_{w}"]
        summ[w] = dict(frac_negative=float((d < 0).mean()),
                       median=float(d.median()),
                       q05=float(d.quantile(.05)), q95=float(d.quantile(.95)))
    # 符号翻转结构：早凸晚凹
    flip = (R["delta_early"] > 0) & (R["delta_late"] < 0)
    summ["sign_flip_early_pos_late_neg"] = float(flip.mean())
    # 晚窗 δ 与 Γ 协同（Spearman）
    from scipy import stats
    rho, p = stats.spearmanr(R["Gamma_full"], R["delta_late"])
    summ["Gamma_vs_delta_late_spearman"] = dict(rho=float(rho), p=float(p))
    # 重点国家时间序列
    series = {}
    for iso, cn in FOCUS.items():
        sub = R[R["iso"] == iso].sort_values("year")
        series[iso] = dict(name=cn, years=sub["year"].tolist(),
                           delta_early=sub["delta_early"].tolist(),
                           delta_late=sub["delta_late"].tolist(),
                           Gamma=sub["Gamma_full"].tolist())
    summ["focus_series"] = series
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(dict(experiment="E2 δ 项测绘 v0.2（变窗）", date="2026-12-12",
                       source="UN WPP2024 abridged life tables (CC BY 3.0 IGO)",
                       summary=summ), f, ensure_ascii=False, indent=2)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    ax[0].hist(R["delta_early"] * 1e4, bins=80, alpha=.6, label="早窗 [30,60)", color="#e6550d")
    ax[0].hist(R["delta_late"] * 1e4, bins=80, alpha=.6, label="晚窗 [60,100)", color="#2b6cb0")
    ax[0].axvline(0, color="k", ls="--"); ax[0].legend(fontsize=8)
    ax[0].set_title("δ 分布（×10^4）：早窗 vs 晚窗")
    ax[1].scatter(R["Gamma_full"], R["delta_late"] * 1e4, s=2, alpha=.3)
    ax[1].axhline(0, color="k", ls="--")
    ax[1].set_xlabel("Γ（全窗，log10/年）"); ax[1].set_ylabel("δ_late ×10^4")
    ax[1].set_title(f"Γ-δ_late 协同（Spearman ρ={rho:.2f}）")
    for iso, s in series.items():
        ax[2].plot(s["years"], np.array(s["delta_late"]) * 1e4, label=s["name"], lw=1.2)
    ax[2].axhline(0, color="k", ls="--"); ax[2].legend(fontsize=8)
    ax[2].set_title("δ_late(t) 重点国家"); ax[2].set_xlabel("年")
    fig.tight_layout(); fig.savefig(OUT_PNG, dpi=150)
    print(json.dumps({k: v for k, v in summ.items() if k != "focus_series"},
                     ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
