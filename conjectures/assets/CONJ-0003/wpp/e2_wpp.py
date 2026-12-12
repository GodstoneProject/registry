# -*- coding: utf-8 -*-
"""
E2：人类死亡率 δ 项现象学测绘（WPP2024 简略生命表，1950-2023）
================================================================
数据源：UN WPP 2024 abridged life tables（CC BY 3.0 IGO），
  5 岁年龄组 mx，国家/地区 × 年 × 性别。
分析：对每个 国家×年×性别，取 30–84 岁各年龄组 mx，
  拟合 log10(mx) = α + Γ·x + δ·x²（x=组中值/年）。
  Γ = Gompertz 斜率（/年）；δ = 曲率（δ<0 = 晚年死亡率减速）。
产出：
  - δ 与 Γ 的联合分布（全国家×年×性别）；
  - 重点国家（SWE/JPN/FRA/USA/CHN）δ(t)、Γ(t) 时间序列；
  - 与相图的对话：δ<0 区 = 非纯 Gompertz（异质性/减速），
    δ→0 的程度即"人类偏离纯 Gompertz 相多远"。
诚实边界：WPP 老年段为模型外推（LogQuad 毕业），δ 测的是
  "UN 模型的晚年形状"，不全是登记原始形状——结论须带此限定。
"""
import os, sys, json
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
GZ = os.path.join(HERE, "lifetable.csv.gz")
OUT_JSON = os.path.join(HERE, "e2_delta_results.json")
OUT_PNG = os.path.join(HERE, "e2_delta_map.png")

AGE_MIN, AGE_MAX = 30, 85          # 拟合窗 [30, 85) 的 5 岁组
FOCUS = {"SWE": "瑞典", "JPN": "日本", "FRA": "法国", "USA": "美国", "CHN": "中国"}

def inspect():
    df = pd.read_csv(GZ, nrows=5)
    print("columns:", list(df.columns))
    print(df.head().to_string())
    full_cols = pd.read_csv(GZ, nrows=0).columns
    print("n cols:", len(full_cols))

def main():
    use = ["LocID", "Location", "ISO3_code", "Time", "Sex", "AgeGrpStart", "mx"]
    df = pd.read_csv(GZ, usecols=use)
    df = df[df["ISO3_code"].notna()]          # 只要主权国家/地区（有 ISO3）
    df = df[(df["AgeGrpStart"] >= AGE_MIN) & (df["AgeGrpStart"] < AGE_MAX)]
    df = df[df["mx"] > 0]
    rows = []
    for (iso, loc, yr, sex), g in df.groupby(["ISO3_code", "Location", "Time", "Sex"]):
        if len(g) < 9:                      # 30-84 共 11 组，允许缺 2
            continue
        g = g.sort_values("AgeGrpStart")
        x = g["AgeGrpStart"].values + 2.5
        y = np.log10(g["mx"].values)
        A = np.vstack([np.ones_like(x), x, x ** 2]).T
        coef, res, *_ = np.linalg.lstsq(A, y, rcond=None)
        pred = A @ coef
        ss = ((y - pred) ** 2).sum()
        r2 = 1 - ss / ((y - y.mean()) ** 2).sum()
        rows.append(dict(iso=iso, loc=loc, year=int(yr), sex=sex,
                         alpha=float(coef[0]), Gamma=float(coef[1]),
                         delta=float(coef[2]), r2=float(r2), n=int(len(g))))
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(HERE, "e2_fits.csv"), index=False)

    tot = R[R["sex"] == "Total"]
    summ = dict(
        n_fits=int(len(R)), n_total=int(len(tot)),
        delta_total=dict(median=float(tot["delta"].median()),
                         q05=float(tot["delta"].quantile(.05)),
                         q95=float(tot["delta"].quantile(.95)),
                         frac_negative=float((tot["delta"] < 0).mean())),
        Gamma_total=dict(median=float(tot["Gamma"].median()),
                         q05=float(tot["Gamma"].quantile(.05)),
                         q95=float(tot["Gamma"].quantile(.95))),
        r2_median=float(R["r2"].median()),
        fit_window=[AGE_MIN, AGE_MAX],
    )
    # 重点国家时间序列（Total，每 5 年）
    series = {}
    for iso, cn in FOCUS.items():
        sub = tot[tot["iso"] == iso].sort_values("year")
        series[iso] = dict(name=cn,
                           years=sub["year"].tolist(),
                           delta=sub["delta"].tolist(),
                           Gamma=sub["Gamma"].tolist())
    summ["focus_series"] = series
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(dict(experiment="E2 δ 项现象学测绘 v0.1", date="2026-12-12",
                       source="UN WPP2024 abridged life tables (CC BY 3.0 IGO)",
                       summary=summ), f, ensure_ascii=False, indent=2)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    ax[0].hist(tot["delta"] * 1e4, bins=80, color="steelblue")
    ax[0].axvline(0, color="k", ls="--")
    ax[0].set_title("δ 分布（×10⁻⁴，Total）；负=晚年减速")
    ax[1].scatter(tot["Gamma"], tot["delta"] * 1e4, s=2, alpha=.3)
    ax[1].axhline(0, color="k", ls="--")
    ax[1].set_xlabel("Γ（/年）"); ax[1].set_ylabel("δ ×10⁴"); ax[1].set_title("Γ-δ 平面")
    for iso, s in series.items():
        ax[2].plot(s["years"], np.array(s["delta"]) * 1e4, label=s["name"], lw=1.2)
    ax[2].axhline(0, color="k", ls="--"); ax[2].legend(fontsize=8)
    ax[2].set_title("δ(t) 重点国家"); ax[2].set_xlabel("年")
    fig.tight_layout(); fig.savefig(OUT_PNG, dpi=150)
    print(json.dumps({k: v for k, v in summ.items() if k != "focus_series"},
                     ensure_ascii=False, indent=1))

if __name__ == "__main__":
    if "--inspect" in sys.argv:
        inspect()
    else:
        main()
