# -*- coding: utf-8 -*-
"""
prepare.py — STP-EXP-001 实例抽样与提示词生成

真值表：../05_四乘四枚举器/graph3.pkl + values_3x3.npy
  states[i] = 打包状态（直接后继建图，非 D4 合并）；values[i] = 黑方视角最优得分差（komi 0）
范围声明（v0.1 受测子集）：仅抽 ko=-1 且 prev_pass=False 的状态
  （无劫争、非对手刚虚手）——提示词复杂度控制，结果披露时须注明。

产出：out/instances.jsonl（含答案缓存：每合法着的 Δ 与最优着数，供裁决复用）
"""
import pickle, numpy as np, json, os, sys, random

HERE = os.path.dirname(os.path.abspath(__file__))
ENUM = os.path.join(HERE, "..", "05_四乘四枚举器")
sys.path.insert(0, ENUM)
from go4fast import BoardFast, BLACK, WHITE

SIZE = 3
SEED = 42
QUOTA = {"extreme": 150, "mid": 150, "fine": 150, "any": 50}

def pt_label(p, size=SIZE):
    r, c = divmod(p, size)
    return f"{chr(65 + c)}{size - r}"

def render_ascii(eng, s):
    bm, wm, player, ko, pp = eng.unpack(s)
    lines = ["  A B C"]
    for r in range(SIZE):
        row = []
        for c in range(SIZE):
            p = r * SIZE + c
            row.append("X" if (bm >> p) & 1 else ("O" if (wm >> p) & 1 else "."))
        lines.append(f"{SIZE - r} " + " ".join(row))
    return "\n".join(lines)

def child_value(eng, s2i, values, s, m):
    """返回走子后局面的黑方视角值；连续第二虚手 → 终局数子。"""
    if m == -1 and eng.pass_ends_game(s):
        return eng.score_diff(s)
    s1 = eng.play(s, m)
    if s1 is None:
        return None
    i = s2i.get(int(s1))
    if i is None:
        i = s2i.get(int(eng.canon(s1)))
    assert i is not None, f"后继状态不在真值表: {s1}"
    return int(values[i])

def main():
    eng = BoardFast(SIZE)
    g = pickle.load(open(os.path.join(ENUM, "graph3.pkl"), "rb"))
    states = [int(x) for x in g[0]]
    values = np.load(os.path.join(ENUM, "values_3x3.npy"))
    s2i = {s: i for i, s in enumerate(states)}

    pool = []
    for i, s in enumerate(states):
        bm, wm, player, ko, pp = eng.unpack(s)
        if ko >= 0 or pp:
            continue  # v0.1 受测子集
        v = int(values[i])
        moves = eng.legal_moves(s)
        deltas = {}
        for m in moves:
            cv = child_value(eng, s2i, values, s, m)
            if cv is None:
                continue
            deltas[m] = (v - cv) if player == BLACK else (cv - v)
        n_opt = sum(1 for d in deltas.values() if d == 0)
        abs_v = abs(v)
        layer = ("extreme" if abs_v == 9 else "mid" if 3 <= abs_v <= 6 else "fine")
        pool.append({"i": i, "state": s, "player": "B" if player == BLACK else "W",
                     "v": v, "layer": layer, "n_legal": len(deltas), "n_opt": n_opt,
                     "deltas": {str(m): d for m, d in deltas.items()}})

    rng = random.Random(SEED)
    by = {"extreme": [], "mid": [], "fine": []}
    for e in pool:
        by[e["layer"]].append(e)
    picked = []
    for k in ("extreme", "mid", "fine"):
        rng.shuffle(by[k])
        picked += by[k][:QUOTA[k]]
    rest = [e for k in by for e in by[k] if e not in picked[:]]  # 注意 O(n²) 小池可接受
    rest = [e for k in ("extreme", "mid", "fine") for e in by[k][QUOTA[k]:]]
    rng.shuffle(rest)
    picked += rest[:QUOTA["any"]]
    rng.shuffle(picked)

    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    with open(os.path.join(HERE, "out", "instances.jsonl"), "w", encoding="utf-8") as f:
        for n, e in enumerate(picked):
            f.write(json.dumps({
                "iid": n, "state_index": e["i"], "packed": e["state"],
                "to_move": e["player"], "v_star": e["v"], "layer": e["layer"],
                "n_legal": e["n_legal"], "n_opt": e["n_opt"],
                "board_ascii": render_ascii(eng, e["state"]),
                "deltas": e["deltas"],
            }, ensure_ascii=False) + "\n")
    from collections import Counter
    print("受测子集规模:", len(pool), "/", len(states))
    print("抽样分布:", Counter(e["layer"] for e in picked))
    print("执黑/执白:", Counter(e["player"] for e in picked))
    print("唯一最优着的局面占比: %.3f" % (sum(e["n_opt"] == 1 for e in picked) / len(picked)))
    print("→ out/instances.jsonl (500 条)")

if __name__ == "__main__":
    main()
