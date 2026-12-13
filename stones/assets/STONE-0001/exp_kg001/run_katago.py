# -*- coding: utf-8 -*-
"""run_katago.py — EXP-KG-001 KataGo analysis 驱动（方案 v0.1 §4）

逐局面逐 visits 档发 kata-analyze 查询，komi=0，记录 rootInfo。
用法：
  python run_katago.py --model <net路径> --tag b18 --visits 1,10,100,1000,10000
输出 results_<tag>.jsonl：pid, visits_req, winrate, scoreLead, scoreSelfplay, visits_real, wall_ms。
"""
import subprocess, threading, json, argparse, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))

def drain(pipe, logf):
    for line in iter(pipe.readline, ""):
        if logf: logf.write(line)
    pipe.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", default=os.path.join(WS, "katago", "engine-opencl", "katago.exe"))  # engine/ 副本缺 DLL 不可启动，OpenCL 版可用（2026-12-13 实测）
    ap.add_argument("--cfg", default=os.path.join(HERE, "kg001_analysis.cfg"))
    ap.add_argument("--model", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--visits", default="1000")
    ap.add_argument("--positions", default=os.path.join(HERE, "positions.jsonl"))
    ap.add_argument("--limit", type=int, default=0, help="冒烟测试用：只跑前 N 个局面")
    args = ap.parse_args()

    positions = [json.loads(l) for l in open(args.positions, encoding="utf-8")]
    if args.limit: positions = positions[:args.limit]
    visit_list = [int(x) for x in args.visits.split(",")]
    out_path = os.path.join(HERE, f"results_{args.tag}.jsonl")

    cmd = [args.engine, "analysis", "-config", args.cfg, "-model", args.model]
    print("启动:", " ".join(cmd), flush=True)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
                            cwd=os.path.dirname(args.engine), bufsize=1)
    errlog = open(os.path.join(HERE, f"stderr_{args.tag}.log"), "w", encoding="utf-8")
    threading.Thread(target=drain, args=(proc.stderr, errlog), daemon=True).start()

    n_done = 0
    with open(out_path, "a", encoding="utf-8") as out:
        t_all = time.time()
        for pos in positions:
            for vis in visit_list:
                qid = f"{pos['pid']}_{vis}"
                q = {"id": qid, "boardXSize": 4, "boardYSize": 4,
                     "initialStones": pos["initialStones"], "initialPlayer": pos["player"],
                     "moves": [],  # 必填字段（2026-12-13 实测：缺省报 "Must specify an array"）
                     # 必填：analysis 查询不读 config 规则覆盖（同日实测）；短键名为 accepted schema
                     "rules": {"ko": "SIMPLE", "scoring": "AREA", "tax": "NONE",
                               "suicide": False, "hasButton": False},
                     "komi": 0, "maxVisits": vis, "includePolicy": False, "includeOwnership": False}
                t0 = time.time()
                proc.stdin.write(json.dumps(q) + "\n"); proc.stdin.flush()
                resp = json.loads(proc.stdout.readline())
                ri = resp.get("rootInfo", {})
                rec = {"pid": pos["pid"], "visits_req": vis,
                       "winrate": ri.get("winrate"), "scoreLead": ri.get("scoreLead"),
                       "scoreSelfplay": ri.get("scoreSelfplay"), "visits_real": ri.get("visits"),
                       "wall_ms": int((time.time() - t0) * 1000)}
                out.write(json.dumps(rec) + "\n"); out.flush()
                n_done += 1
                if n_done % 100 == 0:
                    el = time.time() - t_all
                    print(f"  {n_done} 查询，{el:.0f}s，均速 {el/n_done*1000:.0f}ms/q", flush=True)
    proc.stdin.close(); proc.wait(timeout=30)
    print(f"完成 {n_done} 查询 → {out_path}，总耗时 {time.time()-t_all:.0f}s")

if __name__ == "__main__":
    main()
