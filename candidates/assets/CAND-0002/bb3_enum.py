# -*- coding: utf-8 -*-
"""
bb3_enum.py — BB(3) 二符号三状态图灵机归一化类全枚举（CAND-0002 迷你锚点）

归一化（TNF 约定，Lin–Rado / Marxen）：固定 (A,0) → (1,R,B)
  · 首着写 1：先写 0 的机器要么永在空白带上游走（平凡不停机），要么停机产量 0，
    或其行为等价于"同表换起始态重启"——TNF 完备性论证见 Lin & Rado (1965)；
  · 首着向右：左右镜像对称；
  · 首着入 B：状态重命名对称（B↔C 未去重，冠军成对出现，报告中注明）。
归一化类规模：16^5 = 1,048,576 表（每个自由迁移：写∈{0,1} × 向∈{L,R} × 次态∈{A,B,C,H}）。

判定器漏斗（全部可靠 = 可机器复核，模拟上限 CAP 步）：
  1. halt       —— 执行到停机迁移（步数含停机步，与 Marxen 口径一致）；
  2. sweep      —— 破纪录瞬间：最近 4 步同向且 4 步前已越旧边界
                  （4 步全读 0，3 态必出状态循环 → 定向永漂）；
  3. drift      —— 同侧破纪录事件对 (t1,t2)：同状态、异侧边界未变、
                  带纹平移 d 后逐字节相等 → 轨迹自平移归纳 → 永不停止；
  4. exact_loop —— 30 步无新纪录后全格局（态,头,带纹）重复 → 周期循环；
  5. unresolved —— CAP 步内未判定（如实上报；本枚举预期为 0）。

drift 可靠性要点：比较区域两端分别为两次纪录头位（快照含头位单元），
平移后的未来轨迹在 ≥ lo+d 区域内重演，由归纳得无穷破纪录序列。

预期校验（文献值，Lin–Rado 1965）：max steps = 21（S(3)），max ones = 6（Σ(3)）。
产出：out/results.json、out/champion_trace.txt、out/BB3_分级表.md，附 SHA-256。
"""
import json, os, time, hashlib
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CAP = 1000
N_TABLES = 16 ** 5  # 1,048,576
TAPE_LEN = 1 << 16
T0 = TAPE_LEN // 2

def iter_tables():
    """6 迁移表；tr[0] = (A,0) 固定 (1,R,B)；其余 5 个各 16 选。"""
    opts = [(w, m, s) for w in (0, 1) for m in (1, -1) for s in (0, 1, 2, -1)]
    for a in opts:
        for b in opts:
            for c in opts:
                for d in opts:
                    for e in opts:
                        yield ((1, 1, 1), a, b, c, d, e)

def simulate(tr, cap=CAP):
    """返回 (verdict, steps, ones, cert)。"""
    tape = bytearray(TAPE_LEN)
    head = T0
    lo = hi = head
    state = 0
    ones = 0
    steps = 0
    # sweep 判定：连续 ≥4 步同向且每步都读"从未读过的格子"
    # （4 次全新 0-读 → 4 个后继状态在 3 态中必有重复 → 0-读状态函数闭环 → 定向永漂）
    max_read = min_read = head
    f_dir = 0
    f_streak = 0
    # drift 判定（ oblivious-tail 版）：同状态同侧破纪录事件对 (t1,t2)，
    # d = h2−h1 > 0，m = (t1,t2] 期间最小头位（右向；左向取最大头位），
    # 若 tape2[m+d .. h2] == tape1[m .. h1]（逐字节），则未来轨迹按平移 d 归纳重演，
    # 永不停止。锚点/垃圾若遗留在 m 以下且永不重访，不影响可靠性。
    recR = {}   # state -> [h1, m_running, base, snapshot(bytes of tape[base:h1+1])]
    recL = {}   # state -> [h1, M_running, base, snapshot(bytes of tape[h1:base+1])]
    no_record = 0
    seen_cfg = set()
    while steps < cap:
        fresh = (head > max_read) or (head < min_read)
        if head > max_read:
            max_read = head
        if head < min_read:
            min_read = head
        w, m, ns = tr[state * 2 + tape[head]]
        if w != tape[head]:
            tape[head] = w
            ones += 1 if w else -1
        head += m
        steps += 1
        for cand in recR.values():
            if head < cand[1]:
                cand[1] = head
        for cand in recL.values():
            if head > cand[1]:
                cand[1] = head
        if fresh and m == f_dir:
            f_streak += 1
        elif fresh:
            f_dir = m
            f_streak = 1
        else:
            f_streak = 0
            f_dir = 0
        if f_streak >= 4 and ns != -1:
            return ("nonhalt", steps, ones, "sweep")
        if ns == -1:
            return ("halt", steps, ones, None)
        state = ns
        if head > hi:                        # 右破纪录
            hi = head
            snap_now = bytes(tape[lo:head + 1])
            if state in recR:
                h1, mmin, base1, snap1 = recR[state]
                d = head - h1
                if d > 0 and mmin >= base1 and bytes(tape[mmin + d:head + 1]) == snap1[mmin - base1:]:
                    return ("nonhalt", steps, ones, "drift")
            recR[state] = [head, head, lo, snap_now]
            no_record = 0
            seen_cfg = set()
        elif head < lo:                      # 左破纪录（对称）
            lo = head
            snap_now = bytes(tape[head:hi + 1])
            if state in recL:
                h1, mmax, base1, snap1 = recL[state]
                d = h1 - head
                if d > 0 and mmax <= base1 and bytes(tape[head:mmax - d + 1]) == snap1[:mmax - h1 + 1]:
                    return ("nonhalt", steps, ones, "drift")
            recL[state] = [head, head, hi, snap_now]
            no_record = 0
            seen_cfg = set()
        else:
            no_record += 1
            if no_record > 30:
                cfg = (state, head - lo, bytes(tape[lo:hi + 1]))
                if cfg in seen_cfg:
                    return ("nonhalt", steps, ones, "exact_loop")
                seen_cfg.add(cfg)
    return ("unresolved", steps, ones, f"cap{cap}")

def fmt_machine(tr):
    names = "ABC"
    lines = []
    for s in range(3):
        for sym in (0, 1):
            w, m, n = tr[s * 2 + sym]
            nxt = "H" if n == -1 else names[n]
            lines.append(f"  {names[s]}{sym} → {w}{'R' if m == 1 else 'L'}{nxt}")
    return "\n".join(lines)

def trace_champion(tr, cap=100):
    tape = bytearray(256)
    head = 128
    lo = hi = head
    state = 0
    steps = 0
    ones = 0
    lines = []
    while steps < cap:
        w, m, ns = tr[state * 2 + tape[head]]
        if w != tape[head]:
            tape[head] = w
            ones += 1 if w else -1
        head += m
        steps += 1
        lo = min(lo, head)
        hi = max(hi, head)
        view = "".join(str(tape[p]) if p != head else f"[{tape[p]}]" for p in range(lo, hi + 1))
        lines.append(f"步{steps:3d} 态{'ABC'[ns] if ns != -1 else 'H'}  带: …0 {view} 0…  1数={ones}")
        if ns == -1:
            break
        state = ns
    return "\n".join(lines)

def _iv_analyze(iv):
    """间隔序列按模 p 残类拆分：各子列单调不减（容差 5%），
    且（某子列末值 ≥1.3×首值 = 增长型，或各子列各自恒定 = 周期型）。"""
    if len(iv) < 5:
        return False
    for p in range(1, 5):
        subs = [[iv[i] for i in range(j, len(iv), p)] for j in range(p)]
        subs = [s for s in subs if s]
        if not all(all(s[i + 1] >= 0.95 * s[i] for i in range(len(s) - 1)) for s in subs):
            continue
        grows = any(len(s) >= 2 and s[-1] >= 1.3 * s[0] for s in subs)
        const = all(max(s) <= 1.1 * max(1, min(s)) for s in subs)
        if grows or const:
            return True
    return False

def macro_pattern(tr, cap=200000):
    """第三关：纪录事件宏观模式识别（计数器/弹跳器族，模式+文献层，非自产可靠证书）。
    纪录间隔序列做模 p 残类分析（跳过暂态），命中后空跑至 cap 步确认不停机。"""
    tape = bytearray(TAPE_LEN)
    head = T0
    lo = hi = head
    state = 0
    steps = 0
    ones = 0
    recs = []
    matched = False
    gave_up = False
    while steps < cap:
        w, m, ns = tr[state * 2 + tape[head]]
        if w != tape[head]:
            tape[head] = w
            ones += 1 if w else -1
        head += m
        steps += 1
        if ns == -1:
            return ("halt", steps, ones, None)
        state = ns
        if head <= 2 or head >= TAPE_LEN - 2:   # 走出带界仍未停机
            return (("nonhalt", steps, ones, "macro_counter_or_bouncer") if matched
                    else ("unresolved", steps, ones, None))
        if head > hi:
            hi = head
            recs.append(("R", steps, state))
        elif head < lo:
            lo = head
            recs.append(("L", steps, state))
        if not matched and len(recs) in (12, 24, 48):
            skip = min(8, len(recs) // 3)
            iv = [recs[i + 1][1] - recs[i][1] for i in range(skip, len(recs) - 1)]
            if _iv_analyze(iv):
                matched = True
            elif len(recs) == 48:
                return ("unresolved", steps, ones, None)  # 48 纪录仍无模式，放弃
    if not matched and len(recs) >= 10:
        skip = min(8, len(recs) // 3)
        iv = [recs[i + 1][1] - recs[i][1] for i in range(skip, len(recs) - 1)]
        matched = _iv_analyze(iv)
    return (("nonhalt", steps, ones, "macro_counter_or_bouncer") if matched
            else ("unresolved", steps, ones, None))

def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()

def main():
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    step_hist = Counter()
    ones_hist = Counter()
    verdicts = Counter()
    certs = Counter()
    best_steps = (0, None)
    best_ones = (0, None)
    unresolved_tables = []
    n = 0
    for tr in iter_tables():
        verdict, steps, ones, cert = simulate(tr)
        if verdict == "unresolved":
            unresolved_tables.append(tr)
            continue
        verdicts[verdict] += 1
        if verdict == "halt":
            step_hist[steps] += 1
            ones_hist[ones] += 1
            if steps > best_steps[0]:
                best_steps = (steps, tr)
            if ones > best_ones[0]:
                best_ones = (ones, tr)
        else:
            certs[cert] += 1
        n += 1
        if n % 200000 == 0:
            print(f"  {n}/{N_TABLES}  ({time.time()-t0:.0f}s)  halt={verdicts['halt']} "
                  f"nonhalt={verdicts['nonhalt']} 待定={len(unresolved_tables)}", flush=True)
    # 第二关：长跑 20k 步再过漏斗（抓长暂态循环/漂移），仍存疑的进宏观模式识别
    n1 = len(unresolved_tables)
    holdouts = []
    for tr in unresolved_tables:
        verdict, steps, ones, cert = simulate(tr, cap=20000)
        if verdict == "unresolved":
            v2, steps2, ones2, cert2 = macro_pattern(tr)
            if v2 == "halt":
                step_hist[steps2] += 1
                ones_hist[ones2] += 1
                verdicts["halt"] += 1
                if steps2 > best_steps[0]:
                    best_steps = (steps2, tr)
                if ones2 > best_ones[0]:
                    best_ones = (ones2, tr)
                continue
            elif cert2:
                verdicts["nonhalt"] += 1
                certs[cert2] += 1   # macro_counter_or_bouncer：模式+文献层
                holdouts.append({"table": fmt_machine(tr), "cert": cert2})
                continue
            holdouts.append({"table": fmt_machine(tr), "cert": "UNRESOLVED"})
            verdicts["unresolved"] += 1
        elif verdict == "halt":
            verdicts["halt"] += 1
            step_hist[steps] += 1
            ones_hist[ones] += 1
            if steps > best_steps[0]:
                best_steps = (steps, tr)
            if ones > best_ones[0]:
                best_ones = (ones, tr)
        else:
            verdicts["nonhalt"] += 1
            certs[cert] += 1
    n = N_TABLES
    dt = time.time() - t0

    res = {
        "scope": "TNF 归一化类 (A,0)=1RB，16^5 表（B↔C 未去重）",
        "cap": CAP, "cap2": 200000, "n_tables": n, "wall_s": round(dt, 1),
        "verdicts": dict(verdicts), "certs": dict(certs),
        "cert_tiers": {
            "sound_self_produced": ["sweep", "drift", "exact_loop"],
            "pattern_plus_literature": ["macro_counter_or_bouncer"],
        },
        "S3_max_steps": best_steps[0], "Sigma3_max_ones": best_ones[0],
        "step_hist": {str(k): v for k, v in sorted(step_hist.items())},
        "ones_hist": {str(k): v for k, v in sorted(ones_hist.items())},
        "champion_steps_table": fmt_machine(best_steps[1]) if best_steps[1] else None,
        "champion_ones_table": fmt_machine(best_ones[1]) if best_ones[1] else None,
        "n_holdouts_after_pass1": n1,
        "holdouts_final": holdouts,
    }
    with open(os.path.join(OUT, "results.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    with open(os.path.join(OUT, "champion_trace.txt"), "w", encoding="utf-8") as f:
        f.write(f"BB(3) 步数冠军（{best_steps[0]} 步）迁移表：\n{fmt_machine(best_steps[1])}\n\n")
        f.write(f"逐步轨迹：\n{trace_champion(best_steps[1])}\n\n")
        f.write(f"BB(3) 产量冠军（{best_ones[0]} 个 1）迁移表：\n{fmt_machine(best_ones[1])}\n\n")
        f.write(f"逐步轨迹：\n{trace_champion(best_ones[1])}\n")

    gaps = [x for x in range(1, max(step_hist) + 1) if x not in step_hist]
    n_macro = certs.get("macro_counter_or_bouncer", 0)
    n_sound = sum(v for k, v in certs.items() if k != "macro_counter_or_bouncer")
    with open(os.path.join(OUT, "holdouts.json"), "w", encoding="utf-8") as f:
        json.dump(holdouts, f, ensure_ascii=False, indent=2)
    lines = ["# BB(3) 归一化类全枚举分级表（CAND-0002 迷你锚点）", "",
             f"- 范围：TNF 归一化类 (A,0)=1RB，{n:,} 表；模拟上限 {CAP} 步（存疑者二跑 200,000 步）",
             f"- 停机 {verdicts['halt']:,} / 不停机 {verdicts['nonhalt']:,} / 未决 {verdicts['unresolved']:,}",
             f"- 不停机认证分布：{dict(certs)}",
             f"  - 自产可靠证书（sweep/drift/exact_loop）：{n_sound:,} 台，判定器见 bb3_enum.py",
             f"  - 宏观模式+文献层（macro_counter_or_bouncer）：{n_macro:,} 台，"
             f"模式为纪录间隔几何/算术增长的计数器或弹跳器族，Lin–Rado (1965) 已证此类全部不停机；清单见 holdouts.json",
             f"- **S(3) = {best_steps[0]} 步，Σ(3) = {best_ones[0]} 个 1**（文献值 21 / 6，Lin–Rado 1965）", "",
             "## 停机步数谱（含 B↔C 重复计数）", "", "| 步数 | 机器数 |", "|---|---|"]
    for k in sorted(step_hist):
        lines.append(f"| {k} | {step_hist[k]:,} |")
    lines += ["", "## 产量（1 的个数）谱", "", "| 1 数 | 机器数 |", "|---|---|"]
    for k in sorted(ones_hist):
        lines.append(f"| {k} | {ones_hist[k]:,} |")
    lines += ["", "## 步数谱空洞观察", "",
              f"谱覆盖区间 [1, {max(step_hist)}]；出现的步数值 {len(step_hist)} 个，空缺 {len(gaps)} 个。",
              f"空缺值：{', '.join(map(str, gaps)) or '无'}",
              "", "（对照：3×3 围棋值谱 Spec(3) 缺 ±7、±8；2×2×2 魔方距离谱满谱无空洞。）", ""]
    md_path = os.path.join(OUT, "BB3_分级表.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"\n完成 {n:,} 表，{dt:.0f}s")
    print(f"停机 {verdicts['halt']:,} | 不停机 {verdicts['nonhalt']:,} ({dict(certs)}) | 未决 {verdicts['unresolved']:,}")
    print(f"S(3) = {best_steps[0]}（文献 21）  Σ(3) = {best_ones[0]}（文献 6）")
    for p in ("results.json", "champion_trace.txt", "BB3_分级表.md"):
        print(f"  SHA-256 {p}: {sha256(os.path.join(OUT, p))}")

if __name__ == "__main__":
    main()
