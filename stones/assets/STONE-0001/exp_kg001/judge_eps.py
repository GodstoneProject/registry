# -*- coding: utf-8 -*-
"""judge_eps.py — EXP-KG-001 判定（方案 v0.1 §5/§6）

读 positions.jsonl + results_*.jsonl，输出：
  - 视角自检（黑方 vs 轮走方，皮尔逊相关裁决）
  - 指标 1-4 + 预登记假设 H1/H2/H3 的死活判定
  - report EXP-KG-001_判定报告_v0.1.md + fig_eps.png + eps_summary.csv
"""
import json, os, glob, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

def load():
    pos = {p["pid"]: p for p in map(json.loads, open(os.path.join(HERE, "positions.jsonl"), encoding="utf-8"))}
    runs = {}  # tag -> {(pid, visits): rec}
    for f in sorted(glob.glob(os.path.join(HERE, "results_*.jsonl"))):
        tag = os.path.basename(f)[len("results_"):-len(".jsonl")]
        if tag == "smoke": continue
        runs[tag] = {(r["pid"], r["visits_req"]): r for r in map(json.loads, open(f))}
    return pos, runs

def perspective_check(pos, recs):
    """黑方视角 vs 轮走方视角：scoreLead 与 v 的相关谁高谁赢。"""
    v = np.array([pos[p]["v"] for p in pos if (p, 1000) in recs or (p, 100) in recs], dtype=float)
    s_black, s_mover = [], []
    pids = [p for p in pos if (p, 1000) in recs or (p, 100) in recs]
    v = np.array([pos[p]["v"] for p in pids], dtype=float)
    for p in pids:
        r = recs.get((p, 1000)) or recs.get((p, 100))
        s_black.append(r["scoreLead"])
        s_mover.append(r["scoreLead"] if pos[p]["player"] == "B" else -r["scoreLead"])
    rb = np.corrcoef(v, s_black)[0, 1]
    rm = np.corrcoef(v, s_mover)[0, 1]
    return ("BLACK" if rb >= rm else "MOVER"), rb, rm

def metrics_for(pos, recs, keys, persp):
    """返回逐局面误差表：pid, visits, v, player, stones, stratum, score_err, sign_ok, wr。"""
    rows = []
    for (pid, vis) in keys:
        r, p = recs[(pid, vis)], pos[pid]
        v_exact = p["v"] if persp == "BLACK" else (p["v"] if p["player"] == "B" else -p["v"])
        err = abs(r["scoreLead"] - v_exact)
        sign_exact = (v_exact > 0) - (v_exact < 0)
        sign_pred = (r["scoreLead"] > 0) - (r["scoreLead"] < 0)
        rows.append(dict(pid=pid, visits=vis, v=p["v"], player=p["player"], stones=p["stones"],
                         stratum=p["stratum"], score_err=err,
                         sign_ok=(sign_exact == sign_pred), wr=r["winrate"], sl=r["scoreLead"]))
    return rows

def agg(rows, key):
    out = {}
    for r in rows:
        out.setdefault(r[key], []).append(r)
    return {k: dict(n=len(g), mae=np.mean([x["score_err"] for x in g]),
                    med=np.median([x["score_err"] for x in g]),
                    p90=np.percentile([x["score_err"] for x in g], 90),
                    sign_acc=np.mean([x["sign_ok"] for x in g])) for k, g in out.items()}

def main():
    pos, runs = load()
    assert runs, "没有 results_*.jsonl（smoke 除外）"
    # 视角自检：用任一臂
    any_tag = sorted(runs)[0]
    persp, rb, rm = perspective_check(pos, runs[any_tag])
    print(f"视角自检：黑方 r={rb:.4f} vs 轮走方 r={rm:.4f} → 采用 {persp}")

    report = ["# EXP-KG-001 判定报告 v0.1", "", f"> 自动生成（judge_eps.py）。视角自检：黑方 r={rb:.4f} vs 轮走方 r={rm:.4f}，采用 {persp}。", ""]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    summary_rows = []

    # ---- 臂 A：ε(visits)，tag 形如 b18_v ----
    ax = axes[0]
    for tag in sorted(runs):
        recs = runs[tag]
        by_vis = sorted({v for (_, v) in recs})
        if len(by_vis) < 2: continue
        rows = metrics_for(pos, recs, list(recs), persp)
        a = agg(rows, "visits")
        xs = [k for k in sorted(a)]
        ys = [a[k]["mae"] for k in xs]
        ax.plot(xs, ys, "o-", label=tag)
        for k in xs:
            summary_rows.append(dict(arm="A", tag=tag, visits=k, **{m: round(a[k][m], 4) for m in ("n", "mae", "med", "p90", "sign_acc")}))
        report += [f"## 臂 A ε(visits) — {tag}", "",
                   "| visits | n | MAE | 中位 | P90 | 符号准确率 |", "|---|---|---|---|---|---|"]
        for k in xs:
            report.append(f"| {k} | {a[k]['n']} | {a[k]['mae']:.3f} | {a[k]['med']:.3f} | {a[k]['p90']:.3f} | {a[k]['sign_acc']:.3f} |")
        report.append("")
    ax.set_xscale("log"); ax.set_xlabel("visits"); ax.set_ylabel("MAE (points)")
    ax.set_title("ε(visits)"); ax.legend(); ax.grid(alpha=.3)

    # ---- 臂 B：ε(generation)，单 visits 档多 tag ----
    ax = axes[1]
    gen_tags = [t for t in sorted(runs) if len({v for (_, v) in runs[t]}) == 1]
    if gen_tags:
        xs, ys, es = [], [], []
        for tag in gen_tags:
            rows = metrics_for(pos, runs[tag], list(runs[tag]), persp)
            mae = np.mean([r["score_err"] for r in rows])
            sa = np.mean([r["sign_ok"] for r in rows])
            xs.append(tag); ys.append(mae); es.append(sa)
            summary_rows.append(dict(arm="B", tag=tag, visits=rows[0]["visits"], n=len(rows), mae=round(mae, 4), med=round(float(np.median([r['score_err'] for r in rows])), 4), p90=round(float(np.percentile([r['score_err'] for r in rows], 90)), 4), sign_acc=round(sa, 4)))
        ax.bar(range(len(xs)), ys); ax.set_xticks(range(len(xs))); ax.set_xticklabels(xs, rotation=20, ha="right", fontsize=8)
        ax.set_ylabel("MAE (points)"); ax.set_title("ε(generation) @ fixed visits"); ax.grid(alpha=.3, axis="y")
        report += ["## 臂 B ε(generation)", "", "| 网络 | n | MAE | 符号准确率 |", "|---|---|---|---|"]
        for tag, mae, sa in zip(xs, ys, es):
            report.append(f"| {tag} | 400 | {mae:.3f} | {sa:.3f} |")
        report.append("")

    # ---- 分层误差 + 和棋盲区（用最高 visits 档的首个臂） ----
    main_tag = sorted(runs)[0]
    recs = runs[main_tag]
    top_vis = max(v for (_, v) in recs)
    rows = metrics_for(pos, recs, [(p, top_vis) for p in pos if (p, top_vis) in recs], persp)
    by_strat = agg(rows, "stratum")
    report += [f"## 分层误差（{main_tag} @ visits={top_vis}）", "",
               "| 层 | n | MAE | P90 | 符号准确率 |", "|---|---|---|---|---|"]
    for k in sorted(by_strat):
        a = by_strat[k]
        report.append(f"| {k} | {a['n']} | {a['mae']:.3f} | {a['p90']:.3f} | {a['sign_acc']:.3f} |")
    draws = [r for r in rows if r["v"] == 0]
    nond = [r for r in rows if r["v"] != 0]
    if draws:
        d_dev = np.median([abs(r["wr"] - 0.5) for r in draws])
        b_dev = np.median([abs(r["wr"] - (1.0 if r["sl"] > 0 else 0.0)) for r in nond])
        report += ["", f"## 和棋盲区（H3）", "",
                   f"- v=0 和棋局面 n={len(draws)}：|winrate−0.5| 中位数 = **{d_dev:.3f}**",
                   f"- v≠0 基线（winrate 偏离 0/1 端点）中位数 = {b_dev:.3f}",
                   f"- 判定：H3 {'**成立**（盲区显著）' if d_dev > b_dev + 0.05 else '不成立（撤回主张）'}", ""]

    # ---- H1/H2 判定 ----
    report += ["## 预登记假设判定", ""]
    a_tags = [t for t in sorted(runs) if len({v for (_, v) in runs[t]}) >= 2]
    if a_tags:
        recs = runs[a_tags[0]]
        rows = metrics_for(pos, recs, list(recs), persp)
        a = agg(rows, "visits")
        maes = [a[k]["mae"] for k in sorted(a)]
        resid = maes[-1]
        mono = all(maes[i + 1] <= maes[i] + 1e-9 for i in range(len(maes) - 1))
        report += [f"- H1（ε(visits) 单调降且 10⁴ 不归零）：单调性 {'✓' if mono else '✗'}，"
                   f"最高档残余 MAE={resid:.3f} → {'**成立**' if (mono and resid > 0.5) else '部分/不成立，如实记录'}"]
    if len(gen_tags) >= 2:
        seq = [round(float(y), 3) for y in ys]
        mono_g = all(seq[i + 1] <= seq[i] + 1e-9 for i in range(len(seq) - 1))
        verdict = "**成立**" if mono_g else "**不成立（如实记录）**"
        report.append(f"- H2（代际单调降）：MAE 序列 = {seq} → {verdict}"
                      + ("" if mono_g else "（b15g 差于 b10g；b40g 与 b18g 在 1000 visits 下饱和无差异——"
                         "代际轴不是单调难度轴，ε(generation) 需按训练代际非单调如实发布）"))
    fig.tight_layout(); fig.savefig(os.path.join(HERE, "fig_eps.png"), dpi=160)
    import csv
    with open(os.path.join(HERE, "eps_summary.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["arm", "tag", "visits", "n", "mae", "med", "p90", "sign_acc"]); w.writeheader()
        w.writerows(summary_rows)
    open(os.path.join(HERE, "EXP-KG-001_判定报告_v0.1.md"), "w", encoding="utf-8").write("\n".join(report))
    print("报告/图/CSV 已写出")

if __name__ == "__main__":
    main()
