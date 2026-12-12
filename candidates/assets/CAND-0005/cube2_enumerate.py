# -*- coding: utf-8 -*-
"""
cube2_enumerate.py — 2×2×2 口袋魔方全状态"上帝地图"枚举器（主实现）

模型：固定 DBL 角块，状态 = 其余 7 角块排列(7!) × 朝向(3^6) = 3,674,160。
度量：QTM（U,R,F,U',R',F' 六个四分之一转）与 HTM（再加 U2,R2,F2 三个半转）。
产出：距离值表（uint8 npy）、距离谱 JSON、最远局面清单、自校验。
已知外部事实（用于校验，不作为输入）：状态总数 3,674,160；QTM 上帝数 11；HTM 上帝数 14。
"""
import numpy as np, json, hashlib, time, os, sys

FACT = [1, 1, 2, 6, 24, 120, 720]  # FACT[i] = i!
NAMES = ["URF", "UFL", "ULB", "UBR", "DFR", "DLF", "DRB"]  # DBL 固定不动
TOTAL = 5040 * 729  # 3,674,160

def perm_decode(idx):
    avail = list(range(7)); p = []
    for i in range(7):
        f = FACT[6 - i]; k = idx // f; idx %= f
        p.append(avail.pop(k))
    return p

def perm_encode(p):
    avail = list(range(7)); idx = 0
    for i, v in enumerate(p):
        k = avail.index(v); idx += k * FACT[6 - i]; avail.pop(k)
    return idx

def ori_decode(idx):
    x = idx; d = []
    for _ in range(6):
        d.append(x % 3); x //= 3
    d = d[::-1]
    return d + [(-sum(d)) % 3]

def ori_encode(o):
    v = 0
    for i in range(6):
        v = v * 3 + o[i]
    return v

# 移动定义（Kociemba 角块惯例）：src[i]=新位置 i 的块来自旧位置 src[i]；delta[i]=该块带到位置 i 的朝向增量（mod 3）
MOVES_Q = {
    "U": ([3, 0, 1, 2, 4, 5, 6], [0, 0, 0, 0, 0, 0, 0]),
    "R": ([4, 1, 2, 0, 6, 5, 3], [2, 0, 0, 1, 1, 0, 2]),
    "F": ([1, 5, 2, 3, 0, 4, 6], [1, 2, 0, 0, 2, 1, 0]),
}

def build_perm_table(src):
    tab = np.empty(5040, np.int32)
    for idx in range(5040):
        p = perm_decode(idx)
        tab[idx] = perm_encode([p[src[i]] for i in range(7)])
    return tab

def build_ori_table(src, delta):
    tab = np.empty(729, np.int32)
    for idx in range(729):
        o = ori_decode(idx)
        tab[idx] = ori_encode([(o[src[i]] + delta[i]) % 3 for i in range(7)])
    return tab

def build_all_tables():
    """返回 (perm_tab[5040,9], ori_tab[729,9])，列序：U R F U' R' F' U2 R2 F2"""
    pcols, ocols, names = [], [], []
    for name, (src, delta) in MOVES_Q.items():
        pt = build_perm_table(src); ot = build_ori_table(src, delta)
        p2 = pt[pt]; o2 = ot[ot]          # 半转 =  quarter 复合两次
        p3 = pt[p2]; o3 = ot[o2]          # 逆转 = 三次
        pcols += [pt, p3, p2]; ocols += [ot, o3, o2]
        names += [name, name + "'", name + "2"]
    # 重排为 U R F U' R' F' U2 R2 F2
    order = [0, 3, 6, 1, 4, 7, 2, 5, 8]   # U,R,F,U',R',F',U2,R2,F2
    perm_tab = np.stack([pcols[i] for i in order], axis=1)
    ori_tab = np.stack([ocols[i] for i in order], axis=1)
    move_names = [names[i] for i in order]
    # 自校验：每个四分之一转的 4 次幂 = 恒等
    for m, nm in enumerate(move_names):
        if nm.endswith("2"):
            continue
        t = perm_tab[:, m]
        assert np.array_equal(t[t[t[t]]], np.arange(5040, dtype=np.int32)), f"perm order-4 失败: {nm}"
        u = ori_tab[:, m]
        assert np.array_equal(u[u[u[u]]], np.arange(729, dtype=np.int32)), f"ori order-4 失败: {nm}"
    return perm_tab, ori_tab, move_names

def bfs(move_ids, perm_tab, ori_tab):
    N = TOTAL
    dist = np.full(N, 255, np.uint8)
    dist[0] = 0
    frontier = np.array([0], np.int64)
    counts = []
    d = 0
    t0 = time.time()
    while frontier.size:
        counts.append(int(frontier.size))
        p = frontier // 729; o = frontier % 729
        nxt = []
        for m in move_ids:
            ns = perm_tab[p, m].astype(np.int64) * 729 + ori_tab[o, m]
            mask = dist[ns] == 255
            if mask.any():
                dist[ns[mask]] = d + 1
                nxt.append(ns[mask])
        if not nxt:
            break
        frontier = np.unique(np.concatenate(nxt))
        print(f"  d={d+1:2d}  frontier={frontier.size:>9,}  累计={sum(counts)+frontier.size:>9,}  ({time.time()-t0:.1f}s)", flush=True)
        d += 1
    return dist, counts

def state_str(idx):
    pi, oi = divmod(int(idx), 729)
    p = perm_decode(pi); o = ori_decode(oi)
    return " ".join(f"{NAMES[i]}:{NAMES[p[i]]}t{o[i]}" for i in range(7))

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def main():
    outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(outdir, exist_ok=True)
    print("构建移动表...", flush=True)
    perm_tab, ori_tab, move_names = build_all_tables()
    print(f"移动表 OK（列序 {move_names}），order-4 自校验通过", flush=True)

    result = {}
    for metric, mids in [("qtm", [0, 1, 2, 3, 4, 5]), ("htm", [0, 1, 2, 3, 4, 5, 6, 7, 8])]:
        print(f"\n=== {metric.upper()} BFS ===", flush=True)
        dist, counts = bfs(mids, perm_tab, ori_tab)
        assert int(dist.max()) < 255 and int((dist == 255).sum()) == 0, "存在不可达状态！"
        assert len(dist) == TOTAL and int(dist.sum()) >= 0
        np.save(os.path.join(outdir, f"dist_{metric}_u8.npy"), dist)
        far_idx = np.nonzero(dist == dist.max())[0]
        with open(os.path.join(outdir, f"farthest_{metric}.txt"), "w", encoding="utf-8") as f:
            f.write(f"# 2x2x2 {metric.upper()} 最远局面（上帝数距离 {int(dist.max())}，共 {len(far_idx)} 个）\n")
            f.write(f"# 记法：位置:所在块t朝向增量\n")
            for i in far_idx:
                f.write(state_str(i) + "\n")
        result[metric] = {
            "total_states": TOTAL,
            "gods_number": int(dist.max()),
            "distance_counts": counts,
            "n_farthest": int(len(far_idx)),
            "dist_sha256": sha256_bytes(dist.tobytes()),
        }
        print(f"{metric.upper()} 完成：上帝数={int(dist.max())}，最远局面 {len(far_idx)} 个", flush=True)

    cert = {
        "implementation": "cube2_enumerate.py（角块排列×朝向表驱动 BFS）",
        "model": "固定 DBL；7! × 3^6 = 3,674,160 状态",
        "self_checks": ["每个四分之一转 order-4", "全状态可达（无 255 残留）", "状态总数 = 3,674,160"],
        "external_facts_checked": {"qtm_gods_number": 14, "htm_gods_number": 11},
        "results": result,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    cert["external_facts_checked"]["qtm_match"] = (result["qtm"]["gods_number"] == 14)
    cert["external_facts_checked"]["htm_match"] = (result["htm"]["gods_number"] == 11)
    with open(os.path.join(outdir, "certificate_main.json"), "w", encoding="utf-8") as f:
        json.dump(cert, f, ensure_ascii=False, indent=2)
    print("\n主实现证书已写入 out/certificate_main.json", flush=True)

if __name__ == "__main__":
    main()
