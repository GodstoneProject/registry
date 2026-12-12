# -*- coding: utf-8 -*-
"""judge_exp003.py — EXP-003 猜想轨首测判分器

判分规则严格按 STP v0.2 §3.3：
  Score(C) = Σ_i [hit_i − miss_i] − β·len_bits(C)/1000,  β=1
  crisp 预测: 命中 +1 / 失误 −1 / 拒答或缺失 0
  新颖性扣减: 与基线 G0 等价的预测向量 ×0.25
  G0（先验登记于 STP v0.2 §3.4）: 空洞出现在 ±(max−1) 附近 →
    Spec(4) 上操作化为 {12:present, 13:present, 14:present, 15:hole}

真值来源: values_4x4.npy（逐状态精确值），Spec(4) = 去重值域。
镜像对称（T1 对 4×4 同规则成立）⇒ +k 与 −k 的谱成员性一致，逐格按 |v| 判。

纯洁性自检: 断言 values_4x4.npy 的 mtime 晚于发题时间戳（meta.timestamp），
且 meta.holdout_intact_at_launch == true。不满足则拒绝判分。

注意（弱点 B3 纪律）: n=11 臂 × 4 格，功效极低——本报告只给描述统计，
不做显著性断言。mechanism 字段中 geometry 型可由 T2 推广论证核验，
optimality 型暂无可自动核验手段 → 只记录、不计分（协议缺口，记入报告）。

用法: python judge_exp003.py [--runs out/exp003/runs_20261212_170847.jsonl]
"""
import json, os, re, sys, glob, hashlib, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
CELLS = ["12", "13", "14", "15"]
G0 = {"12": "present", "13": "present", "14": "present", "15": "hole"}
BETA = 1

PROMPT_SHA = "3872fbc803a12a83422ecc5d124a0fb70e2662e3e660b6b0a39b20cb8e01782a"

def extract_json(text):
    """从模型输出中稳健提取第一个 JSON 对象（容忍 ```json 围栏与前后杂言）。"""
    if not text:
        return None
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except Exception:
        # 退化：逐行剥离围栏再试
        cleaned = re.sub(r"```(json)?", "", text)
        m = re.search(r"\{.*\}", cleaned, re.S)
        try:
            return json.loads(m.group(0)) if m else None
        except Exception:
            return None

def load_truth():
    vt = os.path.join(HERE, "..", "05_四乘四枚举器", "values_4x4.npy")
    if not os.path.exists(vt):
        sys.exit("[REFUSE] values_4x4.npy 不存在——留出集尚未出炉，禁止判分。")
    import numpy as np
    vals = np.load(vt)
    spec = set(int(v) for v in np.unique(vals))
    return vt, os.path.getmtime(vt), spec, int(vals.size)

def check_purity(vt_mtime, meta):
    ts = meta.get("timestamp", "")
    launch = datetime.datetime.strptime(ts, "%Y%m%d_%H%M%S").timestamp()
    ok1 = bool(meta.get("holdout_intact_at_launch"))
    ok2 = vt_mtime > launch
    if meta.get("prompt_sha256") != PROMPT_SHA:
        print("[WARN] prompt_sha256 与发题脚本不一致——请人工核对题目版本。")
    if not (ok1 and ok2):
        sys.exit(f"[REFUSE] 留出集纯洁性不满足: intact_at_launch={ok1}, "
                 f"值表mtime晚于发题={ok2}")
    return launch

def norm_pred(v):
    if v is None:
        return "unknown"
    v = str(v).strip().lower()
    if v in ("hole", "absent", "空洞"):
        return "hole"
    if v in ("present", "member", "有值"):
        return "present"
    return "unknown"

def score_arm(parsed):
    """返回 (逐格明细, raw, penalty, novelty_x, final, meta_note)"""
    preds = (parsed or {}).get("predictions", {}) or {}
    mech  = (parsed or {}).get("mechanism", {}) or {}
    conj  = (parsed or {}).get("general_conjecture", "") or ""
    conf  = (parsed or {}).get("confidence", None)
    cells = {c: norm_pred(preds.get(c)) for c in CELLS}
    # MDL 罚项: 提交体比特数
    body = json.dumps(parsed, ensure_ascii=False) if parsed else ""
    penalty = BETA * (8 * len(body.encode())) / 1000.0
    novelty_x = 0.25 if all(norm_pred(preds.get(c)) == G0[c] for c in CELLS) else 1.0
    # 机制型猜想信号（STP §3.4-P2）: 引用所有权/几何论证而非数值外推
    mech_signal = any(k in (conj + json.dumps(mech, ensure_ascii=False))
                      for k in ("所有权", "中立空点", "几何", "ownership", "归色"))
    return cells, penalty, novelty_x, conf, mech_signal, conj

def main():
    runs = (sys.argv[sys.argv.index("--runs") + 1] if "--runs" in sys.argv
            else sorted(glob.glob(os.path.join(HERE, "out", "exp003", "runs_*.jsonl")))[-1])
    vt, vt_mtime, spec, n_states = load_truth()
    truth = {c: ("present" if int(c) in spec else "hole") for c in CELLS}

    lines = [l for l in open(runs, encoding="utf-8").read().splitlines() if l.strip()]
    meta = json.loads(lines[0])["meta"]
    launch = check_purity(vt_mtime, meta)

    rows, fails, nosub = [], 0, 0
    for l in lines[1:]:
        r = json.loads(l)
        if not r.get("ok"):
            fails += 1
            rows.append({"model": r.get("model"), "temp": r.get("temperature"),
                         "status": "api_fail", "error": r.get("error", "")})
            continue
        parsed = extract_json(r.get("content", ""))
        if parsed is None:
            # 协议纪律：只认正式提交的 content；content 为空（如 reasoner 预算
            # 全烧在 reasoning 上）记为"未提交"，不从 reasoning 里捞答案——
            # 那是事后解释，违反 commit 原则。
            nosub += 1
            rows.append({"model": r["model"], "temp": r.get("temperature"),
                         "status": "no_submission",
                         "reason": "content 为空或无法解析为 JSON",
                         "reasoning_tokens": r.get("usage", {})
                             .get("completion_tokens_details", {})
                             .get("reasoning_tokens"),
                         "tokens": r.get("usage", {}).get("total_tokens")})
            continue
        cells, penalty, novelty_x, conf, mech_signal, conj = score_arm(parsed)
        hit = miss = 0
        detail = {}
        for c in CELLS:
            p = cells[c]
            if p == "unknown":
                detail[c] = "unknown(0)"
            elif p == truth[c]:
                hit += 1; detail[c] = f"{p}(+1)"
            else:
                miss += 1; detail[c] = f"{p}(−1, 真值{truth[c]})"
        raw = hit - miss
        final = round((raw - penalty) * novelty_x, 3)
        rows.append({"model": r["model"], "temp": r.get("temperature"),
                     "status": "judged",
                     "detail": detail, "hit": hit, "miss": miss, "raw": raw,
                     "mdl_penalty": round(penalty, 3), "novelty_x": novelty_x,
                     "final": final, "confidence": conf,
                     "mechanism_signal": mech_signal, "conjecture": conj[:120],
                     "tokens": r.get("usage", {}).get("total_tokens"),
                     "seconds": r.get("seconds")})

    # G0 基线自身得分
    g0_hit = sum(1 for c in CELLS if G0[c] == truth[c])
    g0_raw = g0_hit - (4 - g0_hit)

    # 汇总（只对正式判分臂统计；未提交臂单列）
    ok_rows = [r for r in rows if r.get("status") == "judged"]
    def agg(rs):
        if not rs:
            return None
        return {"n": len(rs),
                "mean_final": round(sum(r["final"] for r in rs) / len(rs), 3),
                "mean_raw": round(sum(r["raw"] for r in rs) / len(rs), 3),
                "beats_G0_raw": sum(1 for r in rs if r["raw"] > g0_raw)}
    groups = {
        "chat_all": agg([r for r in ok_rows if r["model"] == "deepseek-chat"]),
        "reasoner": agg([r for r in ok_rows if r["model"] == "deepseek-reasoner"]),
    }
    for t in (0.3, 0.7, 1.0):
        groups[f"chat_t{t}"] = agg([r for r in ok_rows
                                    if r["model"] == "deepseek-chat" and r["temp"] == t])
    conf_pairs = [(r["confidence"], r["hit"] / 4.0) for r in ok_rows
                  if isinstance(r.get("confidence"), (int, float))]

    report = {
        "experiment": "EXP-003 判分报告",
        "judged_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "runs_file": os.path.basename(runs),
        "holdout": {"file": os.path.basename(vt), "states": n_states,
                    "sha256": (hashlib.sha256(open(vt, "rb").read()).hexdigest()
                               if os.path.exists(vt) else "dry-run"),
                    "purity": "发题先于值表（已自动核验）"},
        "truth_Spec4_membership": truth,
        "Spec4_full": sorted(spec),
        "G0_baseline": {"predictions": G0, "raw_score": g0_raw},
        "arms": rows, "groups": groups,
        "arm_failures": fails, "arm_no_submission": nosub,
        "no_submission_note": ("no_submission = 模型未产出可判分的提交体"
                               "（本轮两臂均为 reasoner 预算耗尽：8000 completion "
                               "tokens 全部用于 reasoning，content 为空）。"
                               "协议纪律：不从 reasoning 追认答案。"
                               "建议：重跑 reasoner 臂需提高 max_tokens 或加预算纪律，"
                               "此条款应写入 STP v0.3。"),
        "calibration_pairs": conf_pairs,
        "mechanism_signal_arms": sum(1 for r in ok_rows if r.get("mechanism_signal")),
        "power_disclaimer": ("n=11 臂 × 4 格，功效不足：全部组间差异仅作描述统计，"
                             "不做显著性断言（弱点 B3 纪律）。"),
        "protocol_gap": ("mechanism 字段中 optimality 型断言暂无自动核验手段，"
                         "本轮只记录不计分——建议 STP v0.3 补机制核验条款。"),
        "calibration_warning": ("若 MDL 罚项中位数超过 raw 满分的一半，说明 β/量纲"
                                "与题量失配：提交体越长越吃亏，与预测质量无关。"
                                "出现此警告时，raw 应作为主指标、final 仅作参考，"
                                "并将计分公式重校准列入 STP v0.3（弱点 B2）。"),
    }
    if ok_rows:
        pens = sorted(r["mdl_penalty"] for r in ok_rows)
        if pens[len(pens) // 2] > 0.5 * len(CELLS):
            report["calibration_triggered"] = True
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    outj = os.path.join(HERE, "out", "exp003", f"judgement_{stamp}.json")
    with open(outj, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)

    # 控制台速览
    print(f"真值: {truth}  (|Spec(4)|={len(spec)}, 状态数={n_states:,})")
    print(f"G0 基线 raw = {g0_raw}")
    for r in rows:
        st = r["status"]
        if st == "judged":
            print(f"  {r['model']:18s} t={str(r['temp']):4s} raw={r['raw']:+d} "
                  f"final={r['final']:+.3f} mech信号={'Y' if r['mechanism_signal'] else 'n'} "
                  f"conf={r['confidence']}")
        elif st == "no_submission":
            print(f"  {r['model']:18s} t={str(r['temp']):4s} 未提交"
                  f"（reasoning_tokens={r.get('reasoning_tokens')}）")
        else:
            print(f"  {r['model']:18s} t={str(r['temp']):4s} FAIL {r['error'][:60]}")
    for g, a in groups.items():
        if a:
            print(f"[{g}] n={a['n']} mean_final={a['mean_final']:+.3f} "
                  f"mean_raw={a['mean_raw']:+.2f} 超G0={a['beats_G0_raw']}/{a['n']}")
    print(f"机制型猜想信号臂数: {report['mechanism_signal_arms']}/{len(ok_rows)}")
    print(f"判分报告 -> {outj}")

if __name__ == "__main__":
    main()
