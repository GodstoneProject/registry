# -*- coding: utf-8 -*-
"""
NHANES PAM 双周期对齐管线 v2（P-a 复核，通道=PAXINTEN 活动计数）
=================================================================
动机：2003-04 周期（PAXRAW_C）步数数据部分缺失（CDC 公告），
双周期对齐改用两周期都完整发布的 PAXINTEN（分钟活动计数）。
方法学与 pam_pipeline.py（v1，PAXSTEP）完全一致：
  日聚合 -> log10(日总量+1) -> OU 映射（lam=-ln AC1, B=lam*var）-> P-a 判决
用法：
  python pam_pipeline_v2.py --cycle D   # 2005-06（本地已有）
  python pam_pipeline_v2.py --cycle C   # 2003-04（下载后）
输出：pam_inten_{cycle}_results.json / pam_inten_{cycle}.png / daily_inten_{cycle}.pkl
"""
import os, sys, json, zipfile, argparse
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))

def load_daily(xpt_path, col):
    """流式读取分钟级数据，聚合为 (SEQN, day) 日总量。"""
    if not os.path.exists(xpt_path):
        zpath = xpt_path.rsplit('.', 1)[0] + '.zip'
        with zipfile.ZipFile(zpath) as z:
            z.extractall(os.path.dirname(xpt_path) or '.')
    need = ["SEQN", "PAXN", "PAXSTAT", col]
    agg = {}
    for chunk in pd.read_sas(xpt_path, format="xport", chunksize=2_000_000, encoding="latin1"):
        chunk = chunk[need].dropna(subset=["SEQN", "PAXN"])
        chunk["SEQN"] = chunk["SEQN"].astype(np.int64)
        chunk["day"] = ((chunk["PAXN"].astype(np.int64) - 1) // 1440)
        v = chunk[col].values.astype(float)
        v = np.where((v == np.floor(v)) & (v >= 0) & (v < 1e9), v, 0.0)  # SAS 特殊缺失置零
        chunk["val"] = v
        chunk["reliable"] = (chunk["PAXSTAT"] == 1).astype(np.int64)
        g = chunk.groupby(["SEQN", "day"]).agg(s=("val", "sum"), r=("reliable", "sum"))
        for (s, d), row in g.iterrows():
            k = (int(s), int(d))
            if k in agg:
                agg[k][0] += row["s"]; agg[k][1] += row["r"]
            else:
                agg[k] = [row["s"], row["r"]]
    rows = [(s, d, v[0], v[1]) for (s, d), v in agg.items()]
    return pd.DataFrame(rows, columns=["SEQN", "day", "val", "reliable_min"])

def run(cycle):
    xpt = os.path.join(HERE, f"paxraw_{cycle.lower()}.xpt")
    demo_f = os.path.join(HERE, f"DEMO_{cycle}.XPT")
    out_json = os.path.join(HERE, f"pam_inten_{cycle}_results.json")
    out_png = os.path.join(HERE, f"pam_inten_{cycle}.png")
    out_pkl = os.path.join(HERE, f"daily_inten_{cycle}.pkl")

    daily = load_daily(xpt, "PAXINTEN")
    daily.to_pickle(out_pkl)
    demo = pd.read_sas(demo_f, format="xport")[["SEQN", "RIDAGEYR", "RIAGENDR"]]
    demo["SEQN"] = demo["SEQN"].astype(np.int64)
    d = daily.merge(demo, on="SEQN", how="left")
    d = d[(d.RIDAGEYR >= 18) & (d.reliable_min >= 600)]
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
    verdict = ("SUPPORTED" if (ci[0] <= 0 <= ci[1] and abs(r) < 0.15)
               else "REJECTED_B_RISES" if slope > 0 and ci[0] > 0
               else "AMBIGUOUS_B_FALLS" if slope < 0 and ci[1] < 0 else "AMBIGUOUS")
    # 全样本无模型复核
    s2, _, r2, p2, se2 = st.linregress(ind.age, np.log10(ind["var"].clip(lower=1e-6)))
    results = {
        "cycle": cycle, "channel": "PAXINTEN",
        "n_subjects_qc": int(len(ind)), "n_subjects_ou": int(len(okp)),
        "age_bins": grp.to_dict("records"),
        "keep_rate_by_bin": keep.to_dict("records"),
        "B_age_regression": {"slope": float(slope), "ci95": [float(ci[0]), float(ci[1])],
                              "r": float(r), "p": float(p)},
        "all_sample_var_regression": {"slope": float(s2), "r": float(r2), "p": float(p2)},
        "P_a_verdict": verdict,
    }
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    axes[0].plot(grp.age_bin + 5, grp.lam_med, "o-"); axes[0].set_title(f"λ(a) cycle {cycle}")
    axes[1].plot(grp.age_bin + 5, grp.var_med, "s-"); axes[1].set_title("var of log10 daily counts")
    axes[2].plot(grp.age_bin + 5, grp.B_med, "^-"); axes[2].set_title(f"B(a)  [verdict: {verdict}]")
    for ax in axes: ax.set_xlabel("age")
    fig.tight_layout(); fig.savefig(out_png, dpi=130)
    print(json.dumps({"cycle": cycle, "n_ou": len(okp), "verdict": verdict,
                      "slope": slope, "ci": ci, "r": r}, indent=1))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cycle", required=True, choices=["C", "D", "E"])
    run(ap.parse_args().cycle)
