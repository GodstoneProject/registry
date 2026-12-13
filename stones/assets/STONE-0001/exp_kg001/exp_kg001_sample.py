# -*- coding: utf-8 -*-
"""exp_kg001_sample.py — EXP-KG-001 分层采样（方案 v0.1 §3）

从 4×4 规范形状态空间抽 400 个局面，钉死 seed=20261213。
排除：哨兵 127、带劫点状态、前一手已虚手状态（GTP initialStones 无法表达）。
输出 positions.jsonl：pid, state_hex, v, player, stones, stratum, outcome0, initialStones。
"""
import numpy as np, pickle, json, argparse, random, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from go4fast import BoardFast

NPTS, SIZE = 16, 4
SEED = 20261213

def gtp_coord(p):
    r, c = divmod(p, SIZE)
    return chr(ord('A') + c) + str(SIZE - r)   # 4×4 无 'I' 跳号问题

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--graph", default=r"pack/上帝之石计划_迁移包/05_四乘四枚举器/graph4_canon.pkl")
    ap.add_argument("--values", default=os.path.join(HERE, "..", "values_4x4.npy"))
    ap.add_argument("--out", default=os.path.join(HERE, "positions.jsonl"))
    args = ap.parse_args()

    t0 = time.time()
    g = pickle.load(open(args.graph, "rb"))
    states = g[0]
    v = np.load(args.values)
    assert len(states) == len(v)
    print(f"加载 {len(states):,} 状态（{time.time()-t0:.0f}s）")

    white_turn = ((states >> (2 * NPTS)) & 1).astype(bool)
    eng = BoardFast(SIZE)
    ko_shift, ko_bits, pp_bit = eng.ko_shift, eng.ko_bits, eng.pp_bit
    ko = ((states >> ko_shift) & ((1 << ko_bits) - 1)).astype(np.int64) - 1
    prev_pass = ((states >> pp_bit) & 1).astype(bool)

    bm = states & ((1 << NPTS) - 1)
    wm = (states >> NPTS) & ((1 << NPTS) - 1)
    occ = (bm | wm).astype(np.uint32)
    stones = np.unpackbits(occ.view(np.uint8).reshape(-1, 4), axis=1).sum(axis=1)

    ok = (v != 127) & (ko == -1) & (~prev_pass)
    idx_all = np.nonzero(ok)[0]
    print(f"可采样池 {len(idx_all):,} / {len(states):,}")

    rng = random.Random(SEED)
    chosen, used = [], set()
    def pick(idxs, quota, tag):
        pool = [int(i) for i in idxs if int(i) not in used]
        rng.shuffle(pool)
        take = pool[:quota]
        for i in take:
            used.add(i)
            chosen.append((i, tag))
        print(f"  层 {tag}: 需求 {quota}, 实得 {len(take)}（池 {len(pool):,}）")

    strata = [
        (idx_all[stones[idx_all] <= 4], 60, "opening(<=4子)"),
        (idx_all[(stones[idx_all] >= 5) & (stones[idx_all] <= 11)], 120, "midgame(5-11子)"),
        (idx_all[stones[idx_all] >= 12], 120, "endgame(>=12子)"),
        (idx_all[np.abs(v[idx_all].astype(np.int32)) <= 2], 60, "knife(|v|<=2)"),
        (idx_all[np.abs(v[idx_all].astype(np.int32)) >= 9], 40, "blowout(|v|>=9)"),
    ]
    for idxs, quota, tag in strata:
        pick(idxs, quota, tag)

    with open(args.out, "w", encoding="utf-8") as f:
        for pid, (i, tag) in enumerate(chosen):
            s = int(states[i]); vv = int(v[i])
            bml, wml = [], []
            for p in range(NPTS):
                if (int(bm[i]) >> p) & 1: bml.append(p)
                if (int(wm[i]) >> p) & 1: wml.append(p)
            player = "W" if white_turn[i] else "B"
            # komi=0 轮走方视角精确结局：黑先 mover 胜 iff v>0；白先 iff v<0
            if vv == 0: oc0 = "draw"
            elif (vv > 0) != bool(white_turn[i]): oc0 = "mover_win"
            else: oc0 = "mover_loss"
            rec = {
                "pid": pid, "state_hex": hex(s), "v": vv, "player": player,
                "stones": int(stones[i]), "stratum": tag, "outcome0": oc0,
                "initialStones": [["B", gtp_coord(p)] for p in bml] + [["W", gtp_coord(p)] for p in wml],
            }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"写出 {len(chosen)} 个局面 → {args.out}")

if __name__ == "__main__":
    main()
