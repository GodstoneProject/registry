# -*- coding: utf-8 -*-
"""mutgen.py — EXP-MUT-001 第0步：陈述变异生成器（零 Lean 依赖）

输入：mathlib4 源码切片目录；输出：
  theorems.jsonl  抽取的定理（tid/file/name/signature/proof_kind）
  mutants.jsonl   变异体（mid/tid/operator/direction/original/mutant）
  ledger.csv      算子台账（每类算子的产出数与适用率）

六类陈述级算子（与 mCoq 定义级 FP 算子显式区分，见方案 v0.2 §5）：
  strict_nonstrict  严格/非严格： < ↔ ≤ （及 > ↔ ≥）
  direction_reverse 方向反转：     ≤ → ≥ ， < → > （关系整体反转）
  boundary_shift    边界移位：     小整数 n → n±1
  constant_tweak    常数微调：     小整数 n → 2n
  hypothesis_drop   假设删除：     删一个 (h : P) 假设绑定
  quantifier_swap   量词交换：     ∀x, ∃y, P → ∃y, ∀x, P（强化方向）

纪律（方案 v0.2）：seed 钉死 20261213；变异体≠原文；产出只含陈述
文本片段（Apache-2.0，mathlib 社区版权，出处记 MANIFEST）。
"""
import os, re, json, csv, random, argparse

SEED = 20261213
random.seed(SEED)

DECL_RE = re.compile(r"\n(theorem|lemma)\s+([A-Za-z0-9_'.]+)\s*", re.M)

def extract_decls(text):
    """抽取 theorem/lemma 的签名（声明头到首个零深度 := 为止）。"""
    out = []
    for m in DECL_RE.finditer(text):
        kind, name = m.group(1), m.group(2)
        i = m.end(); depth = 0; sig_end = None; proof_start = None
        while i < len(text):
            c = text[i]
            if c in "([{": depth += 1
            elif c in ")]}": depth -= 1
            elif c == ":" and depth == 0 and text[i:i+2] == ":=":
                sig_end = i; proof_start = i + 2; break
            elif c == "\n" and depth == 0 and text[i:i+2] == "\n\n":
                break  # 没找到 :=，声明残缺，放弃
            i += 1
        if sig_end is None: continue
        sig = text[m.start(2):sig_end].strip()
        rest = text[proof_start:proof_start+400]
        proof_kind = "tactic" if re.match(r"\s*by\b", rest) else ("term" if rest.strip() else "none")
        out.append(dict(kind=kind, name=name, signature=sig, proof_kind=proof_kind))
    return out

def is_medium(t):
    s = t["signature"]
    return (t["proof_kind"] in ("tactic", "term")
            and 80 <= len(s) <= 600
            and "sorry" not in s and "axiom" not in s)

INT_RE = re.compile(r"(?<![A-Za-z0-9_.'])([1-9])(?![0-9])")

def mut_strict_nonstrict(sig):
    pairs = [("<=", "≥"), ("≤", "<"), ("≥", ">"), (">", "≥"), ("<", "≤")]
    cands = [(a, b) for a, b in [("≤", "<"), ("<", "≤"), ("≥", ">"), (">", "≥")] if a in sig]
    if not cands: return None
    a, b = random.choice(cands)
    return sig.replace(a, b, 1), f"{a}→{b}"

def mut_direction_reverse(sig):
    cands = [r for r in ("≤", "≥", "<", ">") if r in sig]
    if not cands: return None
    a = random.choice(cands)
    b = {"≤": "≥", "≥": "≤", "<": ">", ">": "<"}[a]
    return sig.replace(a, b, 1), f"{a}→{b}"

def _int_spots(sig):
    return [m for m in INT_RE.finditer(sig)]

def mut_boundary_shift(sig):
    spots = _int_spots(sig)
    if not spots: return None
    m = random.choice(spots); n = int(m.group(1))
    d = random.choice([1, -1]); new = n + d
    if new < 0: new = n + 1
    return sig[:m.start(1)] + str(new) + sig[m.end(1):], f"{n}→{new}"

def mut_constant_tweak(sig):
    spots = _int_spots(sig)
    if not spots: return None
    m = random.choice(spots); n = int(m.group(1))
    return sig[:m.start(1)] + str(2*n) + sig[m.end(1):], f"{n}→{2*n}"

HYP_RE = re.compile(r"\((h[A-Za-z0-9_']*)\s*:\s*[^()]*(?:\([^()]*\)[^()]*)*\)\s*")

def mut_hypothesis_drop(sig):
    cands = list(HYP_RE.finditer(sig))
    if not cands: return None
    m = random.choice(cands)
    return sig[:m.start()] + sig[m.end():], f"drop {m.group(1)}"

QS_RE = re.compile(r"∀\s+([^,∀∃]+),\s*∃\s*([^,∀∃]+),\s*")

def mut_quantifier_swap(sig):
    m = QS_RE.search(sig)
    if not m: return None
    return (sig[:m.start()] + f"∃ {m.group(2)}, ∀ {m.group(1)}, " + sig[m.end():],
            "∀∃→∃∀（强化）")

OPERATORS = {
    "strict_nonstrict": mut_strict_nonstrict,
    "direction_reverse": mut_direction_reverse,
    "boundary_shift": mut_boundary_shift,
    "constant_tweak": mut_constant_tweak,
    "hypothesis_drop": mut_hypothesis_drop,
    "quantifier_swap": mut_quantifier_swap,
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="mathlib4 切片目录")
    ap.add_argument("--out", default=".", help="输出目录")
    ap.add_argument("--max-theorems", type=int, default=1000)
    ap.add_argument("--max-per-theorem", type=int, default=6)
    args = ap.parse_args()

    theorems, tid = [], 0
    for root, _, files in os.walk(args.src):
        for fn in sorted(files):
            if not fn.endswith(".lean"): continue
            path = os.path.join(root, fn)
            rel = os.path.relpath(path, args.src)
            text = open(path, encoding="utf-8").read()
            for t in extract_decls(text):
                if not is_medium(t): continue
                theorems.append(dict(tid=tid, file=rel, **t)); tid += 1
    random.shuffle(theorems)
    theorems = theorems[:args.max_theorems]

    mutants, ledger, mid = [], {op: [0, 0] for op in OPERATORS}, 0
    for t in theorems:
        ops = list(OPERATORS); random.shuffle(ops)
        made = 0
        for op in ops:
            if made >= args.max_per_theorem: break
            ledger[op][1] += 1  # 尝试
            r = OPERATORS[op](t["signature"])
            if r is None: continue
            mut, detail = r
            if mut.strip() == t["signature"].strip(): continue
            mutants.append(dict(mid=mid, tid=t["tid"], file=t["file"], name=t["name"],
                                operator=op, detail=detail,
                                original=t["signature"], mutant=mut))
            mid += 1; made += 1; ledger[op][0] += 1

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "theorems.jsonl"), "w", encoding="utf-8") as f:
        for t in theorems: f.write(json.dumps(t, ensure_ascii=False) + "\n")
    with open(os.path.join(args.out, "mutants.jsonl"), "w", encoding="utf-8") as f:
        for m in mutants: f.write(json.dumps(m, ensure_ascii=False) + "\n")
    with open(os.path.join(args.out, "ledger.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["operator", "produced", "attempted", "yield"])
        for op, (p, a) in ledger.items():
            w.writerow([op, p, a, f"{p/a:.3f}" if a else "—"])
    print(f"定理 {len(theorems)} 条 → 变异体 {len(mutants)} 个")
    for op, (p, a) in ledger.items():
        print(f"  {op:18s} {p:4d} / {a:4d} 适用")

if __name__ == "__main__":
    main()
