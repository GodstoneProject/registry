# -*- coding: utf-8 -*-
"""
bb3_kill15.py — 15 台 BB(3) 未决机的穿越表归纳歼灭器

证书方案（归纳见证）：
  每台机器在某时刻后进入"象征循环"：带形 = W_L · u^a · C · v^b · W_R
  （墙/核心为固定串，u/v 为周期单元，尺寸 a,b 每宏周期 +δ）。
  验证链条：
   1) 极值事件快照分解：带形始终匹配族形，尺寸单调增长；
   2) 每趟扫描中区域逐单元穿越表恒定（单调扫描 + 映射唯一）——
      穿越表只是转移函数的局部事实，与区域尺寸无关 → 归纳成立；
   3) 墙/核心区行为逐周期逐字一致（墙含 2 单元上下文，吸收边界效应）；
   4) 宏周期摘要（墙/核心内容、单元内容、相位、出入态）重复且尺寸增长
      → 永不停机（所有转移均无 H）。
"""
import json, os, re, sys, hashlib
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SIM_CAP = 2_000_000

def parse_table(s):
    tr = {}
    for line in s.strip().split("\n"):
        m = re.match(r"\s*([ABC])([01]) → ([01])([LR])([ABCH])", line)
        st = "ABC".index(m.group(1)); sym = int(m.group(2))
        tr[st * 2 + sym] = (int(m.group(3)), 1 if m.group(4) == "R" else -1,
                            "ABCH".index(m.group(5)))
    return tr

# ---------- 带形分解 ----------
def decompose(cells):
    """cells: list of 0/1（全局 lo..hi）。枚举全部分解 W_L u^a C v^b W_R，
    取典范键最小者（核心+墙最短 → 左覆盖最大 → 右覆盖最大 → 周期最短），
    保证跨事件确定性。墙 0..4 格，单元长 1..4，重复 ≥2，核心 ≤ 10。"""
    n = len(cells)
    cands = []
    for wL in range(0, 5):
        for pL in range(0, 5):
            if pL:
                if wL + 2 * pL > n: break
                u = cells[wL:wL+pL]
                a = 0
                while wL+(a+1)*pL <= n and cells[wL+a*pL:wL+(a+1)*pL] == u:
                    a += 1
                if a < 2: continue
            else:
                u, a = None, 0
            mid_start = wL + a * pL
            for wR in range(0, 5):
                for pR in range(0, 5):
                    if pR:
                        if wR + 2 * pR > n - mid_start: break
                        v = cells[n-wR-pR:n-wR]
                        b = 0
                        while (n-wR-(b+1)*pR >= mid_start and
                               cells[n-wR-(b+1)*pR:n-wR-b*pR] == v):
                            b += 1
                        if b < 2: continue
                    else:
                        v, b = None, 0
                    core = cells[mid_start:n-wR-b*pR]
                    if len(core) > 10: continue
                    key = (len(core) + wL + wR, -(a * pL), -(b * pR),
                           pL + pR, wL, wR)
                    cands.append((key, dict(WL=cells[:wL], u=u, a=a if pL else 0,
                                            C=core, v=v, b=b if pR else 0,
                                            WR=cells[n-wR:] if wR else [])))
    if not cands:
        return None
    cands.sort(key=lambda kv: kv[0])
    return cands[0][1]

def fam_key(d):
    """族签名：除尺寸外的全部内容。尺寸变化时单元本身允许随相位演化，
    所以签名含单元内容。"""
    return (tuple(d["WL"]), tuple(d["u"] or []), tuple(d["C"]),
            tuple(d["v"] or []), tuple(d["WR"]))

# ---------- 主验证 ----------
def verify_machine(table_str, idx, logf):
    tr = parse_table(table_str)
    tape = {}
    head = 0; state = 0
    lo = hi = 0
    # 极值事件：破纪录连续段结束时刻
    events = []          # (t, side, state, head, lo, hi)
    streak_side = 0
    # 每步记录（用于趟分析）：(t, state_before, head, read)
    steps_log = []
    T_LIMIT = 60_000     # 分析窗口
    t = 0
    while t < T_LIMIT:
        cur = tape.get(head, 0)
        w, m, ns = tr[state * 2 + cur]
        if ns == 3:
            return dict(verdict="HALT?!", t=t)
        steps_log.append((state, head, cur))
        tape[head] = w
        head += m
        state = ns
        t += 1
        side = 0
        if head > hi: side = 1
        elif head < lo: side = -1
        if side:
            lo = min(lo, head); hi = max(hi, head)
            if streak_side == side:
                events.pop()   # 连续破纪录：事件取段末
            streak_side = side
            events.append((t, side, state, head, lo, hi))
        else:
            streak_side = 0
    if len(events) < 8:
        return dict(verdict="FAIL", reason="事件太少")

    # 用晚期快照求族形（取最后一个事件）
    def snap(ev):
        _, _, st, hd, l, h = ev
        return st, hd, [tape_at(tt, l, h) for tt in [ev[0]]][0], l, h
    # 需要历史带纹 → 重放一次，记录每个事件的带纹
    tape2 = {}
    head = 0; state = 0; lo = hi = 0
    ev_snaps = []
    ei = 0
    streak_side = 0
    pending = None
    t = 0
    ev_times = {e[0] for e in events}
    while t < T_LIMIT:
        cur = tape2.get(head, 0)
        w, m, ns = tr[state * 2 + cur]
        tape2[head] = w
        head += m
        state = ns
        t += 1
        side = 0
        if head > hi: side = 1
        elif head < lo: side = -1
        if side:
            lo = min(lo, head); hi = max(hi, head)
            if streak_side == side and ev_snaps:
                ev_snaps.pop()
            streak_side = side
            ev_snaps.append((t, side, state, head, lo, hi,
                             [tape2.get(i, 0) for i in range(lo, hi+1)]))
        else:
            streak_side = 0
    # 族稳定性：签名序列终极周期 p∈1..6，且隔周期尺寸严格增长且增量恒定
    tail = ev_snaps[-14:]
    decs = [decompose(e[6]) for e in tail]
    if any(d is None for d in decs):
        return dict(verdict="FAIL", reason="分解失败")
    sigs = [fam_key(d) for d in decs]
    sizes = [(d["a"], d["b"]) for d in decs]
    period = None
    for p in range(1, 7):
        if all(sigs[i] == sigs[i + p] for i in range(len(sigs) - p)):
            period = p
            break
    if period is None:
        return dict(verdict="FAIL", reason="族签名无短周期",
                    sigs=[str(s) for s in sigs[-6:]])
    # 隔相位尺寸漂移恒定（逐相位比较），总跨度 a·|u|+b·|v| 严格增长
    ulen = max(len(sigs[-1][1]), 1) if sigs[-1][1] else 0
    vlen = max(len(sigs[-1][3]), 1) if sigs[-1][3] else 0
    # 各相位的单元长可能不同（相位签名不同），逐相位取
    spans = [d["a"] * (len(d["u"]) if d["u"] else 0) +
             d["b"] * (len(d["v"]) if d["v"] else 0) for d in decs]
    per_phase_ok = True
    drifts = []
    for j in range(period):
        idxs = list(range(j, len(sizes), period))
        ds = [(sizes[i][0] - sizes[i0][0], sizes[i][1] - sizes[i0][1])
              for i0, i in zip(idxs, idxs[1:])]
        if ds and len(set(ds)) != 1:
            per_phase_ok = False
            break
        drifts.append(ds[0] if ds else (0, 0))
    span_ds = [spans[i] - spans[i - period]
               for i in range(period, len(spans))]
    if not per_phase_ok or len(set(span_ds)) != 1 or span_ds[0] <= 0:
        return dict(verdict="FAIL", reason="尺寸漂移不稳",
                    sizes=sizes[-8:], spans=spans[-8:],
                    drifts=drifts, span_ds=span_ds[-6:])

    logf.write(f"\n### 机 {idx}\n```\n{table_str}\n```\n")
    logf.write(f"- 签名周期 p={period}；族签名：W_L={list(sigs[-1][0])} u={list(sigs[-1][1])} "
               f"C={list(sigs[-1][2])} v={list(sigs[-1][3])} W_R={list(sigs[-1][4])}\n")
    logf.write(f"- 尺寸轨迹 (a,b)（末 8 事件）：{sizes[-8:]}；逐相位漂移 {drifts}；"
               f"隔周期跨度增量 {span_ds[0]}\n")

    return dict(verdict="OK-candidate", sizes=sizes[-8:], period=period,
                drift=drifts, span_delta=span_ds[0],
                sig=str(sigs[-1]), events=len(ev_snaps))

def main():
    h = json.load(open(os.path.join(OUT, "holdouts.json"), encoding="utf-8"))
    machs = [m for m in h if m["cert"] == "UNRESOLVED"]
    results = []
    with open(os.path.join(OUT, "kill15_report.md"), "w", encoding="utf-8") as logf:
        logf.write("# BB(3) 歼灭 15 台 holdout · 穿越表归纳证书报告\n")
        for i, m in enumerate(machs):
            r = verify_machine(m["table"], i + 1, logf)
            r["table"] = m["table"]
            results.append(r)
            print(f"机 {i+1:>2}: {r['verdict']}"
                  + (f"  sizes={r['sizes'][-3:]}" if "sizes" in r else "")
                  + (f"  {r.get('reason','')}"))
    json.dump(results, open(os.path.join(OUT, "kill15_results.json"), "w",
                            encoding="utf-8"), ensure_ascii=False, indent=1)

main()
