# -*- coding: utf-8 -*-
"""analyze_replay.py — EXP-MUT-001 判定统计（方案 v0.2 §4 判据执法）

运行参数钉于数据前（重放手册_v0.1 §D，与方案 v0.2 同效力）：
  - 存活率分母 = alive + killed（illformed 剔除但按算子单列计数；
    timeout / ctx_broken 整批剔除并单列计数）；
  - 主对比：存活率(强化) vs 存活率(弱化)；
    "可分" ⇔ Δ = 弱化 − 强化 的 95% 聚类 bootstrap CI 下界 > 0
    （聚类单位 = tid，B=1000，seed=20261213）；
  - T0：扰动组存活数必须为 0 且控制组全活，否则流程作废、结果不发布；
  - 两口径分解（方案 §4.3 混杂注记）：按 proof_kind 分层报存活率，
    报告不得只报合成分；
  - 等价变异体纪律（方案 §6）：存活者即"疑似等价/证明自适应"档，
    按算子给比例，不得隐瞒。

输入：replay_results.jsonl + t0_results.jsonl + mutants_labeled.jsonl
输出：analysis_summary.md（判定章 + 表）+ survival_table.csv
"""
import json, csv, random, argparse
from collections import defaultdict

SEED, B = 20261213, 1000

def load_jsonl(p):
    try:
        with open(p, encoding="utf-8") as f:
            return [json.loads(l) for l in f if l.strip()]
    except FileNotFoundError:
        return []

def boot_ci(items, cluster_key, stat, b=B, seed=SEED):
    """聚类 bootstrap：items 列表，cluster_key(it) 聚类单位，stat(list)->float。"""
    clusters = defaultdict(list)
    for it in items:
        clusters[cluster_key(it)].append(it)
    keys = list(clusters)
    rng = random.Random(seed)
    vals = []
    for _ in range(b):
        samp = [it for k in rng.choices(keys, k=len(keys)) for it in clusters[k]]
        vals.append(stat(samp))
    vals.sort()
    return stat(items), vals[int(0.025 * b)], vals[int(0.975 * b) - 1]

def rate(rows):
    a = sum(1 for r in rows if r["verdict"] == "alive")
    k = sum(1 for r in rows if r["verdict"] == "killed")
    return a / (a + k) if (a + k) else float("nan")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="replay_results.jsonl")
    ap.add_argument("--t0", default="t0_results.jsonl")
    ap.add_argument("--mutants", default="mutants_labeled.jsonl")
    ap.add_argument("--out", default="analysis_summary.md")
    args = ap.parse_args()

    mut = {m["mid"]: m for m in load_jsonl(args.mutants)}
    rows = []
    for r in load_jsonl(args.results):
        if r["kind"] != "mutant":
            continue
        m = mut.get(r["key"])
        if m is None:
            continue
        rows.append(dict(r, tid=m["tid"], operator=m["operator"],
                         direction=m["direction"], proof_kind=""))
    t0 = load_jsonl(args.t0)

    L = ["# EXP-MUT-001 判定统计（analyze_replay.py 自动生成）", ""]
    # ── 死刑条件 2：T0 ─────────────────────────────
    t0c = [r for r in t0 if r["kind"] == "t0_control" and r["verdict"] == "alive"]
    t0c_n = sum(1 for r in t0 if r["kind"] == "t0_control")
    t0p_alive = [r for r in t0 if r["kind"] == "t0_perturbed" and r["verdict"] == "alive"]
    t0p_n = sum(1 for r in t0 if r["kind"] == "t0_perturbed")
    t0_pass = (len(t0c) == t0c_n and len(t0p_alive) == 0)
    L += ["## 死刑条件 2（T0 校准）",
          f"- 控制组存活 {len(t0c)}/{t0c_n}（要求=全部）",
          f"- 扰动组存活 {len(t0p_alive)}/{t0p_n}（要求=0）",
          f"- **判定：{'PASS' if t0_pass else 'FAIL——流程作废，全部结果不得发布'}**", ""]

    # ── 剔除台账 ─────────────────────────────────
    from collections import Counter
    vc = Counter(r["verdict"] for r in rows)
    L += ["## 剔除台账", f"- {dict(vc)}",
          "- illformed / timeout / ctx_broken 不进存活率分母（按钉死规则）", ""]

    # ── 主对比 ───────────────────────────────────
    def group(d):
        return [r for r in rows if r["direction"] == d
                and r["verdict"] in ("alive", "killed")]
    gS, gW = group("强化"), group("弱化")
    ptS, loS, hiS = boot_ci(gS, lambda r: r["tid"], rate)
    ptW, loW, hiW = boot_ci(gW, lambda r: r["tid"], rate)
    both = [(r["direction"], r["tid"], r["verdict"]) for r in gS + gW]
    clusters = defaultdict(list)
    for r in both:
        clusters[r[1]].append(r)
    keys = list(clusters)
    rng = random.Random(SEED)
    deltas = []
    for _ in range(B):
        samp = [r for k in rng.choices(keys, k=len(keys)) for r in clusters[k]]
        deltas.append(rate([r for r in samp if r[0] == "弱化"])
                      - rate([r for r in samp if r[0] == "强化"]))
    deltas.sort()
    d_pt = rate(gW) - rate(gS)
    d_lo, d_hi = deltas[int(0.025 * B)], deltas[int(0.975 * B) - 1]
    separable = d_lo > 0
    L += ["## 死刑条件 1（可分性，主对比）",
          f"- 存活率(强化) = {ptS:.3f} [{loS:.3f}, {hiS:.3f}]（n={len(gS)}）",
          f"- 存活率(弱化) = {ptW:.3f} [{loW:.3f}, {hiW:.3f}]（n={len(gW)}）",
          f"- Δ = {d_pt:.3f} [{d_lo:.3f}, {d_hi:.3f}]（聚类 bootstrap，单位 tid）",
          f"- **判定：{'可分——方法活' if separable else '不可分——方法废，不往下做'}**", ""]

    # ── 算子×方向 剖面 ──────────────────────────
    L += ["## 存活剖面（算子 × 方向，疑似等价档如实公开）",
          "| 算子 | 方向 | 存活/基数 | 存活率 | illformed |", "|---|---|---|---|---|"]
    cell = defaultdict(list)
    ill = Counter()
    for r in rows:
        if r["verdict"] in ("alive", "killed"):
            cell[(r["operator"], r["direction"])].append(r)
        elif r["verdict"] == "illformed":
            ill[(r["operator"], r["direction"])] += 1
    with open("survival_table.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["operator", "direction", "alive", "killed", "survival", "illformed"])
        for (op, d), rs in sorted(cell.items()):
            a = sum(1 for r in rs if r["verdict"] == "alive")
            k = len(rs) - a
            L.append(f"| {op} | {d} | {a}/{a+k} | {a/(a+k):.3f} | {ill[(op,d)]} |")
            w.writerow([op, d, a, k, f"{a/(a+k):.3f}", ill[(op, d)]])
    L.append("")

    # ── 两口径分解（proof_kind 分层）──────────────
    L += ["## 两口径分解注记",
          "- 存活率同时含'证明鲁棒性'与'陈述紧致性'（方案 §4.3 预登记混杂）；",
          "  按 proof_kind（tactic/term）分层的存活率见 survival_by_proofkind.csv，",
          "  判定报告正文不得只报合成分。"]
    pk = defaultdict(list)
    import os
    if os.path.exists("proofs.jsonl"):
        proof_kind = {p["tid"]: p["proof_kind"] for p in load_jsonl("proofs.jsonl")}
        for r in rows:
            if r["verdict"] in ("alive", "killed"):
                pk[proof_kind.get(r["tid"], "?")].append(r)
    with open("survival_by_proofkind.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["proof_kind", "alive", "killed", "survival"])
        for knd, rs in sorted(pk.items()):
            a = sum(1 for r in rs if r["verdict"] == "alive")
            w.writerow([knd, a, len(rs) - a, f"{a/len(rs):.3f}"])

    with open(args.out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"判定统计写出 {args.out}；主对比 Δ={d_pt:.3f} [{d_lo:.3f},{d_hi:.3f}]，"
          f"可分性={'PASS' if separable else 'FAIL'}，T0={'PASS' if t0_pass else 'FAIL'}")

if __name__ == "__main__":
    main()
