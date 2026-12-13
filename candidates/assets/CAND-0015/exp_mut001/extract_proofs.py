# -*- coding: utf-8 -*-
"""extract_proofs.py — EXP-MUT-001 第2步前置：证明体与文件上下文抽取（零 Lean 依赖）

输入：mathlib4 源码切片目录 + theorems.jsonl（mutgen.py 产物）
输出：
  proofs.jsonl   每条 sampled 定理的完整证明体与命名空间栈
                 {tid,file,name,ns,stmt,proof,proof_kind}
  filectx.json   每个源文件的上下文行（import/universe/open/variable/set_option），
                 每行带其作用域栈（命名空间+匿名/命名 section 序列）
  extract_ledger.csv  每文件台账：声明数/匹配数/sorry跳过数/冲突警告数

抽取规则（与 mutgen.py 同一解析器，保证 tid 对得上）：
  - 证明体 = 自首个零深度 ":=" 起，到下一个"第 0 列非空行"之前；
    （mathlib 风格强制证明体缩进，此规则在切片语料上可靠；
      不可靠的个案由控制组 ctrl_* 在重放时兜底剔除）
  - 作用域栈：逐行扫描 namespace/section/end；栈元素 (kind,name)，
    kind ∈ {ns, sec}；section 匿名者记 ("sec", "#k")。
  - 上下文行过滤：剔除以 " in" 结尾的 open/variable（命令级变体，不可提升）。
"""
import os, re, json, csv, argparse

DECL_RE = re.compile(r"\n(theorem|lemma)\s+([A-Za-z0-9_'.]+)\s*", re.M)
NS_RE   = re.compile(r"^(namespace|section)(?:\s+([A-Za-z0-9_.']+))?\s*$")
END_RE  = re.compile(r"^end(?:\s+([A-Za-z0-9_.']+))?\s*$")
CTX_RE  = re.compile(r"^(import|universe|open|variable|set_option)\b")
SORRY_RE = re.compile(r"\b(sorry|admit)\b")

def parse_file(text):
    """返回 (decls, ctx_lines, line_stacks)。
    decls:      [{kind,name,sig,proof,proof_kind,ns(stack of ns names),stack(full)}]
    ctx_lines:  [(text, stack_tuple)]
    """
    lines = text.split("\n")
    line_off = [0]
    for ln in lines:
        line_off.append(line_off[-1] + len(ln) + 1)

    # 逐行作用域扫描
    stack = []          # [(kind, name)]
    line_stacks = []    # 每行行首的栈快照（tuple 形式）
    sec_anon = 0
    ctx_lines = []
    for ln in lines:
        s = ln.strip()
        m = NS_RE.match(s)
        if m and not ln.startswith((" ", "\t")):
            kind = "ns" if m.group(1) == "namespace" else "sec"
            name = m.group(2)
            if kind == "sec" and not name:
                sec_anon += 1; name = f"#{sec_anon}"
            stack.append((kind, name))
        else:
            m = END_RE.match(s)
            if m and not ln.startswith((" ", "\t")):
                name = m.group(1)
                if name:
                    for i in range(len(stack) - 1, -1, -1):
                        if stack[i][1] == name:
                            del stack[i:]; break
                elif stack:
                    stack.pop()
        line_stacks.append(tuple(stack))
        if CTX_RE.match(s) and not ln.startswith((" ", "\t")) and not s.endswith(" in"):
            ctx_lines.append((s, tuple(stack)))

    def stack_at(pos):
        import bisect
        li = bisect.bisect_right(line_off, pos) - 1
        return line_stacks[min(li, len(line_stacks) - 1)]

    decls = []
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
                break
            i += 1
        if sig_end is None: continue
        sig = text[m.start(2):sig_end].strip()
        # 证明体结束：下一个第 0 列非空行
        j = text.find("\n", proof_start)
        pend = len(text)
        while j != -1 and j + 1 < len(text):
            nxt = j + 1
            if text[nxt] not in (" ", "\t", "\n", "\r"):
                pend = nxt; break
            j = text.find("\n", nxt)
        proof = text[proof_start:pend].strip()
        rest = text[proof_start:proof_start+400]
        proof_kind = "tactic" if re.match(r"\s*by\b", rest) else ("term" if rest.strip() else "none")
        st = stack_at(m.start())
        ns = ".".join(n for k, n in st if k == "ns")
        decls.append(dict(kind=kind, name=name, signature=sig, proof=proof,
                          proof_kind=proof_kind, ns=ns, stack=list(st)))
    return decls, ctx_lines

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="mathlib4 切片目录")
    ap.add_argument("--theorems", default="theorems.jsonl")
    ap.add_argument("--out", default=".")
    args = ap.parse_args()

    wanted = {}
    with open(args.theorems, encoding="utf-8") as f:
        for line in f:
            t = json.loads(line)
            wanted.setdefault(t["file"].replace("/", os.sep), []).append(t)

    proofs, filectx, ledger = [], {}, []
    n_sorry = n_collide = n_missing = 0
    for rel, ts in sorted(wanted.items()):
        path = os.path.join(args.src, rel)
        if not os.path.exists(path):
            ledger.append((rel, 0, 0, 0, "FILE_MISSING")); n_missing += len(ts); continue
        text = open(path, encoding="utf-8").read()
        decls, ctx = parse_file(text)
        filectx[rel.replace(os.sep, "/")] = [c for c, _ in ctx], [st for _, st in ctx]
        by_name = {}
        for d in decls:
            by_name.setdefault(d["name"], []).append(d)
        matched = skipped = 0
        for t in ts:
            cands = by_name.get(t["name"], [])
            if len(cands) > 1:
                n_collide += 1
            d = None
            for c in cands:
                if c["signature"][:60] == t["signature"][:60]:
                    d = c; break
            if d is None and cands:
                d = cands[0]
            if d is None:
                n_missing += 1; ledger.append((rel, 0, 0, 0, f"MISSING:{t['name']}")); continue
            if SORRY_RE.search(d["proof"]):
                skipped += 1; n_sorry += 1; continue
            proofs.append(dict(tid=t["tid"], file=t["file"], name=t["name"], ns=d["ns"],
                               stmt=d["signature"], proof=d["proof"],
                               proof_kind=d["proof_kind"], stack=[list(s) for s in d["stack"]]))
            matched += 1
        ledger.append((rel, len(ts), matched, skipped, "ok"))

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "proofs.jsonl"), "w", encoding="utf-8") as f:
        for p in proofs:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    with open(os.path.join(args.out, "filectx.json"), "w", encoding="utf-8") as f:
        json.dump(filectx, f, ensure_ascii=False)
    with open(os.path.join(args.out, "extract_ledger.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["file", "wanted", "matched", "sorry_skipped", "note"])
        for row in ledger: w.writerow(row)
    print(f"证明体 {len(proofs)} 条（sorry 跳过 {n_sorry}，缺失 {n_missing}，同名冲突警告 {n_collide}）")

if __name__ == "__main__":
    main()
