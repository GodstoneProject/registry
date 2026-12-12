# -*- coding: utf-8 -*-
"""
NHANES 2005-2006 PAM (PAXRAW_D) 活动量通道机制分型管线
检验 CONJ-0003 T2 报告预测 P-a：若噪声功率 B 恒定是人类 organism 级性质，
则活动量（步数）通道的 OU 噪声功率 B(a) 应随年龄平坦。

方法学对照：Pyrkov et al. 2021 Fig 3B（同一数据源、同变量定义）
  OU 模型：dx = -eps*x*dt + sqrt(B)*dW,  平稳方差 var = B/eps,  eps = -ln(AC1)/dt
  => 恢复率 lambda = eps；噪声功率 B = lambda * var
判决（预先登记）：
  P-a 成立  <=>  B(a) 与年龄的回归斜率 95% CI 覆盖 0 且 |r|<0.15（平坦）
  P-a 被否  <=>  B(a) 随龄显著上升（机制 2 渗入活动通道）
质量控制：
  - 日有效 = 该日 PAXSTAT==1（可靠分钟）>= 600 分钟
  - 个体有效 = 有效日 >= 3
  - 年龄 >= 18（成人主分析；6-17 岁另列）
"""
import os, sys, zipfile, json
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ZIP = os.path.join(HERE, "PAXRAW_D.zip")
XPT = os.path.join(HERE, "PAXRAW_D.XPT")
DEMO = os.path.join(HERE, "DEMO_D.XPT")
OUT_JSON = os.path.join(HERE, "pam_results.json")
OUT_PNG = os.path.join(HERE, "pam_lambda_B_by_age.png")

def inspect():
    """第一步：只打印列名与行数估计，不写任何聚合文件。"""
    if not os.path.exists(XPT):
        with zipfile.ZipFile(ZIP) as z:
            print("zip members:", z.namelist())
            z.extractall(HERE)
    it = pd.read_sas(XPT, format="xport", chunksize=100000)
    chunk = next(it)
    print("columns:", list(chunk.columns))
    print(chunk.head(3).to_string())
    n = len(chunk)
    for c in it:
        n += len(c)
    print("total minute-rows:", n)

def load_minutes():
    """流式读取分钟级数据，聚合为 (SEQN, day) 日步数。"""
    if not os.path.exists(XPT):
        with zipfile.ZipFile(ZIP) as z:
            z.extractall(HERE)
    # 先看列名（PAXRAW_D 已知: SEQN, PAXDAY?, PAXN?, PAXTIM?, PAXSTAT, PAXCAL, PAXINTEN, PAXSTEP）
    cols = pd.read_sas(XPT, format="xport", chunksize=10).__next__().columns.tolist()
    step_col = "PAXSTEP"
    stat_col = "PAXSTAT" if "PAXSTAT" in cols else None
    # 日索引：PAXRAW 逐分钟顺序记录；用 PAXDAY（星期几）+ 顺序切分不可靠，
    # 标准做法：个体内部每 1440 分钟为一天（NHANES 协议从午夜起算）。
    need = ["SEQN", step_col] + ([stat_col] if stat_col else [])
    agg = {}  # (seqn, day) -> [steps_sum, reliable_min]
    for chunk in pd.read_sas(XPT, format="xport", chunksize=2_000_000, encoding="latin1"):
        chunk = chunk[need].dropna(subset=["SEQN"])
        chunk["SEQN"] = chunk["SEQN"].astype(np.int64)
        if stat_col:
            chunk = chunk[chunk[stat_col] == 1]
        # 个体内部累计分钟序号 -> 天
        chunk["min_idx"] = chunk.groupby("SEQN").cumcount()
        chunk["day"] = chunk["min_idx"] // 1440
        g = chunk.groupby(["SEQN", "day"])[step_col].agg(["sum", "count"])
        for (s, d), row in g.iterrows():
            k = (int(s), int(d))
            if k in agg:
                agg[k][0] += row["sum"]; agg[k][1] += row["count"]
            else:
                agg[k] = [row["sum"], row["count"]]
    rows = [(s, d, v[0], v[1]) for (s, d), v in agg.items()]
    daily = pd.DataFrame(rows, columns=["SEQN", "day", "steps", "reliable_min"])
    return daily

def main():
    daily = load_minutes()
    demo = pd.read_sas(DEMO, format="xport")[["SEQN", "RIDAGEYR", "RIAGENDR"]]
    demo["SEQN"] = demo["SEQN"].astype(np.int64)
    daily = daily.merge(demo, on="SEQN", how="left")
    daily = daily[(daily["RIDAGEYR"] >= 18) & (daily["reliable_min"] >= 600)]
    # 个体指标
    recs = []
    for seqn, g in daily.groupby("SEQN"):
        g = g.sort_values("day")
        if len(g) < 3:
            continue
        x = np.log10(g["steps"].values + 1.0)
        v = x.var(ddof=1)
        ac1 = np.corrcoef(x[:-1], x[1:])[0, 1] if len(x) >= 3 else np.nan
        recs.append((seqn, g["RIDAGEYR"].iloc[0], g["RIAGENDR"].iloc[0],
                     len(g), x.mean(), v, ac1))
    ind = pd.DataFrame(recs, columns=["SEQN", "age", "sex", "n_days",
                                      "log_steps_mean", "log_steps_var", "ac1"])
    ind = ind.dropna()
    ind = ind[(ind["ac1"] > 0.01) & (ind["ac1"] < 0.999)]  # OU 映射需要 0<AC1<1
    ind["lam"] = -np.log(ind["ac1"])          # dt = 1 天
    ind["B"] = ind["lam"] * ind["log_steps_var"]
    ind["age_bin"] = (ind["age"] // 10 * 10).astype(int)
    grp = ind.groupby("age_bin").agg(
        n=("SEQN", "count"),
        lam_med=("lam", "median"), lam_q25=("lam", lambda s: s.quantile(.25)),
        lam_q75=("lam", lambda s: s.quantile(.75)),
        var_med=("log_steps_var", "median"),
        B_med=("B", "median"), B_q25=("B", lambda s: s.quantile(.25)),
        B_q75=("B", lambda s: s.quantile(.75)),
    ).reset_index()
    # P-a 判决：B ~ age 回归（个体内稳健：对 log10 B）
    from scipy import stats as st
    ok = ind[(ind["B"] > 0)]
    slope, intercept, r, p, se = st.linregress(ok["age"], np.log10(ok["B"]))
    ci = (slope - 1.96 * se, slope + 1.96 * se)
    verdict_pa = ("SUPPORTED" if (ci[0] <= 0 <= ci[1] and abs(r) < 0.15)
                  else "REJECTED_B_RISES" if slope > 0 and ci[0] > 0
                  else "AMBIGUOUS")
    results = {
        "n_subjects": int(len(ind)),
        "age_bins": grp.to_dict("records"),
        "B_age_regression": {"slope": float(slope), "ci95": [float(ci[0]), float(ci[1])],
                              "r": float(r), "p": float(p)},
        "P_a_verdict": verdict_pa,
        "qc": {"valid_day_min_reliable": 600, "min_days_per_subject": 3,
               "age_min": 18, "ac1_window": [0.01, 0.999]},
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    # 图
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    axes[0].errorbar(grp["age_bin"] + 5, grp["lam_med"],
                     yerr=[grp["lam_med"] - grp["lam_q25"], grp["lam_q75"] - grp["lam_med"]],
                     fmt="o-"); axes[0].set_title("recovery rate λ(a)"); axes[0].set_xlabel("age")
    axes[1].plot(grp["age_bin"] + 5, grp["var_med"], "s-"); axes[1].set_title("within-person var of log10 steps")
    axes[2].errorbar(grp["age_bin"] + 5, grp["B_med"],
                     yerr=[grp["B_med"] - grp["B_q25"], grp["B_q75"] - grp["B_med"]],
                     fmt="^-"); axes[2].set_title("noise power B(a) = λ·σ²  [P-a: flat?]")
    for ax in axes: ax.set_xlabel("age")
    fig.tight_layout(); fig.savefig(OUT_PNG, dpi=130)
    print(json.dumps(results["B_age_regression"], indent=2))
    print("P-a verdict:", verdict_pa, " n =", len(ind))

if __name__ == "__main__":
    if "--inspect" in sys.argv:
        inspect()
    else:
        main()
