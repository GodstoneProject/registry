# -*- coding: utf-8 -*-
"""dirlabel.py — EXP-MUT-001 变异体方向标注器（方案 v0.2 §2 方向性条款）

把 mutants.jsonl 的每个变异体标注为 强化/弱化/侧向：
  强化：变异体比原陈述更难证（存活=真信号，说明原陈述"不紧"的信号弱）
  弱化：变异体是原陈述的推论（存活≈必然，不携带"紧"的信息——
        方案 v0.2 规定只计强化/侧向存活率，弱化轨单列）
  侧向：不可比（关系反转、常数改动等一般情形）

启发式规则（语法级，重放阶段可由 Lean elaboration 修正）：
  strict_nonstrict：结论部 < → ≤ 为弱化；≤ → < 为强化；
                    假设部（binder 内）方向相反（逆变性）；
  direction_reverse：一律侧向（关系整体反转一般不可比）；
  boundary_shift / constant_tweak：一律侧向（常数扰动一般不可比）；
  hypothesis_drop：一律强化（少假设=更强命题）；
  quantifier_swap：∀∃→∃∀ 为强化（存在前置是更强声称）。

输出：mutants_labeled.jsonl + direction_ledger.csv
"""
import json, csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def split_sig(sig):
    """签名拆成（假设部, 结论部）：主冒号 = 深度 0 处最后一个 ': ' 或 ':\\n'。"""
    depth, main = 0, -1
    for i, c in enumerate(sig):
        if c in "([{": depth += 1
        elif c in ")]}": depth -= 1
        elif c == ":" and depth == 0:
            main = i
    if main == -1: return "", sig
    return sig[:main], sig[main + 1:]

def locate_change(orig, mut):
    """判断改动落在假设部还是结论部。返回 'hyp' | 'concl' | 'mixed'"""
    oh, oc = split_sig(orig)
    mh, mc = split_sig(mut)
    in_h, in_c = (oh != mh), (oc != mc)
    if in_h and in_c: return "mixed"
    return "hyp" if in_h else "concl"

def label(m):
    op, orig, mut = m["operator"], m["original"], m["mutant"]
    if op == "direction_reverse": return "侧向"
    if op in ("boundary_shift", "constant_tweak"): return "侧向"
    if op == "hypothesis_drop": return "强化"
    if op == "quantifier_swap": return "强化"
    if op == "strict_nonstrict":
        where = locate_change(orig, mut)
        d = m["detail"]  # 形如 "≤→<" 或 "<→≤"
        weaker_relation = d.startswith("<") or d.startswith(">")  # < → ≤ 方向为关系变弱
        if where == "concl":
            return "弱化" if weaker_relation else "强化"
        if where == "hyp":
            return "强化" if weaker_relation else "弱化"
        return "侧向"
    return "侧向"

def main():
    src = os.path.join(HERE, "mutants.jsonl")
    mutants = [json.loads(l) for l in open(src, encoding="utf-8")]
    out, ledger = [], {}
    for m in mutants:
        lab = label(m)
        m2 = dict(m); m2["direction"] = lab
        out.append(m2)
        key = (m["operator"], lab)
        ledger[key] = ledger.get(key, 0) + 1
    with open(os.path.join(HERE, "mutants_labeled.jsonl"), "w", encoding="utf-8") as f:
        for m in out: f.write(json.dumps(m, ensure_ascii=False) + "\n")
    with open(os.path.join(HERE, "direction_ledger.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["operator", "direction", "count"])
        for (op, lab), n in sorted(ledger.items()):
            w.writerow([op, lab, n])
    total = {}
    for (_, lab), n in ledger.items():
        total[lab] = total.get(lab, 0) + n
    print(f"标注 {len(out)} 个变异体：" + "，".join(f"{k} {v}" for k, v in sorted(total.items())))
    for (op, lab), n in sorted(ledger.items()):
        print(f"  {op:18s} {lab} {n}")

if __name__ == "__main__":
    main()
