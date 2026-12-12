# -*- coding: utf-8 -*-
"""
prepare_v2.py — EXP-001 实例集 v2：区分度修复（D4，2026-12-12）

v1 缺陷：按 |v*| 分层但不控随机命中率——extreme 层（|v*|=9）随机基线
P_optimal=0.708，全套 500 题随机基线 0.358，高于 DeepSeek-chat 实测 0.240，
题目落在地板区，v1 的 L2 读数隔离（不得入报告）。

v2 修复：逐实例区分度过滤 p_rand = n_opt / n_legal ≤ 1/3
（随机落子在该题的正确率上限），在过滤后的池内按层分层抽样。
其余协议不变：ko=-1 且 prev_pass=False 受测子集、deltas 答案缓存、
ASCII 棋盘格式与 v1 一致（提示词模板可复用）。

产出：out/instances_v2.jsonl + 打印区分度审计（v1 vs v2）。
"""
import pickle, numpy as np, json, os, sys, random, hashlib
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ENUM = os.path.join(HERE, "..", "05_四乘四枚举器")
sys.path.insert(0, ENUM)
from go4fast import BoardFast, BLACK, WHITE

SIZE = 3
SEED = 43                 # 与 v1 (42) 不同，避免样本重叠偏差
P_RAND_MAX = 1 / 3        # 区分度阈值：随机落子命中率上限
TARGET_N = 500

# ---- 与 prepare.py 相同的局面构造（保持协议一致） ----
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

def build_pool():
    eng = BoardFast(SIZE)
    g = pickle.load(open(os.path.join(ENUM, "graph3.pkl"), "rb"))
    states = [int(x) for x in g[0]]
    values = np.load(os.path.join(ENUM, "values_3x3.npy"))
    s2i = {s: i for i, s in enumerate(states)}
    pool = []
    for i, s in enumerate(states):
        bm, wm, player, ko, pp = eng.unpack(s)
        if ko >= 0 or pp:
            continue
        v = int(values[i])
        deltas = {}
        for m in eng.legal_moves(s):
            cv = child_value(eng, s2i, values, s, m)
            if cv is None:
                continue
            deltas[m] = (v - cv) if player == BLACK else (cv - v)
        n_opt = sum(1 for d in deltas.values() if d == 0)
        if not deltas or n_opt == 0:
            continue
        n_legal = len(deltas)
        p_rand = n_opt / n_legal
        abs_v = abs(v)
        layer = ("extreme" if abs_v == 9 else "mid" if 3 <= abs_v <= 6 else "fine")
        pool.append({"i": i, "state": s, "player": "B" if player == BLACK else "W",
                     "v": v, "layer": layer, "n_legal": n_legal, "n_opt": n_opt,
                     "p_rand": round(p_rand, 4),
                     "deltas": {str(m): d for m, d in deltas.items()}})
    return eng, pool

def main():
    eng, pool = build_pool()
    filtered = [e for e in pool if e["p_rand"] <= P_RAND_MAX + 1e-9]
    print(f"受测子集: {len(pool)}；区分度过滤(p_rand≤{P_RAND_MAX:.2f})后: {len(filtered)}")
    print("过滤后层分布:", Counter(e["layer"] for e in filtered))
    if not filtered:
        sys.exit("过滤后为空——阈值过严，放松 P_RAND_MAX")

    rng = random.Random(SEED)
    by = {"extreme": [], "mid": [], "fine": []}
    for e in filtered:
        by[e["layer"]].append(e)
    # 固定层配额保持三层信号可比（v1 是 192/154/154）；
    # 某层不足则全取，余额让给 extreme（过滤后它最充裕）
    quota = {"extreme": 200, "mid": 150, "fine": 150}
    picked = []
    for k in ("extreme", "mid", "fine"):
        rng.shuffle(by[k])
        take = min(quota[k], len(by[k]))
        picked += by[k][:take]
    if len(picked) < TARGET_N:
        chosen = {e["i"] for e in picked}
        rest = [e for e in filtered if e["i"] not in chosen]
        rng.shuffle(rest)
        picked += rest[: TARGET_N - len(picked)]
    rng.shuffle(picked)

    outp = os.path.join(HERE, "out", "instances_v2.jsonl")
    with open(outp, "w", encoding="utf-8") as f:
        for n, e in enumerate(picked):
            f.write(json.dumps({
                "iid": n, "state_index": e["i"], "packed": e["state"],
                "to_move": e["player"], "v_star": e["v"], "layer": e["layer"],
                "n_legal": e["n_legal"], "n_opt": e["n_opt"], "p_rand": e["p_rand"],
                "board_ascii": render_ascii(eng, e["state"]),
                "deltas": e["deltas"],
            }, ensure_ascii=False) + "\n")
    sha = hashlib.sha256(open(outp, "rb").read()).hexdigest()

    # 区分度审计：v1 vs v2 的期望随机基线
    v1 = [json.loads(l) for l in open(os.path.join(HERE, "out", "instances.jsonl"), encoding="utf-8")]
    def exp_random(ds):
        return sum(d["n_opt"] / d["n_legal"] for d in ds) / len(ds)
    print(f"\n== 区分度审计 ==")
    print(f"v1: n={len(v1)}  期望随机基线 P_optimal = {exp_random(v1):.3f}")
    print(f"v2: n={len(picked)}  期望随机基线 P_optimal = {exp_random(picked):.3f}")
    print("v2 层分布:", Counter(e["layer"] for e in picked))
    print("v2 执黑/执白:", Counter(e["player"] for e in picked))
    print("v2 唯一最优着占比: %.3f" % (sum(e["n_opt"] == 1 for e in picked) / len(picked)))
    print(f"sha256: {sha}")
    print(f"→ {outp}")

if __name__ == "__main__":
    main()
