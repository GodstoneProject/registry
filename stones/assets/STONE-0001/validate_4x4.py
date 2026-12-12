# -*- coding: utf-8 -*-
"""
validate_4x4.py — 4×4 扫描结果独立验证（STONE-0001 首个自产棘轮事件的质检）

三件事，算法上均独立于 solve_komi 的不动点迭代：
  A. 闭包抽检：随机抽 5,000 个规范形状态，用引擎重算全部合法后继并规范化，
     与存盘边表逐条比对（检验建图正确性）。
  B. 分层吸引子求解：从终局边逐层向外构造"黑方必胜域"（白方同理），
     层级即必胜深度上界——与逆向归纳是不同的计算路径。
     在 komi ∈ {0, 1, 16, 17} 上复算根局面归属，与扫描结果对表。
  C. 循环见证：komi=1 下从根局面模拟"双方都不进对方必胜域"的对弈，
     捕获实际循环并打印棋盘（解释"和棋带"的物理图像）。
"""
import numpy as np, pickle, os, sys, time, random

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from go4fast import BoardFast

PKL = os.path.join(HERE, "graph4_canon.pkl")
NPTS = 16

def load_graph():
    print("加载 graph4_canon.pkl ...", flush=True)
    t0 = time.time()
    g = pickle.load(open(PKL, "rb"))
    states, offsets, tgt, tdiff, mv, src = g
    print(f"  {len(states):,} 状态, {len(tgt):,} 边, {time.time()-t0:.0f}s", flush=True)
    return states, offsets, tgt, tdiff, mv, src

# ---------- A. 闭包抽检 ----------
def closure_check(states, offsets, tgt, tdiff, mv, K=5000, seed=7):
    eng = BoardFast(4)
    order = np.argsort(states)
    sorted_states = states[order]
    def find(s):
        pos = np.searchsorted(sorted_states, s)
        if pos < len(sorted_states) and sorted_states[pos] == s:
            return int(order[pos])
        return -1
    rng = random.Random(seed)
    n = len(states)
    bad = 0
    for _ in range(K):
        i = rng.randrange(n)
        s = int(states[i])
        lo, hi = int(offsets[i]), int(offsets[i + 1])
        stored = sorted((int(mv[k]), int(tgt[k]), int(tdiff[k])) for k in range(lo, hi))
        expect = []
        for m in eng.legal_moves(s):
            if m == -1 and eng.pass_ends_game(s):
                expect.append((-1, -1, int(eng.score_diff_of_state(s))))
                continue
            s2 = eng.play(s, m)
            if s2 is None:
                continue
            j = find(int(eng.canon(s2)))
            if j < 0:
                bad += 1
                print(f"  后继不在状态表！state={s} move={m}")
                break
            expect.append((m, j, 0))
        else:
            if sorted(expect) != stored:
                bad += 1
                print(f"  边表不一致：state index {i}")
                if bad <= 2:
                    print("   stored:", stored[:6], "\n   expect:", sorted(expect)[:6])
    print(f"A. 闭包抽检：{K} 个状态，{'全部一致 ✓' if bad == 0 else f'{bad} 处不一致 ✗'}", flush=True)
    return bad == 0

# ---------- B. 分层吸引子 ----------
def attractor(states, offsets, tgt, tdiff, src, komi, for_black=True):
    """逐层构造 for_black 方的必胜域。返回 (inA: bool[n], depth: int16[n])。"""
    n = len(states)
    white_turn = ((states >> (2 * NPTS)) & 1).astype(bool)
    is_term = tgt < 0
    # 终局边对 attractor 方的价值
    d = tdiff.astype(np.int32)
    if for_black:
        # 黑方轮走且 d>komi → 黑立胜（存在边）；白方轮走且 d<=komi → 对黑是"坏边"
        term_good = is_term & (d > komi)
        edge_bad_forever = is_term & (d <= komi)
    else:
        term_good = is_term & (d < komi)
        edge_bad_forever = is_term & (d >= komi)
    src_white = white_turn[src]
    # 存在方（attractor 方轮走）= 有好边即入；全称方 = 所有边都入才入
    deg = np.diff(offsets).astype(np.int32)
    inA = np.zeros(n, dtype=bool)
    depth = np.full(n, -1, dtype=np.int16)
    # 第 0 层：存在方有直接必胜终局边；全称方不可能在第 0 层
    exist_mask = src_white if for_black else ~src_white  # 源状态轮走方 ≠ attractor 方
    exist_mask = ~exist_mask if False else exist_mask
    # 存在方 = attractor 方轮走的状态：
    src_is_mover = (src_white != for_black)  # white_turn==False(黑走) 时 for_black=True → 存在方
    good_edge = np.zeros(len(tgt), dtype=bool)
    good_edge[is_term] = term_good[is_term]
    if for_black:
        mover_states = ~white_turn
    else:
        mover_states = white_turn
    # 迭代
    layer = 0
    while True:
        # 存在方入域
        cnt_good = np.bincount(src[good_edge], minlength=n)
        add_exist = mover_states & ~inA & (cnt_good > 0)
        # 全称方入域：所有边都 good（good_edge 随 inA 扩大）
        cnt_bad = np.bincount(src, weights=~good_edge, minlength=n)
        add_univ = (~mover_states) & ~inA & (cnt_bad == 0) & (deg > 0)
        add = add_exist | add_univ
        if not add.any():
            break
        inA |= add
        depth[add] = layer
        layer += 1
        # 更新 good_edge：指向新入域状态的普通边变 good
        good_edge |= (~is_term) & inA[np.clip(tgt, 0, None)]
    return inA, depth, layer

def run_attractor_checks(states, offsets, tgt, tdiff, src, scan_truth):
    print("B. 分层吸引子复算：", flush=True)
    ok = True
    for komi in (0, 1, 16, 17):
        t0 = time.time()
        bA, _, bl = attractor(states, offsets, tgt, tdiff, src, komi, for_black=True)
        wA, _, wl = attractor(states, offsets, tgt, tdiff, src, komi, for_black=False)
        root_b, root_w = bool(bA[0]), bool(wA[0])
        outcome = "黑胜" if root_b else ("白胜" if root_w else "和")
        expect = scan_truth[komi]
        mark = "✓" if outcome == expect else "✗ 不一致!"
        ok &= (outcome == expect)
        print(f"  komi={komi:+d}  吸引子: 黑域{bl}层/白域{wl}层 → 根: {outcome}  {mark}  ({time.time()-t0:.0f}s)", flush=True)
    return ok

# ---------- C. 循环见证 ----------
def witness_cycle(states, offsets, tgt, tdiff, mv, src, komi=1, cap=600):
    eng = BoardFast(4)
    bA, _, _ = attractor(states, offsets, tgt, tdiff, src, komi, for_black=True)
    wA, _, _ = attractor(states, offsets, tgt, tdiff, src, komi, for_black=False)
    s2i_order = np.argsort(states)
    path, seen = [], {}
    cur = 0
    while True:
        if cur in seen:
            cyc = path[seen[cur]:]
            print(f"C. 循环见证（komi={komi}）：第 {seen[cur]} 手回到第 {len(path)} 手，环长 {len(cyc)} 状态", flush=True)
            for idx in cyc:
                print(f"  --- 状态 #{idx} ---")
                print(eng.render(int(states[idx])))
            return
        seen[cur] = len(path)
        path.append(cur)
        lo, hi = int(offsets[cur]), int(offsets[cur + 1])
        white_turn = bool((states[cur] >> (2 * NPTS)) & 1)
        chosen = None
        for k in range(lo, hi):
            t = int(tgt[k])
            if t < 0:
                continue
            # 双方都不走进对方必胜域
            if (not white_turn and not wA[t]) or (white_turn and not bA[t]):
                chosen = t
                break
        if chosen is None or len(path) > cap:
            print(f"C. 未能捕获循环（{len(path)} 手内），仅依赖 A/B 验证", flush=True)
            return
        cur = chosen

def main():
    states, offsets, tgt, tdiff, mv, src = load_graph()
    scan_truth = {0: "黑胜", 1: "和", 16: "和", 17: "白胜"}  # 来自 run4c.log
    ok_a = closure_check(states, offsets, tgt, tdiff, mv)
    ok_b = run_attractor_checks(states, offsets, tgt, tdiff, src, scan_truth)
    witness_cycle(states, offsets, tgt, tdiff, mv, src, komi=1)
    print("\n判定：", "PASS" if (ok_a and ok_b) else "FAIL", flush=True)

if __name__ == "__main__":
    main()
