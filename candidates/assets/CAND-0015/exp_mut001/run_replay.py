# -*- coding: utf-8 -*-
"""run_replay.py — EXP-MUT-001 第2步：批量重放执行与归类（需 Lean 就位）

用法（手册 §C）：
  python run_replay.py --dir replay --spanmap spanmap.json \
      --slice D:\\KimiData\\tools\\mathlib4-slice --out replay_results.jsonl
  python run_replay.py --dir replay_t0 --spanmap t0_spanmap.json \
      --slice D:\\KimiData\\tools\\mathlib4-slice --out t0_results.jsonl

执行：对每个 .lean 文件调用 `lake env lean <file>`（cwd=切片根，
olean 由 lake exe cache get 预置），超时整批记 timeout。

归类（spanmap 为唯一行号依据）：
  error 行 <  boundary_line → illformed（陈述病构，方案 v0.2 §2 类型检查过滤）
  error 行 >= boundary_line → killed（证明失败=真杀）
  无 error                  → alive（存活）
  控制 ctrl_* 出现任何 error → 该文件整批 ctx_broken，全部剔除并计数
  error 落在所有声明区间之外 → file_error，整批 ctx_broken

输出：<out>（每声明一行）+ <out>.files.csv（每文件一行）
"""
import os, re, json, csv, subprocess, argparse

ERR_RE = re.compile(r"^(.*?):(\d+):(\d+):\s*(error|warning)\s*:")

def run_one(lean_file, slice_dir, timeout):
    try:
        p = subprocess.run(["lake", "env", "lean", os.path.abspath(lean_file)],
                           cwd=slice_dir, capture_output=True, text=True,
                           timeout=timeout, encoding="utf-8", errors="replace")
        return "ok", p.stdout + "\n" + p.stderr
    except subprocess.TimeoutExpired:
        return "timeout", ""

def classify_file(rfile, text, spans, base):
    """返回 (status, {decl_id: verdict})。"""
    verdicts = {s["decl_id"]: "alive" for s in spans}
    outside = False
    for ln in text.split("\n"):
        m = ERR_RE.match(ln)
        if not m or m.group(4) != "error":
            continue
        if os.path.basename(m.group(1)) != base:
            continue
        line = int(m.group(2))
        hit = None
        for s in spans:
            if s["start_line"] <= line <= s["end_line"]:
                hit = s; break
        if hit is None:
            outside = True; continue
        if line < hit["boundary_line"]:
            if verdicts[hit["decl_id"]] == "alive":
                verdicts[hit["decl_id"]] = "illformed"
        else:
            verdicts[hit["decl_id"]] = "killed"
    # 控制闸
    ctrl_bad = any(s["kind"] == "control" and verdicts[s["decl_id"]] != "alive"
                   for s in spans)
    if outside or ctrl_bad:
        return "ctx_broken", {d: "ctx_broken" for d in verdicts}
    return "ok", verdicts

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="replay")
    ap.add_argument("--spanmap", default="spanmap.json")
    ap.add_argument("--slice", required=True, help="mathlib4 切片根（lake 项目）")
    ap.add_argument("--out", default="replay_results.jsonl")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--only", default="", help="只跑文件名含此子串的批（调试用）")
    args = ap.parse_args()

    with open(args.spanmap, encoding="utf-8") as f:
        spanmap = json.load(f)
    by_file = {}
    for s in spanmap:
        by_file.setdefault(s["replay_file"], []).append(s)

    results, files_csv = [], []
    files = sorted(by_file)
    if args.only:
        files = [f for f in files if args.only in f]
    for k, rfile in enumerate(files):
        path = os.path.join(args.dir, rfile)
        if not os.path.exists(path):
            files_csv.append((rfile, "missing", 0)); continue
        status, text = run_one(path, args.slice, args.timeout)
        base = os.path.basename(rfile)
        if status == "timeout":
            verdicts = {s["decl_id"]: "timeout" for s in by_file[rfile]}
            fstat = "timeout"
        else:
            fstat, verdicts = classify_file(rfile, text, by_file[rfile], base)
        for s in by_file[rfile]:
            results.append(dict(replay_file=rfile, decl_id=s["decl_id"],
                                kind=s["kind"], key=s["key"],
                                verdict=verdicts[s["decl_id"]]))
        files_csv.append((rfile, fstat, len(by_file[rfile])))
        print(f"[{k+1}/{len(files)}] {rfile}  {fstat}", flush=True)

    with open(args.out, "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(args.out + ".files.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["replay_file", "status", "decls"])
        for row in files_csv:
            w.writerow(row)
    from collections import Counter
    c = Counter(r["verdict"] for r in results)
    print("声明级裁定：" + "，".join(f"{k} {v}" for k, v in sorted(c.items())))

if __name__ == "__main__":
    main()
