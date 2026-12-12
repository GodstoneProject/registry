# -*- coding: utf-8 -*-
"""
cube2_verify_sticker.py — 2×2×2 口袋魔方独立验证实现（贴纸模型）

与主实现完全独立：不用角块排列/朝向编码，改用 24 面贴（facelet）模型；
去重不用查表法，改用 void-key 排序去重。两套代码共享的只有"U/R/F 转动"的物理定义。

贴纸编号（每面从外侧正视，先行后列）：
  U: 0..3   （顶视，上缘朝 B）  u0=UBL u1=UBR u2=UFL u3=URF
  R: 4..7   （右视，左缘朝 F）  r4=URF r5=UBR r6=DFR r7=DRB
  F: 8..11  （正视）           f0=UFL f1=URF f2=DFL f3=DFR
  D: 12..15 （底视，上缘朝 F）  d0=DFL d1=DFR d2=DBL d3=DRB
  L: 16..19 （左视，右缘朝 F）  l0=UBL l1=UFL l2=DBL l3=DLF
  B: 20..23 （后视，左缘朝 R）  b0=UBR b1=UBL b2=DRB b3=DBL

移动以置换表给出：new_state[i] = old_state[perm[i]]。
DBL 角的三个贴纸（14=d2, 18=l2, 23=b3）在 U/R/F 下均不动 —— 自检之一。
"""
import numpy as np, json, hashlib, time, os, sys

VOID24 = np.dtype((np.void, 24))

def rot_face_cw(b):
    """2×2 面顺时针旋转的贴纸置换：new[0]=old[2], new[1]=old[0], new[2]=old[3], new[3]=old[1]"""
    return {b + 0: b + 2, b + 1: b + 0, b + 2: b + 3, b + 3: b + 1}

def make_perm(assign):
    p = list(range(24))
    for dst, src in assign.items():
        p[dst] = src
    return p

# ---- U（顶视顺时针）：顶行循环 F→L→B→R→F（逐位对应） ----
U_assign = rot_face_cw(0)
for i in range(2):
    U_assign[16 + i] = 8 + i    # new L 顶行 = old F 顶行
    U_assign[20 + i] = 16 + i   # new B 顶行 = old L 顶行
    U_assign[4 + i] = 20 + i    # new R 顶行 = old B 顶行
    U_assign[8 + i] = 4 + i     # new F 顶行 = old R 顶行
PERM_U = make_perm(U_assign)

# ---- R（右视顺时针）：U 右列 → B 左列 → D 右列 → F 右列 → U 右列 ----
R_assign = rot_face_cw(4)
R_assign.update({
    20: 3,   # new b0 = old u3
    22: 1,   # new b2 = old u1
    15: 20,  # new d3 = old b0
    13: 22,  # new d1 = old b2
    9: 13,   # new f1 = old d1
    11: 15,  # new f3 = old d3
    1: 9,    # new u1 = old f1
    3: 11,   # new u3 = old f3
})
PERM_R = make_perm(R_assign)

# ---- F（正视顺时针）：U 底行 → R 左列 → D 顶行 → L 右列 → U 底行 ----
F_assign = rot_face_cw(8)
F_assign.update({
    4: 2,    # new r4 = old u2
    6: 3,    # new r6 = old u3
    13: 4,   # new d1 = old r4
    12: 6,   # new d0 = old r6
    17: 12,  # new l1 = old d0
    19: 13,  # new l3 = old d1
    3: 17,   # new u3 = old l1
    2: 19,   # new u2 = old l3
})
PERM_F = make_perm(F_assign)

def compose(p, q):
    """先 q 后 p：r[i] = p[q[i]] 还是 q[p[i]]？约定 new[i]=old[perm[i]]，先 a 后 b 的复合 = [a[b[i]] for i]"""
    return [p[q[i]] for i in range(24)]

def power(p, k):
    r = list(range(24))
    for _ in range(k):
        r = compose(p, r)
    return r

def self_checks():
    ident = list(range(24))
    for name, p in [("U", PERM_U), ("R", PERM_R), ("F", PERM_F)]:
        assert power(p, 4) == ident, f"{name}^4 ≠ 恒等"
        assert len(set(p)) == 24, f"{name} 不是置换"
        for s in (14, 18, 23):
            assert p[s] == s, f"{name} 挪动了 DBL 贴纸 {s}"
    print("贴纸模型自检通过：U/R/F 均为 24-置换、order-4、DBL 三贴纸不动", flush=True)

def bfs_sticker(move_perms, label):
    solved = (np.arange(24) // 4).astype(np.uint8)
    frontier = solved.reshape(1, 24)
    seen = np.ascontiguousarray(frontier).view(VOID24).ravel()
    counts = []
    d = 0
    t0 = time.time()
    while len(frontier):
        counts.append(int(len(frontier)))
        cand = np.concatenate([frontier[:, p] for p in move_perms])
        keys = np.unique(np.ascontiguousarray(cand).view(VOID24).ravel())
        newk = keys[np.isin(keys, seen, assume_unique=True, invert=True)]
        if not len(newk):
            break
        seen = np.concatenate([seen, newk])
        frontier = newk.view(np.uint8).reshape(-1, 24)
        print(f"  d={d+1:2d}  frontier={len(frontier):>9,}  ({time.time()-t0:.1f}s)", flush=True)
        d += 1
    total = int(len(seen))
    print(f"{label} 完成：总状态={total:,}，上帝数={d}", flush=True)
    return counts, d, total, frontier

def facelet_str(row):
    faces = "URFDLB"
    return "".join(faces[v] for v in row)

def main():
    self_checks()
    outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(outdir, exist_ok=True)
    q = {"U": PERM_U, "R": PERM_R, "F": PERM_F}
    prime = {n + "'": power(p, 3) for n, p in q.items()}
    half = {n + "2": power(p, 2) for n, p in q.items()}
    results = {}
    for metric, perms in [
        ("qtm", [q["U"], q["R"], q["F"], prime["U'"], prime["R'"], prime["F'"]]),
        ("htm", [q["U"], q["R"], q["F"], prime["U'"], prime["R'"], prime["F'"], half["U2"], half["R2"], half["F2"]]),
    ]:
        print(f"\n=== 贴纸模型 {metric.upper()} BFS ===", flush=True)
        counts, g, total, last = bfs_sticker(perms, metric.upper())
        assert total == 3674160, f"状态总数异常：{total}"
        with open(os.path.join(outdir, f"farthest_{metric}_stickers.txt"), "w", encoding="utf-8") as f:
            f.write(f"# 贴纸模型 {metric.upper()} 最远局面（d={g}，共 {len(last)} 个），面贴序 URFDLB\n")
            for row in last:
                f.write(facelet_str(row) + "\n")
        results[metric] = {"distance_counts": counts, "gods_number": g, "total_states": total,
                           "n_farthest": int(len(last))}
    cert = {"implementation": "cube2_verify_sticker.py（24 面贴模型 + void-key 去重 BFS）",
            "self_checks": ["U/R/F order-4", "DBL 三贴纸不动", "总状态 = 3,674,160"],
            "results": results,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    cert_path = os.path.join(outdir, "certificate_sticker.json")
    run_path = os.path.join(outdir, f"verify_run_sticker_{time.strftime('%Y%m%d_%H%M%S')}.json")
    with open(run_path, "w", encoding="utf-8") as f:
        json.dump(cert, f, ensure_ascii=False, indent=2)
    # D1 修复（2026-12-12）：核验运行不覆写原证书；比对剔除 timestamp，不一致退出码 1
    if os.path.exists(cert_path):
        old = json.load(open(cert_path, encoding="utf-8"))
        old.pop("timestamp", None); new = dict(cert); new.pop("timestamp", None)
        if old == new:
            print("与原证书比对（剔除 timestamp）：一致 PASS")
        else:
            print("与原证书比对：不一致 FAIL")
            sys.exit(1)
    else:
        with open(cert_path, "w", encoding="utf-8") as f:
            json.dump(cert, f, ensure_ascii=False, indent=2)
        print("（首次运行：写入原证书）")
    print("\n贴纸实现证书流程完成", flush=True)

if __name__ == "__main__":
    main()
