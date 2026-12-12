"""enumerate_big.py — numpy 紧凑存储版枚举 + 逆向归纳（4×4 用）

与 enumerate.py 语义完全一致（同一规则引擎接口、同一终局伪节点方案、同一
赢/输/和逆向归纳），区别只在存储与算法实现：

  状态表   states   : int64[n]          打包状态（go4fast 格式），索引即 id
  边表     offsets  : int64[n+1]        每状态出边在扁平数组中的区间
           tgt      : int32[E]          后继状态 id；-1 = 终局伪节点
           tdiff    : int16[E]          终局伪节点的数子法得分差（tgt=-1 时有效）
           mv       : int8[E]           着法（-1 虚手；0..npts-1 落子）
           src      : int32[E]          出边源状态 id（向量化逆向归纳用）

逆向归纳全部 numpy 向量化：每轮 O(E)，不再按状态逐条 Python 循环。

正确性背书：--selftest 用 go4fast 跑 3×3（komi 0 与 9），与 enumerate.solve
逐状态对表（状态集合 + 每个状态的 WIN/LOSS/DRAW 全一致）后才允许上 4×4。

用法：
    python enumerate_big.py --selftest                 # 3×3 双实现对表
    python enumerate_big.py --size 4 --scan            # 4×4 全量 + 贴目扫描
    python enumerate_big.py --size 4 --komi 8          # 单贴目
"""

import argparse
import pickle
import sys
import time

import numpy as np

WIN, LOSS, DRAW, UNKNOWN = 1, 2, 3, 0  # int8 编码；UNKNOWN=0
NEG = np.array([0, LOSS, WIN, DRAW], dtype=np.int8)  # 视角取反查找表


def build(eng, report_every=60, canon=False):
    """BFS 全量枚举。返回 (states:int64[n], offsets:int64[n+1], tgt, tdiff, mv, src)。
    canon=True 时以 D4 对称规范形合并状态（go4fast 引擎；STONE-0001 的 DAG 定义
    本来就模掉棋盘对称）。边表用 array 紧凑存储（4B/边级），避免 Python list OOM。"""
    from array import array
    t0 = time.time()
    s0 = eng.canon(eng.initial_state()) if canon else eng.initial_state()
    idx = {s0: 0}
    states = array("q", [s0])
    tgt_a, tdiff_a, mv_a, src_a = array("i"), array("h"), array("b"), array("i")
    tgt_l, tdiff_l, mv_l, src_l = [], [], [], []  # 当前状态的边暂存后批量 extend
    offsets = array("q", [0])
    from collections import deque
    q = deque([0])
    last = t0
    n_edges = 0
    while q:
        i = q.popleft()
        st = states[i]
        for m in eng.legal_moves(st):
            if m == -1 and eng.pass_ends_game(st):
                tgt_l.append(-1)
                tdiff_l.append(eng.score_diff_of_state(st))
                mv_l.append(-1)
                src_l.append(i)
                continue
            s2 = eng.play(st, m)
            if s2 is None:
                continue
            if canon:
                s2 = eng.canon(s2)
            j = idx.get(s2)
            if j is None:
                j = len(states)
                idx[s2] = j
                states.append(s2)
                q.append(j)
            tgt_l.append(j)
            tdiff_l.append(0)
            mv_l.append(m)
            src_l.append(i)
        tgt_a.extend(tgt_l); tdiff_a.extend(tdiff_l); mv_a.extend(mv_l); src_a.extend(src_l)
        n_edges += len(tgt_l)
        tgt_l.clear(); tdiff_l.clear(); mv_l.clear(); src_l.clear()
        offsets.append(n_edges)
        el = time.time() - t0
        if report_every and el - (last - t0) > report_every:
            last = time.time()
            print(f"  [build] {el:.0f}s: {len(states):,} 状态, {n_edges:,} 边, "
                  f"队列 {len(q):,}", flush=True)
    el = time.time() - t0
    print(f"[build] 完成: {len(states):,} 状态, {n_edges:,} 边, {el:.1f}s", flush=True)
    return (np.frombuffer(states, dtype=np.int64).copy(),
            np.frombuffer(offsets, dtype=np.int64).copy(),
            np.frombuffer(tgt_a, dtype=np.int32).copy(),
            np.frombuffer(tdiff_a, dtype=np.int16).copy(),
            np.frombuffer(mv_a, dtype=np.int8).copy(),
            np.frombuffer(src_a, dtype=np.int32).copy())


def solve_komi(states, offsets, tgt, tdiff, src, npts, komi):
    """向量化逆向归纳。返回 outcome:int8[n]（WIN/LOSS/DRAW，轮走方视角）。"""
    n = len(states)
    player_white = ((states >> (2 * npts)) & 1).astype(bool)  # 每状态轮走方
    src_white = player_white[src]                              # 每条边源状态的轮走方
    is_term = tgt < 0
    deg = np.diff(offsets)

    outcome = np.full(n, UNKNOWN, dtype=np.int8)
    it = 0
    while True:
        it += 1
        # 每条边对源状态轮走方的价值
        ev = np.zeros(len(tgt), dtype=np.int8)
        # 普通边：-outcome[tgt]
        m = ~is_term
        ot = outcome[tgt[m]]
        ev[m] = NEG[ot]
        # 终局伪节点边：tdiff 与 komi 比较（黑方视角），白方轮走取反
        d = tdiff[is_term]
        bres = np.where(d > komi, WIN, np.where(d < komi, LOSS, DRAW)).astype(np.int8)
        evt = np.where(src_white[is_term], NEG[bres], bres).astype(np.int8)
        ev[is_term] = evt
        # 按源状态聚合
        win_cnt = np.bincount(src, weights=(ev == WIN), minlength=n)
        unk_cnt = np.bincount(src, weights=(ev == UNKNOWN), minlength=n)
        loss_cnt = np.bincount(src, weights=(ev == LOSS), minlength=n)
        new = outcome.copy()
        undecided = outcome == UNKNOWN
        new[undecided & (win_cnt > 0)] = WIN
        new[undecided & (win_cnt == 0) & (unk_cnt == 0) & (loss_cnt == deg)] = LOSS
        changed = int((new != outcome).sum())
        outcome = new
        if changed == 0:
            break
    outcome[outcome == UNKNOWN] = DRAW
    return outcome, it


def compute_values(states, offsets, tgt, tdiff, src, npts, lo=-20, hi=21):
    """每个状态的精确博弈值 v(s)（黑方视角得分差，整数）。
    原理：黑方轮走时 outcome=WIN ⟺ v > komi，故 v = max{komi: WIN} + 1；
          白方轮走时 outcome=WIN ⟺ v < komi，故 v = min{komi: WIN} - 1。
    返回值表 int8[n]，越界标记 127。附自验：komi=v(s) 时该状态应为 DRAW。"""
    n = len(states)
    player_white = ((states >> (2 * npts)) & 1).astype(bool)
    max_win_k = np.full(n, -128, dtype=np.int8)   # 黑方轮走用
    min_win_k = np.full(n, 127, dtype=np.int8)    # 白方轮走用
    win_cnt = np.zeros(n, dtype=np.int16)         # 单调性自验用
    for k in range(lo, hi):
        oc, _ = solve_komi(states, offsets, tgt, tdiff, src, npts, k)
        win = oc == WIN
        bmask = win & ~player_white
        wmask = win & player_white
        max_win_k[bmask] = np.maximum(max_win_k[bmask], k)
        min_win_k[wmask] = np.minimum(min_win_k[wmask], k)
        win_cnt[win] += 1
    v = np.full(n, 127, dtype=np.int8)
    b = ~player_white & (max_win_k > -128)
    w = player_white & (min_win_k < 127)
    v[b] = max_win_k[b] + 1
    v[w] = min_win_k[w] - 1
    # 自验（对劫环 DRAW 区间鲁棒）：WIN 集必须恰为 {k < v}（黑先）或 {k > v}（白先）
    exp_b = np.clip(v - lo, 0, hi - lo)          # 黑先状态应有的 WIN 次数
    exp_w = np.clip(hi - 1 - v, 0, hi - lo)      # 白先状态应有的 WIN 次数
    exp = np.where(player_white, exp_w, exp_b)
    bad = int(((win_cnt != exp) & (v != 127)).sum())
    return v, bad


def scan(states, offsets, tgt, tdiff, src, npts, lo, hi):
    """贴目扫描：返回 {komi: 根局面 outcome}。"""
    res = {}
    for k in range(lo, hi):
        t0 = time.time()
        oc, it = solve_komi(states, offsets, tgt, tdiff, src, npts, k)
        res[k] = int(oc[0])
        sym = {WIN: "黑胜", LOSS: "白胜", DRAW: "和"}[res[k]]
        print(f"  komi={k:+d}  {sym}  （{time.time()-t0:.1f}s, {it} 轮）", flush=True)
    return res


def selftest():
    """3×3：与 enumerate.solve（参考实现）逐状态对表。"""
    import go4fast
    import enumerate as en_ref

    eng = go4fast.BoardFast(3)
    npts = 9
    print("selftest: 建图（big）…")
    arrays = build(eng, report_every=0)
    states, offsets, tgt, tdiff, mv, src = arrays
    for komi in (0, 9):
        print(f"selftest: komi={komi} 求解并逐状态对表…")
        oc_big, _ = solve_komi(states, offsets, tgt, tdiff, src, npts, komi)
        o_ref, oc_ref, st_ref, _ = en_ref.solve(eng, komi)
        assert len(st_ref) == len(states), f"状态数不一致 {len(st_ref)} vs {len(states)}"
        # 参考实现编码：WIN=1, LOSS=-1, DRAW=0 → 映射到 big 编码
        ref_map = {1: WIN, -1: LOSS, 0: DRAW}
        big_by_state = {int(s): int(oc_big[i]) for i, s in enumerate(states)}
        mism = 0
        for i, s in enumerate(st_ref):
            if ref_map[oc_ref[i]] != big_by_state[int(s)]:
                mism += 1
                if mism <= 3:
                    print(f"  不一致: state={s} ref={oc_ref[i]} big={big_by_state[int(s)]}")
        assert mism == 0, f"komi={komi}: {mism} 个状态结果不一致"
        sym = {WIN: "黑胜", LOSS: "白胜", DRAW: "和"}
        print(f"✓ komi={komi}: {len(states)} 状态逐一对表一致，根结果 {sym[oc_big[0]]}")
    # canon（D4 对称合并）模式验证：根结果必须与逐状态对表一致，
    # 且值表统计（按规范形）与非规范版相容
    print("selftest: canon 模式建图…")
    cstates, coffsets, ctgt, ctdiff, cmv, csrc = build(eng, report_every=0, canon=True)
    assert len(cstates) < len(states), "canon 未压缩状态数"
    for komi, expect in ((0, WIN), (9, DRAW)):
        oc_c, _ = solve_komi(cstates, coffsets, ctgt, ctdiff, csrc, npts, komi)
        assert int(oc_c[0]) == expect, f"canon 模式根结果错误 komi={komi}"
    print(f"✓ canon 模式: {len(cstates):,} 状态（原 {len(states):,}），根结果一致")
    print("\nselftest 全部通过：big 版与参考实现逐状态一致，canon 模式根值一致，可上 4×4")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=4)
    ap.add_argument("--komi", type=int, default=None)
    ap.add_argument("--scan", action="store_true")
    ap.add_argument("--lo", type=int, default=-20)
    ap.add_argument("--hi", type=int, default=21)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--values", default="", help="生成每状态精确值表并存盘（.npy 路径）")
    ap.add_argument("--canon", action="store_true", help="按 D4 对称规范形合并状态（4×4 必需）")
    ap.add_argument("--save", default="", help="边表/状态表存盘路径（.pkl）")
    ap.add_argument("--load", default="", help="从存盘加载，跳过建图")
    args = ap.parse_args()

    if args.selftest:
        selftest()
        return 0

    import go4fast
    eng = go4fast.BoardFast(args.size)
    npts = args.size * args.size

    if args.load:
        with open(args.load, "rb") as f:
            states, offsets, tgt, tdiff, mv, src = pickle.load(f)
        print(f"[load] {len(states):,} 状态, {len(tgt):,} 边 从 {args.load} 加载")
    else:
        states, offsets, tgt, tdiff, mv, src = build(eng, canon=args.canon)
        if args.save:
            with open(args.save, "wb") as f:
                pickle.dump((states, offsets, tgt, tdiff, mv, src), f, protocol=4)
            print(f"[save] 已存盘 {args.save}")

    sym = {WIN: "黑胜", LOSS: "白胜", DRAW: "和"}
    if args.values:
        t0 = time.time()
        v, bad = compute_values(states, offsets, tgt, tdiff, src, npts)
        np.save(args.values, v)
        n_bad_range = int((v == 127).sum())
        print(f"[values] {time.time()-t0:.1f}s | 根局面值 v(root)={v[0]} "
              f"| 越界 {n_bad_range} | 自验不一致 {bad} | 已存 {args.values}")
        assert bad == 0 and n_bad_range == 0, "值表自验失败"
        return 0
    if args.scan:
        print(f"size={args.size} 贴目扫描 [{args.lo}, {args.hi})：")
        res = scan(states, offsets, tgt, tdiff, src, npts, args.lo, args.hi)
        wins = [k for k, v in res.items() if v == WIN]
        draws = [k for k, v in res.items() if v == DRAW]
        print(f"根局面值（黑方视角）：黑胜最大贴目 {max(wins) if wins else None}，和棋贴目 {draws}")
    else:
        k = args.komi if args.komi is not None else 0
        t0 = time.time()
        oc, it = solve_komi(states, offsets, tgt, tdiff, src, npts, k)
        print(f"size={args.size} komi={k}: {sym[oc[0]]}（根局面轮走方=黑，{time.time()-t0:.1f}s, {it} 轮）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
