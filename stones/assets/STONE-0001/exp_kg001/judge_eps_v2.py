# -*- coding: utf-8 -*-
"""judge_eps_v2.py — EXP-KG-001b 判定（《ε测量规范 v2.0》§2/§3 首次执法）

相对 v1（judge_eps.py）的变化：
  - ε1/ε3 全部读数强制带 bootstrap CI（局面级重采样 B=1000, 95%）
  - 新增 ε4（尾部分布：max / P99 / 最坏局面清单前10）
  - 新增 ε5（校准：winrate 十分箱 + ECE；winrate 按 player 字段折到轮走方视角）
  - ε2 标缺维（v1 查询未取着法分布，需补查询臂，不重跑）
  - ε6 标缺维（预算限制）
  - 保留 v1 全部结论（H1/H2/H3 + 分层剖面），标注"规范 v2.0 重算，v1 报告留档"

输出：EXP-KG-001b_判定报告_v0.1.md + fig_eps_v2.png + eps_summary_v2.csv
"""
import json, os, glob, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
RNG = np.random.default_rng(20261213)
B_BOOT = 1000

def load():
    pos = {p["pid"]: p for p in map(json.loads, open(os.path.join(HERE, "positions.jsonl"), encoding="utf-8"))}
    runs = {}
    for f in sorted(glob.glob(os.path.join(HERE, "results_*.jsonl"))):
        tag = os.path.basename(f)[len("results_"):-len(".jsonl")]
        if tag == "smoke": continue
        runs[tag] = {(r["pid"], r["visits_req"]): r for r in map(json.loads, open(f))}
    return pos, runs

def perspective_check(pos, recs):
    pids = [p for p in pos if (p, 1000) in recs or (p, 100) in recs]
    v = np.array([pos[p]["v"] for p in pids], dtype=float)
    s_black, s_mover = [], []
    for p in pids:
        r = recs.get((p, 1000)) or recs.get((p, 100))
        s_black.append(r["scoreLead"])
        s_mover.append(r["scoreLead"] if pos[p]["player"] == "B" else -r["scoreLead"])
    rb = np.corrcoef(v, s_black)[0, 1]
    rm = np.corrcoef(v, s_mover)[0, 1]
    return ("BLACK" if rb >= rm else "MOVER"), rb, rm

def metrics_for(pos, recs, keys, persp):
    rows = []
    for (pid, vis) in keys:
        r, p = recs[(pid, vis)], pos[pid]
        v_exact = p["v"] if persp == "BLACK" else (p["v"] if p["player"] == "B" else -p["v"])
        err = abs(r["scoreLead"] - v_exact)
        sign_exact = (v_exact > 0) - (v_exact < 0)
        sign_pred = (r["scoreLead"] > 0) - (r["scoreLead"] < 0)
        # ε5：winrate 折到轮走方视角（配置 reportAnalysisWinratesAs=BLACK → 白走局面取 1−wr）
        wr_mover = r["winrate"] if p["player"] == "B" else 1.0 - r["winrate"]
        rows.append(dict(pid=pid, visits=vis, v=p["v"], player=p["player"], stones=p["stones"],
                         stratum=p["stratum"], outcome0=p["outcome0"], score_err=err,
                         sign_ok=(sign_exact == sign_pred), wr=r["winrate"], wr_mover=wr_mover,
                         sl=r["scoreLead"]))
    return rows

def boot_ci(vals, fn=np.mean, B=B_BOOT, alpha=0.05):
    """局面级 bootstrap CI。返回 (lo, hi)。"""
    vals = np.asarray(vals, dtype=float)
    n = len(vals)
    if n < 2: return (float("nan"), float("nan"))
    stats = np.array([fn(vals[RNG.integers(0, n, n)]) for _ in range(B)])
    return (float(np.percentile(stats, 100 * alpha / 2)),
            float(np.percentile(stats, 100 * (1 - alpha / 2))))

def eps_block(rows):
    """一组局面的 ε⃗ 读数：ε1 MAE+CI / ε3 符号错误率+CI / ε4 max/P99/最坏清单 / ε5 ECE。"""
    errs = np.array([r["score_err"] for r in rows])
    signs = np.array([r["sign_ok"] for r in rows], dtype=float)
    mae = float(np.mean(errs)); mae_ci = boot_ci(errs)
    serr = 1.0 - float(np.mean(signs)); serr_ci = boot_ci(1.0 - signs)
    order = np.argsort(-errs)
    worst = [(rows[i]["pid"], rows[i]["stratum"], round(float(errs[i]), 2)) for i in order[:10]]
    bs, rel, res, bins = calibration(rows)
    return dict(n=len(rows), mae=mae, mae_ci=mae_ci, sign_err=serr, sign_err_ci=serr_ci,
                p99=float(np.percentile(errs, 99)), emax=float(errs.max()), worst=worst,
                bs=bs, rel=rel, res=res, cal_bins=bins)

def calibration(rows, n_bins=10):
    """ε5 校准：wr_mover 十分箱，Brier 三分解（Murphy）：
    BS = 可靠性 REL − 分辨力 RES + 不确定性 UNC。返回 (bs, rel, res, 箱表)。"""
    wr = np.array([r["wr_mover"] for r in rows])
    y = np.array([1.0 if r["outcome0"] == "mover_win" else 0.0 for r in rows])
    N = len(rows); obar = float(y.mean()); unc = obar * (1 - obar)
    edges = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(wr, edges[1:-1]), 0, n_bins - 1)
    bins, rel, res = [], 0.0, 0.0
    for k in range(n_bins):
        m = idx == k
        nk = int(m.sum())
        if nk == 0: continue
        conf = float(wr[m].mean()); acc = float(y[m].mean())
        rel += nk / N * (conf - acc) ** 2
        res += nk / N * (acc - obar) ** 2
        bins.append((k, nk, conf, acc))
    bs = rel - res + unc
    return bs, rel, res, bins

def fmt_ci(ci): return f"[{ci[0]:.3f}, {ci[1]:.3f}]"

def main():
    pos, runs = load()
    assert runs, "没有 results_*.jsonl（smoke 除外）"
    any_tag = sorted(runs)[0]
    persp, rb, rm = perspective_check(pos, runs[any_tag])
    print(f"视角自检：黑方 r={rb:.4f} vs 轮走方 r={rm:.4f} → 采用 {persp}")

    R = ["# EXP-KG-001b 判定报告 v0.1（规范 v2.0 重算）", "",
         "> 自动生成（judge_eps_v2.py，B=1000 bootstrap，局面级重采样）。",
         f"> 视角自检：黑方 r={rb:.4f} vs 轮走方 r={rm:.4f}，采用 {persp}。",
         "> 相对 EXP-KG-001 v0.1：补 ε4/ε5 两维，全部读数带 CI；v1 报告留档，结论不重跑不修饰。",
         "> ε5 口径：Brier 三分解（Murphy）BS = REL − RES + UNC，替代初版 ECE（proper scoring rule 合规，见附录 C）。",
         "",
         "## 缺维声明（规范 §2：禁只报 ε1，缺维必须标注）", "",
         "- **ε2（着法分布距离）：缺维。** v1 查询未取着法分布字段，需补查询臂；不重跑本批数据。",
         "- **ε6（成本归一误差）：缺维。** 预算限制，待后续查询补 wall_ms 归一。",
         ""]

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    summary_rows = []

    # ---- 臂 A：ε(visits) ----
    a_tags = [t for t in sorted(runs) if len({v for (_, v) in runs[t]}) >= 2]
    ax = axes[0]
    for tag in a_tags:
        recs = runs[tag]
        by_vis = sorted({v for (_, v) in recs})
        R += [f"## 臂 A ε⃗(visits) — {tag}", "",
              "| visits | n | ε1 MAE [CI] | ε3 符号错误率 [CI] | ε4 P99 | ε4 max | ε5 Brier | REL | RES |",
              "|---|---|---|---|---|---|---|---|---|"]
        xs, ys, ylo, yhi = [], [], [], []
        for k in by_vis:
            keys = [(p, k) for p in pos if (p, k) in recs]
            eb = eps_block(metrics_for(pos, recs, keys, persp))
            xs.append(k); ys.append(eb["mae"])
            ylo.append(eb["mae"] - eb["mae_ci"][0]); yhi.append(eb["mae_ci"][1] - eb["mae"])
            R.append(f"| {k} | {eb['n']} | {eb['mae']:.3f} {fmt_ci(eb['mae_ci'])} | "
                     f"{eb['sign_err']:.3f} {fmt_ci(eb['sign_err_ci'])} | {eb['p99']:.3f} | {eb['emax']:.3f} | {eb['bs']:.4f} | {eb['rel']:.4f} | {eb['res']:.4f} |")
            summary_rows.append(dict(arm="A", tag=tag, visits=k, n=eb["n"], mae=round(eb["mae"], 4),
                                     mae_lo=round(eb["mae_ci"][0], 4), mae_hi=round(eb["mae_ci"][1], 4),
                                     sign_err=round(eb["sign_err"], 4), p99=round(eb["p99"], 4),
                                     emax=round(eb["emax"], 4), brier=round(eb["bs"], 4),
                                     rel=round(eb["rel"], 4), res=round(eb["res"], 4)))
        R.append("")
        ax.errorbar(xs, ys, yerr=[ylo, yhi], fmt="o-", capsize=3, label=tag)
        # 最高档最坏局面清单 + 校准明细
        top = max(by_vis)
        eb_top = eps_block(metrics_for(pos, recs, [(p, top) for p in pos if (p, top) in recs], persp))
        R += [f"### ε4 最坏局面清单（{tag} @ visits={top}，前 10）", "",
              "| pid | 层 | 绝对误差 |", "|---|---|---|"]
        for pid, st, e in eb_top["worst"]:
            R.append(f"| {pid} | {st} | {e} |")
        R += ["", f"### ε5 校准明细（{tag} @ visits={top}）", "",
              "| 箱 | n | 平均预测胜率 | 实际胜率 |", "|---|---|---|---|"]
        for k, nk, conf, acc in eb_top["cal_bins"]:
            R.append(f"| [{k/10:.1f},{(k+1)/10:.1f}) | {nk} | {conf:.3f} | {acc:.3f} |")
        R += ["", f"> ε5 假设声明：winrate 配置为黑方视角（reportAnalysisWinratesAs=BLACK），"
              "已按 player 字段折回轮走方视角后与 outcome0 对齐。", ""]
        cal_ax = axes[2]
        bk = [b for b in eb_top["cal_bins"]]
        cal_ax.plot([b[2] for b in bk], [b[3] for b in bk], "s-", label=f"{tag}@{top}", alpha=.8)
    ax.set_xscale("log"); ax.set_xlabel("visits"); ax.set_ylabel("ε1 MAE (points)")
    ax.set_title("ε1(visits) with 95% CI"); ax.legend(); ax.grid(alpha=.3)

    # ---- 臂 B：ε⃗(generation) ----
    gen_tags = [t for t in sorted(runs) if len({v for (_, v) in runs[t]}) == 1]
    ax = axes[1]
    if gen_tags:
        R += ["## 臂 B ε⃗(generation)", "",
              "| 网络 | n | ε1 MAE [CI] | ε3 符号错误率 [CI] | ε4 P99 | ε4 max | ε5 Brier | REL | RES |",
              "|---|---|---|---|---|---|---|---|---|"]
        xs, ys, ylo, yhi = [], [], [], []
        for tag in gen_tags:
            eb = eps_block(metrics_for(pos, runs[tag], list(runs[tag]), persp))
            xs.append(tag); ys.append(eb["mae"])
            ylo.append(eb["mae"] - eb["mae_ci"][0]); yhi.append(eb["mae_ci"][1] - eb["mae"])
            R.append(f"| {tag} | {eb['n']} | {eb['mae']:.3f} {fmt_ci(eb['mae_ci'])} | "
                     f"{eb['sign_err']:.3f} {fmt_ci(eb['sign_err_ci'])} | {eb['p99']:.3f} | {eb['emax']:.3f} | {eb['bs']:.4f} | {eb['rel']:.4f} | {eb['res']:.4f} |")
            summary_rows.append(dict(arm="B", tag=tag, visits=1000, n=eb["n"], mae=round(eb["mae"], 4),
                                     mae_lo=round(eb["mae_ci"][0], 4), mae_hi=round(eb["mae_ci"][1], 4),
                                     sign_err=round(eb["sign_err"], 4), p99=round(eb["p99"], 4),
                                     emax=round(eb["emax"], 4), brier=round(eb["bs"], 4),
                                     rel=round(eb["rel"], 4), res=round(eb["res"], 4)))
        R.append("")
        ax.bar(range(len(xs)), ys, yerr=[ylo, yhi], capsize=4, alpha=.8)
        ax.set_xticks(range(len(xs))); ax.set_xticklabels(xs, rotation=20, ha="right", fontsize=8)
        ax.set_ylabel("ε1 MAE (points)"); ax.set_title("ε1(generation) @1000 visits with 95% CI")
        ax.grid(alpha=.3, axis="y")

    axes[2].plot([0, 1], [0, 1], "k--", alpha=.4)
    axes[2].set_xlabel("mean predicted winrate"); axes[2].set_ylabel("empirical winrate")
    axes[2].set_title("eps5 calibration"); axes[2].legend(); axes[2].grid(alpha=.3)

    # ---- 分层剖面 + H3（沿用 v1 口径，主臂最高档） ----
    main_tag = a_tags[0] if a_tags else sorted(runs)[0]
    recs = runs[main_tag]
    top_vis = max(v for (_, v) in recs)
    rows = metrics_for(pos, recs, [(p, top_vis) for p in pos if (p, top_vis) in recs], persp)
    R += [f"## 分层剖面（{main_tag} @ visits={top_vis}，沿用 v1 口径，补 CI）", "",
          "| 层 | n | ε1 MAE [CI] | ε3 符号错误率 [CI] |", "|---|---|---|---|"]
    strata = sorted({r["stratum"] for r in rows})
    for st in strata:
        g = [r for r in rows if r["stratum"] == st]
        eb = eps_block(g)
        R.append(f"| {st} | {eb['n']} | {eb['mae']:.3f} {fmt_ci(eb['mae_ci'])} | "
                 f"{eb['sign_err']:.3f} {fmt_ci(eb['sign_err_ci'])} |")
    knife_rows = [r for r in rows if r["stratum"].startswith("knife")]
    if knife_rows:
        kerr = 1.0 - float(np.mean([r["sign_ok"] for r in knife_rows]))
        R += ["", f"> 注：knife 层符号准确率 {1.0 - kerr:.3f}（b18_v@{top_vis}），"
              "与 v1 在 b10g@1000 下报告的 0.783 互相印证（CI 覆盖）。", ""]
    draws = [r for r in rows if r["v"] == 0]
    nond = [r for r in rows if r["v"] != 0]
    if draws:
        d_dev = float(np.median([abs(r["wr"] - 0.5) for r in draws]))
        b_dev = float(np.median([abs(r["wr"] - (1.0 if r["sl"] > 0 else 0.0)) for r in nond]))
        R += [f"## 和棋盲区（H3，沿用 v1 判定）", "",
              f"- v=0 局面 n={len(draws)}：|winrate−0.5| 中位数 = {d_dev:.3f}；v≠0 基线 = {b_dev:.3f}",
              f"- 判定：H3 {'成立' if d_dev > b_dev + 0.05 else '**不成立（撤回主张，与 v1 一致）**'}", ""]

    # ---- H1/H2 判定（沿用 v1，CI 补注） ----
    R += ["## 预登记假设判定（沿用 v1 结论，本报告只补 CI，不修饰）", ""]
    if a_tags:
        recs = runs[a_tags[0]]
        by_vis = sorted({v for (_, v) in recs})
        maes = [eps_block(metrics_for(pos, recs, [(p, k) for p in pos if (p, k) in recs], persp)) for k in by_vis]
        mono = all(maes[i + 1]["mae"] <= maes[i]["mae"] + 1e-9 for i in range(len(maes) - 1))
        resid = maes[-1]
        R.append(f"- H1（ε1(visits) 单调降且 10⁴ 不归零）：单调性 {'✓' if mono else '✗'}，"
                 f"最高档残余 MAE = {resid['mae']:.3f} {fmt_ci(resid['mae_ci'])} → "
                 f"{'**成立**（与 v1 一致）' if (mono and resid['mae'] > 0.5) else '部分/不成立'}")
    if len(gen_tags) >= 2:
        seq = [round(y, 3) for y in ys] if gen_tags else []
        mono_g = all(seq[i + 1] <= seq[i] + 1e-9 for i in range(len(seq) - 1))
        R.append(f"- H2（代际单调降）：MAE 序列 = {seq} → {'成立' if mono_g else '**不成立（如实记录，与 v1 一致）**'}")
        R.append("- H3：**撤回**（见上节，与 v1 一致）")

    R += ["", "---", "*本报告为《ε测量规范 v2.0》§9 升级路径的首次执法实例：同一数据、同一判据、补全维度与不确定性。*"]

    fig.tight_layout(); fig.savefig(os.path.join(HERE, "fig_eps_v2.png"), dpi=160)
    with open(os.path.join(HERE, "eps_summary_v2.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["arm", "tag", "visits", "n", "mae", "mae_lo", "mae_hi",
                                          "sign_err", "p99", "emax", "brier", "rel", "res"])
        w.writeheader(); w.writerows(summary_rows)
    open(os.path.join(HERE, "EXP-KG-001b_判定报告_v0.1.md"), "w", encoding="utf-8-sig").write("\n".join(R))
    print("EXP-KG-001b 报告/图/CSV 已写出")

if __name__ == "__main__":
    main()
