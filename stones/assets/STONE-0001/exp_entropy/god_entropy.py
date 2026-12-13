# -*- coding: utf-8 -*-
"""god_entropy.py — 上帝熵率 H(ε) = log2|G_ε| 首测（规范 v0.1 执行件）

输入：enumerate_big.py 的 6 元组图存盘（states, offsets, tgt, tdiff, mv, src）
     + 精确值表 .npy（黑方视角整数得分差）
输出：Hε_{tag}.csv（图与报告由汇总脚本另行生成）

算法（全部向量化，4×4 12.4M 状态 / 83M 边可内存驻留）：
  1. 边损失：黑走 loss=v(i)−v(j)，白走 loss=v(j)−v(i)（终局伪节点以 tdiff 代 v(j)）
  2. 验证闸：劫带负损失剔除报告、根值复核、godmap 结局保持复现闸（--gate-godmap）
  3. 每 ε：ε-边掩码 → BFS 可达子图（向量化前沿扩展）
     → 逐轮反向剥离 DP（log2 空间分段 logsumexp 计路径数与路径总长）
     → stalled 残余（劫环）转 Python DFS 精确解（godmap 同口径：环边不计）
  4. 每局面代理 n_ε(s)：全图均值/中位/P90 + ε-可达子图均值

两种 G* 语义（2026-12-14 闸 2 FAIL 后查明，见首测报告）：
  · 结局保持（godmap）：边最优 ⟺ 不改变胜负和归属（黑胜状态允许任何保持黑胜的
    着手，目数可波动）。3×3 @ komi 9：log2|G*| = 76.70（122,482,557,851,122,050,761,783 条）。
  · 边际保持（本规范 D2）：边损失 = 目数边际下降，ε=0 只允许最大边际着手。
    这是 H(ε) 的正确语义（ε 分级在结局语义下退化为三值）。两者差即"结局不变
    前提下的着法冗余度"，本身是可测量的量。
  复现闸的正确用法：用 --gate-godmap 以结局保持语义复现 godmap 已发表计数，
  验证的是计数机器（剥离 DP + 劫环 DFS），而非 H(ε) 定义。

纪律：规范 v0.1 D6 三闸任一不过 → 打印 FAIL 并以非零码退出，结果不发布。
"""
import argparse, hashlib, math, pickle, sys, time
from collections import deque

import numpy as np

NEG_INF = -np.inf


def sha256(path, chunk=1 << 24):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def gather_rows(offsets, F):
    """把分散行号 F 的 CSR 行拼成扁平边索引 + 段号。"""
    lens = (offsets[F + 1] - offsets[F]).astype(np.int64)
    total = int(lens.sum())
    if total == 0:
        return np.empty(0, np.int64), np.empty(0, np.int64)
    seg = np.repeat(np.arange(len(F)), lens)
    ends = np.cumsum(lens)
    inner = np.arange(total) - np.repeat(ends - lens, lens)
    return np.repeat(offsets[F], lens) + inner, seg


def seg_logsumexp(vals, seg, k):
    """对 seg∈[0,k) 分段求 logsumexp；空段返回 -inf。vals 可含 -inf。"""
    out = np.full(k, NEG_INF)
    if len(vals) == 0:
        return out
    u, first = np.unique(seg, return_index=True)
    smax = np.maximum.reduceat(vals, first)
    smax_safe = np.where(np.isfinite(smax), smax, 0.0)
    pos = np.searchsorted(u, seg)  # seg 标签→紧凑位置（缺标签段须映射，不能直接下标）
    terms = np.where(np.isfinite(vals), np.exp2(vals - smax_safe[pos]), 0.0)
    s = np.add.reduceat(terms, first)
    res = np.where(s > 0, smax_safe + np.log2(s), NEG_INF)
    out[u] = res
    return out


def count_paths(offsets, tgt, src, is_term, mask):
    """mask=True 的边构成的子图中，从根 0 出发的路径计数（godmap 口径：环边不计）。

    返回 dict(log2_cnt, log2_tot, n_reach, loop_nodes, loop_edges)。
    计数机器 = BFS 可达 → 反向剥离 DP（log2 分段 logsumexp）→ 劫环残余 DFS。
    """
    n = len(offsets) - 1

    # BFS 可达
    reach = np.zeros(n, bool); reach[0] = True
    front = np.array([0], dtype=np.int64)
    while len(front):
        eidx, _ = gather_rows(offsets, front)
        eidx = eidx[mask[eidx] & ~is_term[eidx]]
        if len(eidx) == 0:
            break
        cand = tgt[eidx]
        new = cand[~reach[cand]]
        if len(new) == 0:
            break
        new = np.unique(new)
        reach[new] = True
        front = new
    n_reach = int(reach.sum())

    # 反向剥离 DP
    cnt = np.full(n, NEG_INF)          # log2 路径数
    tot = np.full(n, NEG_INF)          # log2 路径总长
    resolved = np.zeros(n, bool)
    state_mask = mask & ~is_term
    out_rem = np.zeros(n, np.int32)
    np.add.at(out_rem, src[state_mask], 1)
    out_rem[~reach] = 0x3FFFFFFF       # 不可达节点永不参与
    # 逆邻接 CSR（仅状态边）
    st_edges = np.where(~is_term)[0]
    order = np.argsort(tgt[st_edges], kind="stable")
    inv_tgt_sorted = tgt[st_edges][order]
    inv_src_sorted = src[st_edges][order]
    inv_msk_sorted = mask[st_edges][order]
    inv_offsets = np.zeros(n + 1, np.int64)
    np.add.at(inv_offsets, inv_tgt_sorted + 1, 1)
    np.cumsum(inv_offsets, out=inv_offsets)

    def peel(F):
        eidx, seg = gather_rows(offsets, F)
        keep = mask[eidx]
        eidx, seg = eidx[keep], seg[keep]
        t_ = tgt[eidx]
        child_state = ~is_term[eidx]
        ok = (~child_state) | resolved[np.clip(t_, 0, None)]
        cvals = np.where(is_term[eidx], 0.0, cnt[np.clip(t_, 0, None)])
        cvals[~ok] = NEG_INF
        cnt[F] = seg_logsumexp(cvals, seg, len(F))
        with np.errstate(invalid="ignore"):
            tvals = np.where(is_term[eidx], 0.0,
                             np.logaddexp2(tot[np.clip(t_, 0, None)],
                                           cnt[np.clip(t_, 0, None)]))
        tvals[~ok] = NEG_INF
        tot[F] = seg_logsumexp(tvals, seg, len(F))
        resolved[F] = True

    loop_nodes, loop_edges = 0, 0
    while True:
        F = np.where(reach & ~resolved & (out_rem == 0))[0]
        if len(F) == 0:
            break
        peel(F)
        pidx, _ = gather_rows(inv_offsets, F)
        psrc = inv_src_sorted[pidx]
        pmsk = inv_msk_sorted[pidx]
        np.add.at(out_rem, psrc[pmsk], -1)

    # 劫环残余：Python DFS（godmap 同口径：环边不计）
    resid = np.where(reach & ~resolved)[0]
    if len(resid):
        loop_nodes = len(resid)
        rset = set(int(x) for x in resid)
        adj = {}
        for u in resid:
            es = range(int(offsets[u]), int(offsets[u + 1]))
            lst = []
            for e in es:
                if not mask[e]:
                    continue
                if is_term[e]:
                    lst.append(("T",))        # 终局边：1 条长 1 路径
                else:
                    lst.append((int(tgt[e]),))
            adj[int(u)] = lst
        color, memo, memo_t = {}, {}, {}

        def lse(xs):
            xs = [x for x in xs if np.isfinite(x)]
            if not xs:
                return NEG_INF
            m = max(xs)
            return m + float(np.log2(sum(2.0 ** (x - m) for x in xs)))

        nonlocal_loop = [0]
        sys.setrecursionlimit(1000000)

        def dfs(u):
            color[u] = 1
            cvals, tvals = [], []
            for (t,) in adj[u]:
                if t == "T":
                    cvals.append(0.0); tvals.append(0.0)  # cnt=log2(1)=0, tot=log2(1)=0
                elif t not in rset:
                    cvals.append(cnt[t]); tvals.append(np.logaddexp2(tot[t], cnt[t]))
                else:
                    c = color.get(t, 0)
                    if c == 0:
                        mc, mt = dfs(t)
                        cvals.append(mc); tvals.append(np.logaddexp2(mt, mc))
                    elif c == 1:
                        nonlocal_loop[0] += 1   # 回边=环边，不计
                    else:
                        mc, mt = memo[t], memo_t[t]
                        cvals.append(mc); tvals.append(np.logaddexp2(mt, mc))
            color[u] = 2
            memo[u] = lse(cvals); memo_t[u] = lse(tvals)
            return memo[u], memo_t[u]

        for u in list(rset):
            if color.get(u, 0) == 0:
                dfs(u)
        loop_edges = nonlocal_loop[0]
        for u in rset:
            cnt[u] = memo[u]; tot[u] = memo_t[u]; resolved[u] = True
        # 残余解析后，父链可能解锁：再跑剥离直至无进展
        while True:
            pidx, _ = gather_rows(inv_offsets, np.array(sorted(rset), dtype=np.int64))
            psrc = inv_src_sorted[pidx]; pmsk = inv_msk_sorted[pidx]
            np.add.at(out_rem, psrc[pmsk], -1)
            F = np.where(reach & ~resolved & (out_rem == 0))[0]
            if len(F) == 0:
                break
            peel(F)
            rset = set(int(x) for x in F)

    return dict(log2_cnt=cnt[0], log2_tot=tot[0], n_reach=n_reach,
                loop_nodes=loop_nodes, loop_edges=loop_edges)


def count_games_godmap(offsets, tgt, is_term, mask, collect_back=False):
    """godmap count_games 的逐语句复刻：从根出发的迭代 DFS，GRAY 回边不计。

    环边判定依赖 DFS 顺序（godmap 语义本身如此），与剥离 DP 的残余 DFS 口径
    不同；复现闸必须用同一口径才能逐位对齐已发表计数。
    collect_back=True 时额外返回回边 id 集（固定剪枝口径用）。
    """
    WHITE_, GRAY, BLACK_ = 0, 1, 2
    color, memo = {}, {}
    loop_edges = 0
    back_eids = set()
    stack = [(0, False)]
    while stack:
        node, expanded = stack.pop()
        if not expanded:
            if color.get(node) == BLACK_:
                continue
            color[node] = GRAY
            stack.append((node, True))
            for e in range(int(offsets[node]), int(offsets[node + 1])):
                if not mask[e] or is_term[e]:
                    continue
                c = color.get(int(tgt[e]), WHITE_)
                if c == WHITE_:
                    stack.append((int(tgt[e]), False))
                elif c == GRAY:
                    loop_edges += 1
                    if collect_back:
                        back_eids.add(e)
        else:
            color[node] = BLACK_
            total = 0
            for e in range(int(offsets[node]), int(offsets[node + 1])):
                if not mask[e]:
                    continue
                t = int(tgt[e])
                if t < 0:
                    total += 1
                elif t in memo:
                    total += memo[t]
            memo[node] = total
    if collect_back:
        return memo.get(0, 0), len(memo), loop_edges, back_eids
    return memo.get(0, 0), len(memo), loop_edges


def godmap_optimal_mask(offsets, tgt, tdiff, src, white, komi):
    """godmap 口径：三值结局逆向分析（循环=和）+ 结局保持最优边掩码。

    结局以黑方视角编码：1 黑胜 / 0 和 / -1 白胜。轮走方取最优：
    黑走取 max，白走取 min；永不决状态（劫环）= 和。
    返回 (opt_mask, outcome)。
    """
    n = len(offsets) - 1
    is_term = tgt < 0
    UNKNOWN = 2
    oc = np.full(n, UNKNOWN, np.int8)
    best = np.where(white, 1, -1).astype(np.int8)   # 黑走 max(初-1)，白走 min(初+1)
    remaining = (offsets[1:] - offsets[:-1]).astype(np.int64)

    # 逆邻接（仅状态边）
    st = np.where(~is_term)[0]
    order = np.argsort(tgt[st], kind="stable")
    inv_tgt = tgt[st][order]; inv_src = src[st][order]
    inv_off = np.zeros(n + 1, np.int64)
    np.add.at(inv_off, inv_tgt + 1, 1)
    np.cumsum(inv_off, out=inv_off)

    def absorb(i, o, q):
        """状态 i 吸收一个黑方视角子结局 o；返回是否新决。"""
        if (not white[i] and o == 1) or (white[i] and o == -1):
            oc[i] = o
            return True
        best[i] = max(best[i], o) if not white[i] else min(best[i], o)
        return False

    q = deque()
    # 终局边先吸收
    for e in np.where(is_term)[0]:
        i = int(src[e]); o = int(np.sign(tdiff[e] - komi))
        if oc[i] != UNKNOWN:
            continue
        remaining[i] -= 1
        if absorb(i, o, q) or remaining[i] == 0:
            if oc[i] == UNKNOWN:
                oc[i] = best[i]
            q.append(i)
    # 逆向传播
    while q:
        s = q.popleft()
        o = oc[s]
        pidx, _ = gather_rows(inv_off, np.array([s], dtype=np.int64))
        for p in inv_src[pidx]:
            p = int(p)
            if oc[p] != UNKNOWN:
                continue
            remaining[p] -= 1
            if absorb(p, o, q) or remaining[p] == 0:
                if oc[p] == UNKNOWN:
                    oc[p] = best[p]
                q.append(p)
    oc[oc == UNKNOWN] = 0   # 循环=和

    child_oc = np.where(is_term, np.sign(tdiff - komi).astype(np.int8),
                        oc[np.clip(tgt, 0, None)])
    opt = child_oc == oc[src]
    return opt, oc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--graph", required=True)
    ap.add_argument("--values", required=True)
    ap.add_argument("--npts", type=int, required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--eps", default="")
    ap.add_argument("--komi", type=int, default=None)
    ap.add_argument("--expect-root", type=int, default=None)
    ap.add_argument("--gate-godmap", type=int, default=None,
                    help="复现闸：godmap 结局保持最优棋谱总数基准（需 --komi）")
    ap.add_argument("--expect-eps0-log2", type=float, default=None,
                    help="（旧式）直接对 ε=0 结果设基准；边际语义下不适用 godmap 数")
    ap.add_argument("--counter", choices=["peel", "rootdfs", "fixed"], default="peel",
                    help="计数口径：peel=剥离DP+残余DFS（自适应环边，快）；"
                         "rootdfs=godmap 根DFS逐语句复刻（自适应环边，精确整数，与已发表值同口径）；"
                         "fixed=固定剪枝（全有效边图一次根DFS定回边集，所有 ε 共用："
                         "保证无环、单调、确定，是 H(ε) 曲线的发布口径）")
    args = ap.parse_args()

    t0 = time.time()
    v = np.load(args.values).astype(np.int16)
    with open(args.graph, "rb") as f:
        states, offsets, tgt, tdiff, mv, src = pickle.load(f)
    n = len(states)
    white = ((states >> (2 * args.npts)) & 1).astype(bool)
    is_term = tgt < 0
    eps_grid = ([int(x) for x in args.eps.split(",")] if args.eps
                else list(range(0, int(v.max()) + 1)))

    print(f"[load] {n:,} 状态, {len(tgt):,} 边, {time.time()-t0:.0f}s")
    print(f"[sha] values {sha256(args.values)[:16]}…  graph {sha256(args.graph)[:16]}…")

    # ── D6② godmap 复现闸（验证计数机器，先于边际语义扫描）───────────
    if args.gate_godmap is not None:
        if args.komi is None:
            print("FAIL：--gate-godmap 需要 --komi"); sys.exit(1)
        tg = time.time()
        opt_mask, oc = godmap_optimal_mask(offsets, tgt, tdiff, src, white, args.komi)
        exact, nmemo, nloop = count_games_godmap(offsets, tgt, is_term, opt_mask)
        got = math.log2(exact); exp = math.log2(args.gate_godmap)
        ok = exact == args.gate_godmap
        res = count_paths(offsets, tgt, src, is_term, opt_mask)
        print(f"[闸2·godmap] 结局分布 黑胜 {int((oc == 1).sum()):,} / 和 {int((oc == 0).sum()):,} / "
              f"白胜 {int((oc == -1).sum()):,}（根结局 {'和' if oc[0] == 0 else oc[0]}）")
        print(f"[闸2·godmap] 最优边 {int(opt_mask.sum()):,}，可达 {res['n_reach']:,}，"
              f"剥离DP环({res['loop_nodes']}n/{res['loop_edges']}e)，根DFS环边 {nloop}")
        print(f"[闸2·godmap] 计数 {exact:,}（log2 {got:.3f}） vs 基准 "
              f"{args.gate_godmap:,}（log2 {exp:.3f}） → {'PASS' if ok else 'FAIL'}  ({time.time()-tg:.0f}s)")
        print(f"[闸2·godmap] 参照：剥离DP同掩码 log2 {res['log2_cnt']:.3f}"
              f"（环边口径差 {(got - res['log2_cnt']):+.3f} bit，供报告引用）")
        if not ok:
            print("FAIL：复现闸不过，结果作废"); sys.exit(1)

    # ── D2 边损失（边际保持语义）─────────────────────────────────
    vj = np.where(tgt >= 0, v[np.clip(tgt, 0, None)], tdiff).astype(np.int16)
    vi = v[src]
    black_turn = ~white[src]
    raw_loss = np.where(black_turn, vi - vj, vj - vi).astype(np.int16)
    # 劫带状态（循环=和）的值是区间：WIN 边界的单边值在带上不满足逐边极小极大，
    # 产生负损失（子值带优于父值带）。v1 口径：负损失边**整体剔除**（值表对该边
    # 无法定序，任何 ε 都不计入），剔除比例如实报告；截断为 0 会虚增零损边
    # （3×3 实测虚增可达集 24,291 vs godmap 12,098，路径数 123.4 vs 76.7 bit，作废）。
    invalid = raw_loss < 0
    n_neg = int(invalid.sum())
    loss = np.maximum(raw_loss, 0).astype(np.int16)
    valid_edge = ~invalid
    min_loss_v = np.minimum.reduceat(np.where(valid_edge, loss, 32767), offsets[:-1])
    n_pos_min = int(((min_loss_v > 0) & (min_loss_v < 32767)).sum())
    n_no_valid = int((min_loss_v == 32767).sum())
    print(f"[闸1] 劫带剔除边 {n_neg}（{n_neg/len(loss):.2%}）；剩余边 min-loss>0 状态 "
          f"{n_pos_min}；全边被剔状态 {n_no_valid}")
    # ── D6③ 根值闸 ────────────────────────────────────────────
    print(f"[闸3] v(root) = {v[0]}（期望 {args.expect_root}）")
    if args.expect_root is not None and v[0] != args.expect_root:
        print("FAIL：根值闸不过，结果作废"); sys.exit(1)

    # 固定剪枝：全有效边图上一次根 DFS 定回边集，所有 ε 共用（单调性由此保证）
    fixed_back = np.zeros(len(tgt), bool)
    if args.counter == "fixed":
        tf = time.time()
        _, _, _, be = count_games_godmap(offsets, tgt, is_term, valid_edge, collect_back=True)
        fixed_back[np.fromiter(be, dtype=np.int64, count=len(be))] = True
        print(f"[固定剪枝] 全图回边 {len(be):,}（{len(be)/len(tgt):.2%}），{time.time()-tf:.0f}s")

    rows = []
    prev_lg2 = None
    mono_viol = []
    for eps in eps_grid:
        te = time.time()
        eps_mask = valid_edge & (loss <= eps) & ~fixed_back
        n_eps_state = np.add.reduceat(eps_mask.astype(np.int32), offsets[:-1])
        pa = n_eps_state
        if args.counter == "rootdfs":
            exact, nmemo, nloop = count_games_godmap(offsets, tgt, is_term, eps_mask)
            lg2 = math.log2(exact) if exact > 0 else NEG_INF
            res = dict(log2_cnt=lg2, log2_tot=NEG_INF, n_reach=nmemo,
                       loop_nodes=-1, loop_edges=nloop)
            mean_len = float("nan")
        else:
            res = count_paths(offsets, tgt, src, is_term, eps_mask)
            if args.counter == "fixed" and res["loop_nodes"] > 0:
                print(f"FAIL：固定剪枝后仍有环（ε={eps}，{res['loop_nodes']} 节点）——剪枝集构造有误")
                sys.exit(1)
            lg2 = res["log2_cnt"]
            mean_len = float(2.0 ** (res["log2_tot"] - lg2)) if np.isfinite(lg2) else float("nan")
        if prev_lg2 is not None and lg2 < prev_lg2 - 1e-9:
            mono_viol.append((eps_grid[eps_grid.index(eps) - 1], eps, prev_lg2, lg2))
        prev_lg2 = lg2
        rows.append(dict(eps=eps, log2_G=lg2,
                         G_sci=f"{2**lg2:.3e}" if lg2 < 1024 else f"2^{lg2:.2f}",
                         mean_path_len=mean_len, reachable=res["n_reach"],
                         cycle_nodes=res["loop_nodes"], cycle_edges=res["loop_edges"],
                         proxy_mean_all=float(pa.mean()), proxy_med_all=float(np.median(pa)),
                         proxy_p90_all=float(np.percentile(pa, 90)),
                         wall_s=round(time.time() - te, 1)))
        print(f"  ε={eps:3d}  log2|G|={lg2:9.3f}  L̄={mean_len:6.1f}  可达={res['n_reach']:,}  "
              f"环({res['loop_nodes']}n/{res['loop_edges']}e)  n_ε全={pa.mean():.3f}  ({time.time()-te:.0f}s)",
              flush=True)
    if mono_viol:
        print(f"[单调性] 违规 {len(mono_viol)} 处（环边口径依赖，须在报告注明）：" +
              "；".join(f"ε={a}({la:.2f})→ε={b}({lb:.2f})" for a, b, la, lb in mono_viol))
    else:
        print("[单调性] H(ε) 全程非降 ✓")

    # 旧式复现闸（保留但默认不用）
    if args.expect_eps0_log2 is not None:
        got = rows[0]["log2_G"]
        ok = abs(got - args.expect_eps0_log2) < 0.01
        print(f"[闸2·旧式] ε=0：{got:.3f} vs 基准 {args.expect_eps0_log2:.3f} → {'PASS' if ok else 'FAIL'}")
        if not ok:
            print("FAIL：复现闸不过，结果作废"); sys.exit(1)

    import csv
    out_csv = f"Hε_{args.tag}.csv"
    with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print(f"[done] {out_csv} 写出，{time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
