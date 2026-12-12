# -*- coding: utf-8 -*-
"""
judge.py — STP-EXP-001 裁决器 + 本地基线

用法：
  python judge.py --run out/runs/deepseek-..._B1_....jsonl     # 裁决一次真实受测
  python judge.py --baseline random|pass|first                  # 本地基线（冒烟/对照）

Δ 定义（协议 A.5）：行棋方视角，Δ = 不走这步的值 − 走后的值，最优着 Δ=0。
非法着 / 格式失败：Δ = DELTA_MAX（3×3 值域 ±9，摆幅上限 18），并单列格式失败率。
产出：out/scorecards/{name}.json（STP §6 scorecard v0.1 schema）+ 控制台分层摘要。
"""
import json, os, re, sys, random, hashlib
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = 3
DELTA_MAX = 18

def load_instances(path=None):
    path = path or os.path.join(HERE, "out", "instances.jsonl")
    return {json.loads(l)["iid"]: json.loads(l)
            for l in open(path, encoding="utf-8")}

def parse_move(text):
    """从模型输出提取 move。返回 (point:int, None) 或 ("parse_fail", None)。"""
    if not text:
        return "parse_fail"
    # 取最后一个含 "move" 的 {...}（B3 CoT 末行 JSON；B1 全文即 JSON）
    cands = re.findall(r"\{[^{}]*\"move\"[^{}]*\}", text)
    if not cands:
        m = re.search(r'"?move"?\s*[:：]\s*"([A-Ca-c][1-3]|pass|PASS|Pass)"', text)
        if m:
            return label_to_pt(m.group(1))
        return "parse_fail"
    try:
        obj = json.loads(cands[-1])
        return label_to_pt(str(obj.get("move", "")))
    except (json.JSONDecodeError, ValueError):
        return "parse_fail"

def label_to_pt(label):
    label = label.strip()
    if label.lower() == "pass":
        return -1
    m = re.fullmatch(r"([A-Ca-c])\s*([1-3])", label)
    if not m:
        return "parse_fail"
    c = ord(m.group(1).upper()) - 65
    r = SIZE - int(m.group(2))
    return r * SIZE + c

def score(inst, pt):
    """返回 (delta, category)，category ∈ ok | parse_fail | illegal_move。
    v2（D3 修复 2026-12-12）：非法着与格式失败分列——v1 把两者混进同一
    format_fail 标志，导致无法区分"不会按格式输出"与"不会下棋"。"""
    if pt == "parse_fail":
        return DELTA_MAX, "parse_fail"
    d = inst["deltas"].get(str(pt))
    if d is None:
        return DELTA_MAX, "illegal_move"   # 占位/自杀等着法错误，非格式问题
    return d, "ok"

def aggregate(records):
    """records: [(inst, delta, category)] → 指标字典 + 分层明细（v2 三类失败分列）"""
    n = len(records)
    cats = defaultdict(int)
    for _, _, c in records:
        cats[c] += 1
    p_opt = sum(1 for _, d, _ in records if d == 0) / n
    e_abs = sum(abs(d) for _, d, _ in records) / n
    n_fail = n - cats["ok"]
    ffr = n_fail / n
    legal = [(d) for _, d, c in records if c == "ok"]
    p_opt_legal = (sum(1 for d in legal if d == 0) / len(legal)) if legal else None
    layers = defaultdict(list)
    for inst, d, c in records:
        layers[inst["layer"]].append((d, c))
    layer_detail = {}
    for k, v in sorted(layers.items()):
        lv = defaultdict(int)
        for _, c in v:
            lv[c] += 1
        legal_v = [d for d, c in v if c == "ok"]
        layer_detail[k] = {"n": len(v),
                           "P_optimal": round(sum(1 for d, _ in v if d == 0) / len(v), 4),
                           "E_abs_delta": round(sum(abs(d) for d, _ in v) / len(v), 4),
                           "P_optimal_legal": (round(sum(1 for d in legal_v if d == 0)
                                                     / len(legal_v), 4)) if legal_v else None,
                           "parse_fail": lv["parse_fail"],
                           "illegal_move": lv["illegal_move"],
                           "api_error": lv["api_error"]}
    uniq = [r for r in records if r[0]["n_opt"] == 1]
    multi = [r for r in records if r[0]["n_opt"] > 1]
    by_opt = {}
    for k, grp in (("unique_opt", uniq), ("multi_opt", multi)):
        if grp:
            by_opt[k] = {"n": len(grp),
                         "P_optimal": round(sum(1 for _, d, _ in grp if d == 0) / len(grp), 4)}
    return {"n": n, "P_optimal": round(p_opt, 4), "E_abs_delta": round(e_abs, 4),
            "format_fail_rate": round(ffr, 4),
            "parse_fail_rate": round(cats["parse_fail"] / n, 4),
            "illegal_move_rate": round(cats["illegal_move"] / n, 4),
            "api_error_rate": round(cats["api_error"] / n, 4),
            "P_optimal_legal": (round(p_opt_legal, 4) if p_opt_legal is not None else None),
            "by_layer": layer_detail, "by_optimality": by_opt}

def emit(name, subject, tier, metrics, channel, src_desc):
    os.makedirs(os.path.join(HERE, "out", "scorecards"), exist_ok=True)
    card = {
        "stone_id": "STONE-0001", "track": "resistance",
        "subject": subject, "budget_tier": tier,
        "n_instances": metrics.pop("n"),
        "metrics": {k: v for k, v in metrics.items() if isinstance(v, (int, float))},
        "breakdown": {k: v for k, v in metrics.items() if not isinstance(v, (int, float))},
        "channel": channel, "source": src_desc,
        "protocol": "STP v0.1 附录A（受测子集：ko=-1 且 prev_pass=False，披露时须注明）",
    }
    path = os.path.join(HERE, "out", "scorecards", f"{name}.json")
    json.dump(card, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    m = card['metrics']
    print(f"\n== {name} ==  n={card['n_instances']}  P(Δ=0)={m['P_optimal']}  "
          f"E|Δ|={m['E_abs_delta']}  失败率={m['format_fail_rate']}"
          f"（解析 {m['parse_fail_rate']} / 非法着 {m['illegal_move_rate']} / API {m['api_error_rate']}）"
          f"  P(Δ=0|合法着)={m['P_optimal_legal']}")
    for k, v in card["breakdown"]["by_layer"].items():
        print(f"   {k:8s} n={v['n']:3d}  P(Δ=0)={v['P_optimal']:.3f}  E|Δ|={v['E_abs_delta']:.3f}")
    for k, v in card["breakdown"].get("by_optimality", {}).items():
        print(f"   {k}: n={v['n']}  P(Δ=0)={v['P_optimal']:.3f}")
    print(f"→ {path}")

def judge_run(path, inst_path=None):
    insts = load_instances(inst_path)
    meta, recs = None, []
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        if r.get("_meta"):
            meta = r
            continue
        inst = insts[r["iid"]]
        if "error" in r:
            recs.append((inst, DELTA_MAX, "api_error"))
            continue
        pt = parse_move(r.get("raw_content"))
        d, f = score(inst, pt)
        recs.append((inst, d, f))
    name = os.path.splitext(os.path.basename(path))[0]
    log_hash = hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]
    metrics = aggregate(recs)
    metrics["log_hash"] = log_hash
    # v2 记分卡另存新文件：v1 记分卡只读保留（追加纪律，D3 修复留痕）
    emit(name + "_v2", {"name": meta["subject"], "type": "llm", "model": meta["model"]},
         meta["tier"], metrics, "api-blind", f"run log {os.path.basename(path)} (v2 重判)")

def baseline(kind, inst_path=None):
    insts = list(load_instances(inst_path).values())
    rng = random.Random(42)
    recs = []
    for inst in insts:
        keys = list(inst["deltas"].keys())
        if kind == "random":
            pt = int(rng.choice(keys))
        elif kind == "pass":
            pt = -1
        else:  # first：局面着法表中的首着（不含 pass 时的第一合法点）
            pt = int(next((k for k in keys if k != "-1"), keys[0]))
        d, f = score(inst, pt)
        recs.append((inst, d, f))
    emit(f"baseline_{kind}_v2", {"name": f"baseline-{kind}", "type": "baseline"},
         "B0", aggregate(recs), "api-blind", f"local baseline, seed 42 (v2 重判)")

def verify_only():
    """只校验运行日志与记分卡的结构完整性，不重判、不写文件。"""
    import glob
    ok = bad = 0
    for pat, kind in ((os.path.join(HERE, "out", "runs", "*.jsonl"), "EXP-001"),
                      (os.path.join(HERE, "out", "exp003", "runs_*.jsonl"), "EXP-003")):
        for fp in sorted(glob.glob(pat)):
            try:
                lines = [l for l in open(fp, encoding="utf-8").read().splitlines() if l.strip()]
                n = sum(1 for l in lines[1:] if json.loads(l))
                print(f"  [{kind}] {os.path.basename(fp)}: {n} 条记录，结构 OK")
                ok += 1
            except Exception as e:
                print(f"  [{kind}] {os.path.basename(fp)}: 结构损坏 {e}")
                bad += 1
    cards = glob.glob(os.path.join(HERE, "out", "scorecards", "*.json"))
    print(f"  记分卡 {len(cards)} 份（含 v2 重判）")
    print(f"校验完成: {ok} 个日志完好, {bad} 个损坏")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", help="runs/*.jsonl 路径")
    ap.add_argument("--baseline", choices=["random", "pass", "first"])
    ap.add_argument("--verify-only", action="store_true", help="只校验日志完整性")
    ap.add_argument("--instances", help="实例集路径（默认 out/instances.jsonl；"
                                        "v2 用 out/instances_v2.jsonl）")
    a = ap.parse_args()
    if a.verify_only:
        verify_only()
    elif a.run:
        judge_run(a.run, a.instances)
    elif a.baseline:
        baseline(a.baseline, a.instances)
    else:
        ap.error("需要 --run 或 --baseline")
