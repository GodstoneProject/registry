# -*- coding: utf-8 -*-
"""
NHANES PAM 管线 v3（T2b 盲判，通道=腕戴日平均 MIMS 强度）
=================================================================
预登记：CONJ0003_T2b_预登记_E周期盲判_v0.1.md 修订 v0.3（commit a38849c）。
输入：CDC 官方日级文件 PAXDAY_G/H.XPT（2011–2014，腕戴 GT3X+ 80Hz，
CDC 聚合为日总 MIMS）。本项目此前未接触这些文件（盲判合法性见预登记）。

通道定义（v0.3 冻结）：val = PAXMTSD / (PAXWWMD + PAXSWMD)
  = 日总 MIMS ÷ 日佩戴分钟（佩戴 = 清醒佩戴 + 睡眠佩戴）。
QC：佩戴分钟 >= 600、有效日 >= 3、年龄 >= 18、OU 判决窗 0.01<AC1<0.999。
统计逻辑与 pam_pipeline_v2.py 逐行同构（同一 OU 映射、同一 B/var 定义、
同一 linregress 判决），仅输入层从"分钟级聚合"换成"日级直读"。
判决（v0.2/v0.3 冻结，只判方向不判量级）：
  REPLICATE = log10B 斜率 95%CI 完全 < 0；
  PARTIAL   = 仅 log10var 斜率 95%CI 完全 < 0；
  FAIL      = 其余。
用法：
  python pam_pipeline_v3.py --cycle G   # 2011-12
  python pam_pipeline_v3.py --cycle H   # 2013-14
输出：pam_mims_{cycle}_results.json / pam_mims_{cycle}.png / daily_mims_{cycle}.pkl
"""
import os, json, argparse
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))

def load_daily(cycle):
    """日级直读：PAXDAY_{cycle}.XPT -> (SEQN, day, val, wear_min)。"""
    xpt = os.path.join(HERE, f"PAXDAY_{cycle}.XPT")
    need = ["SEQN", "PAXDAYD", "PAXMTSD", "PAXWWMD", "PAXSWMD"]
    d = pd.read_sas(xpt, format="xport", encoding="latin1")[need].copy()
    d = d.dropna(subset=["SEQN", "PAXDAYD"])
    d["SEQN"] = d["SEQN"].astype(np.int64)
    d["day"] = d["PAXDAYD"].astype(np.int64)
    for c in ["PAXMTSD", "PAXWWMD", "PAXSWMD"]:
        v = d[c].values.astype(float)
        # SAS 特殊缺失（如 5.397605e-79）置零/置 NaN
        d[c] = np.where((v >= 0) & (v < 1e9), v, 0.0)
    d["wear_min"] = d["PAXWWMD"] + d["PAXSWMD"]
    d["val"] = np.where(d["wear_min"] > 0, d["PAXMTSD"] / d["wear_min"], np.nan)
    return d[["SEQN", "day", "val", "wear_min"]].dropna(subset=["val"])

def run(cycle):
    demo_f = os.path.join(HERE, f"DEMO_{cycle}.XPT")
    out_json = os.path.join(HERE, f"pam_mims_{cycle}_results.json")
    out_png = os.path.join(HERE, f"pam_mims_{cycle}.png")
    out_pkl = os.path.join(HERE, f"daily_mims_{cycle}.pkl")

    daily = load_daily(cycle)
    daily.to_pickle(out_pkl)
    demo = pd.read_sas(demo_f, format="xport")[["SEQN", "RIDAGEYR", "RIAGENDR"]]
    demo["SEQN"] = demo["SEQN"].astype(np.int64)
    d = daily.merge(demo, on="SEQN", how="left")
    d = d[(d.RIDAGEYR >= 18) & (d.wear_min >= 600)]
    recs = []
    for seqn, g in d.groupby("SEQN"):
        g = g.sort_values("day")
        if len(g) < 3:
            continue
        x = np.log10(g.val.values + 1.0)
        v = x.var(ddof=1)
        ac1 = np.corrcoef(x[:-1], x[1:])[0, 1] if x.std() > 0 else np.nan
        dmed = float(np.median(np.abs(np.diff(x))))
        recs.append((seqn, g.RIDAGEYR.iloc[0], len(g), v, ac1, dmed))
    ind = pd.DataFrame(recs, columns=["SEQN", "age", "n_days", "var", "ac1", "dmed"]).dropna(subset=["ac1"])
    ind["ac1_ok"] = (ind.ac1 > 0.01) & (ind.ac1 < 0.999)
    ok = ind[ind.ac1_ok].copy()
    ok["lam"] = -np.log(ok.ac1)
    ok["B"] = ok.lam * ok["var"]
    ok["age_bin"] = (ok.age // 10 * 10).astype(int)
    grp = ok.groupby("age_bin").agg(
        n=("SEQN", "count"), lam_med=("lam", "median"),
        var_med=("var", "median"), B_med=("B", "median")).reset_index()
    ind["age_bin"] = (ind.age // 10 * 10).astype(int)
    keep = ind.groupby("age_bin").agg(n_all=("SEQN", "count"),
                                      keep_rate=("ac1_ok", "mean"),
                                      dmed_med=("dmed", "median")).reset_index()
    from scipy import stats as st
    okp = ok[ok.B > 0]
    slope, intercept, r, p, se = st.linregress(okp.age, np.log10(okp.B))
    ci = (slope - 1.96 * se, slope + 1.96 * se)
    # 全样本无模型复核
    s2, _, r2, p2, se2 = st.linregress(ind.age, np.log10(ind["var"].clip(lower=1e-6)))
    ci2 = (s2 - 1.96 * se2, s2 + 1.96 * se2)
    # v0.2/v0.3 冻结判决：只判方向
    h1 = ci[1] < 0
    h2 = ci2[1] < 0
    verdict = "REPLICATE" if h1 else ("PARTIAL" if h2 else "FAIL")
    results = {
        "cycle": cycle, "channel": "PAXMTSD/(PAXWWMD+PAXSWMD) daily mean MIMS",
        "prereg": "CONJ0003 T2b v0.3 (commit a38849c), direction-only",
        "n_subjects_qc": int(len(ind)), "n_subjects_ou": int(len(okp)),
        "age_bins": grp.to_dict("records"),
        "keep_rate_by_bin": keep.to_dict("records"),
        "B_age_regression": {"slope": float(slope), "ci95": [float(ci[0]), float(ci[1])],
                              "r": float(r), "p": float(p), "H1_pass": bool(h1)},
        "all_sample_var_regression": {"slope": float(s2), "ci95": [float(ci2[0]), float(ci2[1])],
                                       "r": float(r2), "p": float(p2), "H2_pass": bool(h2)},
        "verdict": verdict,
    }
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    axes[0].plot(grp.age_bin + 5, grp.lam_med, "o-"); axes[0].set_title(f"lam(a) cycle {cycle}")
    axes[1].plot(grp.age_bin + 5, grp.var_med, "s-"); axes[1].set_title("var of log10 daily MIMS intensity")
    axes[2].plot(grp.age_bin + 5, grp.B_med, "^-"); axes[2].set_title(f"B(a)  [verdict: {verdict}]")
    for ax in axes: ax.set_xlabel("age")
    fig.tight_layout(); fig.savefig(out_png, dpi=130)
    print(json.dumps({"cycle": cycle, "n_qc": len(ind), "n_ou": len(okp),
                      "verdict": verdict, "slope": slope, "ci": ci,
                      "var_slope": s2, "var_ci": ci2}, indent=1))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cycle", required=True, choices=["G", "H"])
    run(ap.parse_args().cycle)
