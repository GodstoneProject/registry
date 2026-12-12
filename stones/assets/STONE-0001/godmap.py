"""godmap.py — 最优谱空间（上帝地图）提取与可视化

定义：在公平贴目 k*（3×3 为 9，和棋点）下，一条出边是"最优的"当且仅当
它的价值（对轮走方）等于该状态的可达最优值。从根出发沿最优边可达的
子图 = 全部最优棋谱（G* 在该规则下的具象）。

产物：
    --stats   只打印规模统计（用于决定可视化策略）
    --draw    输出 PNG 上帝地图
"""

import argparse
from collections import deque

from go4 import Board, BLACK
from enumerate import solve, WIN, LOSS, DRAW


def extract_optimal_dag(eng, komi):
    """返回 (opt_states, opt_edges, outcome, states)
    opt_states: 最优子图状态 id 集（含根）
    opt_edges: list[(i, move, j)]，j 为状态 id 或 ('T', diff)
    """
    root_outcome, outcome, states, succ = solve(eng, komi)

    def edge_val(i, t):
        if isinstance(t, tuple):
            diff = t[1]
            bres = WIN if diff > komi else (LOSS if diff < komi else DRAW)
            return bres if states[i][1] == BLACK else -bres
        return -outcome[t]

    opt_states, opt_edges = {0}, []
    q = deque([0])
    while q:
        i = q.popleft()
        o = outcome[i]
        for m, t in succ[i]:
            if edge_val(i, t) != o:
                continue  # 非最优边不进上帝地图
            opt_edges.append((i, m, t))
            if isinstance(t, int) and t not in opt_states:
                opt_states.add(t)
                q.append(t)
    return opt_states, opt_edges, outcome, states


def count_games(opt_edges, n_states):
    """数最优棋谱总数（路径数，迭代式 DP）。
    若最优子图含环（劫），环路单独报告：返回 (路径数, 参与节点数, 环边数)，
    环边不计入路径（环上展开的路径无穷多，语义上对应"循环和棋"）。"""
    out = {}
    for i, m, t in opt_edges:
        out.setdefault(i, []).append(t)

    WHITE_, GRAY, BLACK_ = 0, 1, 2
    color = {}
    memo = {}
    loop_edges = 0
    # 迭代 DFS（后序）
    stack = [(0, False)]
    while stack:
        node, expanded = stack.pop()
        if not expanded:
            if color.get(node) == BLACK_:
                continue
            color[node] = GRAY
            stack.append((node, True))
            for t in out.get(node, []):
                if isinstance(t, tuple):
                    continue
                c = color.get(t, WHITE_)
                if c == WHITE_:
                    stack.append((t, False))
                elif c == GRAY:
                    loop_edges += 1  # 回边 = 环
        else:
            color[node] = BLACK_
            total = 0
            for t in out.get(node, []):
                if isinstance(t, tuple):
                    total += 1
                elif t in memo:
                    total += memo[t]
                # 环边不计入（无穷展开）
            memo[node] = total
    return memo.get(0, 0), len(memo), loop_edges


def stats(eng, komi):
    opt_states, opt_edges, outcome, states = extract_optimal_dag(eng, komi)
    n_games, _n_nodes, n_loops = count_games(opt_edges, len(states))
    n_term = sum(1 for _i, _m, t in opt_edges if isinstance(t, tuple))
    print(f"komi={komi}（公平和棋点）")
    print(f"  全图状态: {len(states)}")
    print(f"  最优子图状态: {len(opt_states)}（占比 {len(opt_states)/len(states):.1%}）")
    print(f"  最优边: {len(opt_edges)}（其中终局边 {n_term}，环边 {n_loops}）")
    print(f"  最优棋谱总数（G* 的体积）: {n_games}")
    return opt_states, opt_edges, outcome, states


def draw(eng, komi, out_png):
    """分层布局画上帝地图：x=着数深度，y=层内序（barycenter 迭代去交叉）。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.collections import LineCollection

    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    opt_states, opt_edges, outcome, states = extract_optimal_dag(eng, komi)

    # BFS 最浅深度
    out_adj = {}
    pred = {}
    for i, m, t in opt_edges:
        if isinstance(t, int):
            out_adj.setdefault(i, []).append(t)
            pred.setdefault(t, []).append(i)
    depth = {0: 0}
    q = deque([0])
    while q:
        i = q.popleft()
        for t in out_adj.get(i, []):
            if t not in depth:
                depth[t] = depth[i] + 1
                q.append(t)
    maxd = max(depth.values())

    # 层内初始序 + barycenter 迭代
    layers = {}
    for i, d in depth.items():
        layers.setdefault(d, []).append(i)
    y = {}
    for d, ids in layers.items():
        for k, i in enumerate(ids):
            y[i] = k
    for _ in range(4):
        for d in sorted(layers):
            ids = layers[d]
            ids.sort(key=lambda i: (np.mean([y[p] for p in pred.get(i, [])]) if pred.get(i) else y[i]))
            for k, i in enumerate(ids):
                y[i] = k
        for d in sorted(layers, reverse=True):
            ids = layers[d]
            ids.sort(key=lambda i: (np.mean([y[s] for s in out_adj.get(i, [])]) if out_adj.get(i) else y[i]))
            for k, i in enumerate(ids):
                y[i] = k

    # 环边检测（着色法，仅标记不参与布局）
    loop_src = set()
    out_opt = {}
    for i, m, t in opt_edges:
        out_opt.setdefault(i, []).append(t)
    color = {}
    loop_pair = set()

    def dfs_iter(root):
        stack = [(root, iter(out_opt.get(root, [])))]
        color[root] = 1
        while stack:
            node, it = stack[-1]
            advanced = False
            for t in it:
                if isinstance(t, tuple):
                    continue
                c = color.get(t, 0)
                if c == 0:
                    color[t] = 1
                    stack.append((t, iter(out_opt.get(t, []))))
                    advanced = True
                    break
                elif c == 1:
                    loop_pair.add((node, t))
            if not advanced:
                color[node] = 2
                stack.pop()
    dfs_iter(0)
    loop_src = {a for a, _b in loop_pair}

    # 归一化 y 到 [0,1]
    for d, ids in layers.items():
        mx = max(len(ids) - 1, 1)
        for k, i in enumerate(ids):
            y[i] = k / mx

    fig, ax = plt.subplots(figsize=(18, 10), dpi=200)
    ax.set_facecolor("#0d1117")
    fig.patch.set_facecolor("#0d1117")

    # 边：LineCollection
    segs, colors = [], []
    for i, m, t in opt_edges:
        if not isinstance(t, int):
            continue
        segs.append([(depth[i], y[i]), (depth[t], y[t])])
        if (i, t) in loop_pair:
            colors.append((1.0, 0.35, 0.3, 0.35))
        else:
            colors.append((0.55, 0.75, 1.0, 0.05))
    lc = LineCollection(segs, colors=colors, linewidths=0.4)
    ax.add_collection(lc)

    # 节点：按轮走方着色
    xs = np.array([depth[i] for i in opt_states])
    ys = np.array([y[i] for i in opt_states])
    cs = ["#ffffff" if states[i][1] == BLACK else "#ffb347" for i in opt_states]
    ax.scatter(xs, ys, s=1.2, c=cs, linewidths=0, zorder=3)
    if loop_src:
        lx = [depth[i] for i in loop_src]
        ly = [y[i] for i in loop_src]
        ax.scatter(lx, ly, s=8, facecolors="none", edgecolors="#ff5757", linewidths=0.5, zorder=4)

    ax.set_xlim(-0.5, maxd + 0.5)
    ax.set_ylim(-0.02, 1.02)
    ax.set_xlabel("着数深度", color="w")
    ax.set_title(f"上帝地图 · {args_size_str(eng)}路围棋最优棋谱空间（中国规则·简单劫·公平贴目 {komi}）", color="w", fontsize=15)
    ax.tick_params(colors="w")
    for s in ax.spines.values():
        s.set_color("#444")
    ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(out_png, facecolor=fig.get_facecolor())
    print(f"已保存: {out_png}（{len(opt_states)} 节点 / {len(opt_edges)} 边 / 深度 {maxd} / 劫环节点 {len(loop_src)}）")


def args_size_str(eng):
    return f"{eng.size}×{eng.size}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=3)
    ap.add_argument("--komi", type=int, default=9)
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--draw", action="store_true")
    ap.add_argument("--out", default="godmap_3x3.png")
    args = ap.parse_args()
    eng = Board(args.size)
    if args.draw:
        draw(eng, args.komi, args.out)
    else:
        stats(eng, args.komi)
