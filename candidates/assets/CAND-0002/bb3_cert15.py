# -*- coding: utf-8 -*-
"""
bb3_cert15.py — 第二阶段：穿越表归纳证书的严格验证（瓦片重放版）

每台机取最后 3 个宏周期（宏周期 = period 个极值事件）：
  每趟轨迹按区分段：具体区（墙/核心/前沿，逐字比对）+ 周期区域（瓦片签名比对）。
  V1 区域访问流确定：每单元的完整访问记录为
     [进入态, 进入侧, 内容前, 出离态, 出离侧, 内容后]，
     并用 replay_tile 在孤立单元上逐条重放验证（局部事实机械化）；
  V2 瓦片签名 q-周期（q ≤ 6）：区域内全部单元的
     (内容前, 进入流, 出离流, 内容后) 按单元索引呈 q-周期，
     且跨周期相同 —— 穿越表是转移函数的局部事实 ⇒ 尺寸无关；
  V3 具体区步流跨周期逐字相等（同相位比较）；
  V4 区域单元计数的跨周期差恒定（= 族漂移）；
  V5 全程无 H 转移。
  V2+V3 ⇒ 第 k+1 周期的轨迹是第 k 周期的尺寸无关重演 ⇒ 归纳成立 ⇒ 永不停机。
"""
import json, os, re, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

def parse_table(s):
    tr = {}
    for line in s.strip().split("\n"):
        m = re.match(r"\s*([ABC])([01]) → ([01])([LR])([ABCH])", line)
        st = "ABC".index(m.group(1)); sym = int(m.group(2))
        tr[st * 2 + sym] = (int(m.group(3)), 1 if m.group(4) == "R" else -1,
                            "ABCH".index(m.group(5)))
    return tr

from bb3_kill15 import decompose

MARGIN = 4   # 区域两端各吸收 4 个单元进墙/核心

def zone_layout(dec, lo):
    """各区绝对坐标。返回 dict(wl, rl, core, rr, wr)，rl/rr=(r0,r1,p) 或 None。"""
    wL = len(dec["WL"]); pL = len(dec["u"]) if dec["u"] else 0
    a = dec["a"]
    core0 = lo + wL + a * pL
    lenC = len(dec["C"])
    pR = len(dec["v"]) if dec["v"] else 0
    b = dec["b"]
    wr0 = core0 + lenC + b * pR
    wR = len(dec["WR"])
    zl = dict(wl=(lo, lo + wL), rl=None, core=(core0, core0 + lenC),
              rr=None, wr=(wr0, wr0 + wR))
    if pL:
        m = MARGIN * pL
        r0, r1 = lo + wL + m, core0 - m
        if r1 - r0 >= pL:
            zl["rl"] = (r0, r1, pL)
            zl["wl"] = (lo, r0)
            zl["core"] = (r1, zl["core"][1])
    if pR:
        m = MARGIN * pR
        r0, r1 = zl["core"][1], wr0
        rr0, rr1 = r0 + m, r1 - m
        if rr1 - rr0 >= pR:
            zl["rr"] = (rr0, rr1, pR)
            zl["core"] = (zl["core"][0], rr0)
            zl["wr"] = (rr1, wr0 + wR)
    return zl

def replay_tile(tr, p, before, entries, exits, after):
    """孤立单元重放：内容 init=before，按进入流 (侧,态) 逐条驱动，
    验证出离流 (侧,态) 与终态内容。返回 (ok, err)。

    语义对齐：进入态 = 头进入单元后第一步的执行态（= 越界步的次态）；
    出离态 = 使头离开单元的那一步的执行态；出离侧 = 头离开的方向。
    """
    cells = list(before)
    for i, ((eside, est), (xside, xst)) in enumerate(zip(entries, exits)):
        if eside not in ("L", "R"):
            return False, f"访问{i}: 进入侧不明"
        hd = 0 if eside == "L" else p - 1
        st = est
        last_st = None
        cap = 100_000
        while 0 <= hd < p:
            w, m, ns = tr[st * 2 + cells[hd]]
            if ns == 3:
                return False, f"访问{i}: 瓦片内停机"
            cells[hd] = w
            last_st = st
            st = ns
            hd += m
            cap -= 1
            if cap <= 0:
                return False, f"访问{i}: 瓦片内超步（疑似循环）"
        aside = "L" if hd < 0 else "R"
        if aside != xside or last_st != xst:
            return False, (f"访问{i}: 出离不符 实({aside},{last_st}) "
                           f"期({xside},{xst})")
    if tuple(cells) != tuple(after):
        return False, f"终态内容不符 实{tuple(cells)} 期{tuple(after)}"
    return True, ""

def pass_signature(tr, snap0, lo0, hi0, steps, zl):
    """重放本趟，产出分段签名。返回 (ok, sig, err)。

    区域语义（v3）：每趟每侧（RL/RR）至多一个区域累积器；
    头短暂 excursion 到具体区不关闭访问、不拆分区域段——
    单元的访问记录 = 本趟内对该单元的全部停留序列
    [进入态, 进入侧, 内容前, 出离态, 出离侧, 内容后]……
    区域段在趟末统一结算。"""
    tape = {}
    for i, v in enumerate(snap0):
        tape[lo0 + i] = v
    segs = []
    conc = None            # 当前具体段 ["C", zone, [(st,off,rd)]]
    regs = {}              # side -> dict(side, p, r0, units{}, order[])
    cur_side = None        # 头当前所在区域侧（区域内时）
    cur_unit = None
    prev_st = None
    prev_hd = None

    def zone_of(hd):
        if zl["rl"] and zl["rl"][0] <= hd < zl["rl"][1]:
            return ("RL", zl["rl"])
        if zl["rr"] and zl["rr"][0] <= hd < zl["rr"][1]:
            return ("RR", zl["rr"])
        if hd > hi0: return ("FR", None)
        if hd < lo0: return ("FL", None)
        if hd < zl["core"][0]: return ("WL", None)
        if hd < zl["core"][1]: return ("C", None)
        return ("WR", None)

    def close_visit(hd):
        """关闭当前单元的本次停留。hd = 当前步头位置（已在单元外）。"""
        nonlocal cur_side, cur_unit
        if cur_side is None or cur_unit is None:
            cur_side = None; cur_unit = None
            return
        reg = regs[cur_side]
        p_, r0_ = reg["p"], reg["r0"]
        v = reg["units"][cur_unit][-1]
        v[3] = prev_st
        v[4] = "L" if hd < r0_ + cur_unit * p_ else "R"
        v[5] = tuple(tape.get(r0_ + cur_unit * p_ + j, 0) for j in range(p_))
        cur_side = None; cur_unit = None

    def close_reg(side):
        """趟末结算一侧区域：瓦片重放 + q-周期。"""
        reg = regs.get(side)
        if reg is None or not reg["order"]:
            return True, ""
        units = reg["units"]
        idxs = sorted(units)
        if idxs != list(range(idxs[0], idxs[0] + len(idxs))):
            return False, f"区域{side}穿越缺单元"
        p_ = reg["p"]
        sigs_u = []
        for ui in idxs:
            vs = units[ui]
            if any(v[3] is None for v in vs):
                return False, f"区域{side}单元 {ui} 有访问缺出离记录"
            before = vs[0][2]
            after = vs[-1][5]
            entries = tuple((v[1], v[0]) for v in vs)   # ((side, st), ...)
            exits = tuple((v[4], v[3]) for v in vs)     # ((side, st), ...)
            ok, err = replay_tile(tr, p_, before, entries, exits, after)
            if not ok:
                return False, f"区域{side}单元 {ui} 瓦片重放失败: {err}"
            sigs_u.append((before, entries, exits, after))
        qpat = None
        for q in range(1, 7):
            if all(sigs_u[i] == sigs_u[i % q]
                   for i in range(len(sigs_u))):
                qpat = q
                break
        if qpat is None:
            return False, f"区域{side}瓦片签名无短周期: " \
                          f"{str(set(map(str, sigs_u)))[:200]}"
        segs.append(("R", side, len(idxs), qpat,
                     tuple(sigs_u[:qpat])))
        return True, ""

    for (st, hd, rd) in steps:
        w = tr[st * 2 + rd][0]
        z, zr = zone_of(hd)
        if z in ("RL", "RR"):
            side = "L" if z == "RL" else "R"
            r0, r1, p = zr
            ui = (hd - r0) // p
            if side not in regs:
                regs[side] = dict(side=side, p=p, r0=r0, units={}, order=[])
            reg = regs[side]
            if cur_side != side or cur_unit != ui:
                close_visit(hd)
                if ui not in reg["units"]:
                    reg["units"][ui] = []
                if prev_hd is not None:
                    eside = "L" if prev_hd < r0 + ui * p else "R"
                else:
                    off0 = hd - (r0 + ui * p)
                    eside = ("L" if off0 == 0
                             else "R" if off0 == p - 1 else "?")
                reg["units"][ui].append(
                    [st, eside,
                     tuple(tape.get(r0 + ui * p + j, 0) for j in range(p)),
                     None, None, None])
                reg["order"].append(ui)
                cur_side = side; cur_unit = ui
            tape[hd] = w
            prev_st = st
            prev_hd = hd
            continue
        # 具体区
        close_visit(hd)
        if z == "FR": off = hd - hi0
        elif z == "FL": off = hd - lo0
        elif z == "WL": off = hd - lo0
        elif z == "C": off = hd - zl["core"][0]
        else: off = hd - hi0
        if conc is None or conc[1] != z:
            conc = ["C", z, []]
            segs.append(conc)
        conc[2].append((st, off, rd))
        tape[hd] = w
        prev_st = st
        prev_hd = hd
    close_visit(hi0 + 10 ** 9)   # 趟末兜底（理论上趟末必在具体区）
    for side in ("L", "R"):
        ok, err = close_reg(side)
        if not ok: return False, None, err
    return True, segs, ""

def verify2(table_str, idx, period, logf):
    tr = parse_table(table_str)
    tape = {}
    head = 0; state = 0; lo = hi = 0
    events = []
    streak = 0
    steps_since_ev = []
    T = 120_000
    t = 0
    while t < T:
        cur = tape.get(head, 0)
        w, m, ns = tr[state * 2 + cur]
        if ns == 3:
            return dict(verdict="FAIL", reason="模拟中停机?!")
        steps_since_ev.append((state, head, cur))
        tape[head] = w
        head += m
        state = ns
        t += 1
        side = 0
        if head > hi: side = 1
        elif head < lo: side = -1
        if side:
            lo = min(lo, head); hi = max(hi, head)
            if streak == side and events:
                prev = events.pop()
                steps_since_ev = prev[7] + steps_since_ev
            streak = side
            events.append((t, side, state, head, lo, hi,
                           [tape.get(i, 0) for i in range(lo, hi + 1)],
                           steps_since_ev))
            steps_since_ev = []
        else:
            streak = 0
    p = period
    if len(events) < 3 * p + 2:
        return dict(verdict="FAIL", reason=f"事件不足 {len(events)}")
    E = events[-(3 * p + 1):]
    decs = [decompose(e[6]) for e in E]
    sigs = []
    for k in range(len(E) - 1):
        zl = zone_layout(decs[k], E[k][4])
        ok, sg, err = pass_signature(tr, E[k][6], E[k][4], E[k][5],
                                     E[k + 1][7], zl)
        if not ok:
            return dict(verdict="FAIL", reason=f"趟{k}: {err}")
        sigs.append(sg)
    for k in range(p):
        s0, s1, s2 = sigs[k], sigs[k + p], sigs[k + 2 * p]
        if not (len(s0) == len(s1) == len(s2)):
            return dict(verdict="FAIL",
                        reason=f"相位{k}: 段数 {len(s0)}/{len(s1)}/{len(s2)}")
        for j, (g0, g1, g2) in enumerate(zip(s0, s1, s2)):
            if g0[0] != g1[0] or g0[0] != g2[0]:
                return dict(verdict="FAIL", reason=f"相位{k}段{j}: 段型不齐")
            if g0[0] == "C":
                if g0 != g1 or g0 != g2:
                    return dict(verdict="FAIL",
                                reason=f"相位{k}段{j}: 具体区步流不一致")
            else:
                if not (g0[1] == g1[1] == g2[1] and g0[3] == g1[3] == g2[3]
                        and g0[4] == g1[4] == g2[4]):
                    return dict(verdict="FAIL",
                                reason=f"相位{k}段{j}: 瓦片签名跨周期不一致")
                if not (g1[2] - g0[2] == g2[2] - g1[2] >= 0):
                    return dict(verdict="FAIL",
                                reason=f"相位{k}段{j}: 单元计数漂移不稳")
    logf.write(f"\n### 机 {idx} · CERTIFIED（穿越表归纳）\n```\n{table_str}\n```\n")
    logf.write(f"- 宏周期 = {p} 事件；验证窗口 t∈[{E[0][0]}, {E[-1][0]}]\n")
    d0, dp, d2p = decs[0], decs[p], decs[2 * p]
    logf.write(f"- 族形：W_L={d0['WL']} u={d0['u']} C={d0['C']} v={d0['v']} "
               f"W_R={d0['WR']}\n")
    logf.write(f"- 尺寸：({d0['a']},{d0['b']}) → ({dp['a']},{dp['b']}) → "
               f"({d2p['a']},{d2p['b']})\n")
    logf.write(f"- 每相位 {len(sigs[0])} 段；V1–V5 全过 ⇒ 尺寸无关重演 ⇒ "
               f"**永不停机。∎**\n")
    return dict(verdict="CERTIFIED", period=p,
                window=[E[0][0], E[-1][0]],
                family=dict(WL=d0["WL"], u=d0["u"], C=d0["C"],
                            v=d0["v"], WR=d0["WR"]),
                sizes=[[d["a"], d["b"]] for d in decs])

def main():
    prev = json.load(open(os.path.join(OUT, "kill15_results.json"),
                          encoding="utf-8"))
    results = []
    ncert = 0
    with open(os.path.join(OUT, "kill15_certificates.md"), "w",
              encoding="utf-8") as logf:
        logf.write("# BB(3) 15 台未决机 · 穿越表归纳证书\n")
        logf.write("方案：V1 访问流瓦片重放（局部事实机械化）/ "
                   "V2 瓦片签名 q-周期（尺寸无关性核心）/ "
                   "V3 具体区逐字重演 / V4 漂移恒定 / V5 无 H 转移\n")
        for i, r in enumerate(prev):
            if r["verdict"] != "OK-candidate":
                results.append(r)
                print(f"机 {i+1:>2}: 跳过（第一阶段未过）")
                continue
            cert = verify2(r["table"], i + 1, r["period"], logf)
            cert["table"] = r["table"]
            if cert["verdict"] == "CERTIFIED":
                ncert += 1
            results.append(cert)
            print(f"机 {i+1:>2}: {cert['verdict']}"
                  + ("" if cert["verdict"] == "CERTIFIED"
                     else f"  {cert.get('reason','')}"))
    blob = json.dumps(results, ensure_ascii=False, sort_keys=True, default=str)
    sha = hashlib.sha256(blob.encode("utf-8")).hexdigest()
    json.dump(dict(certificates=results, sha256=sha),
              open(os.path.join(OUT, "kill15_certificates.json"), "w",
                   encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print(f"\nCERTIFIED: {ncert}/15   sha256={sha[:16]}…")

if __name__ == "__main__":
    main()
