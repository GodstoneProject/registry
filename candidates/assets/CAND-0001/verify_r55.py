# -*- coding: utf-8 -*-
"""
verify_r55.py — R(5,5) ≥ 43 见证图独立复算（CAND-0001 迷你锚点）

数据源：McKay 组合数据页 r55_42some.g6
  （Exoo 1989 首构；McKay & Radziszowski 扩至 656 个，本文件收 328 个，其余为其补图）
  https://users.cecs.anu.edu.au/~bdm/data/ramsey.html
性质待验：每个图 42 顶点、无 5 团、无 5 独立集 ⟹ R(5,5) > 42，即 R(5,5) ≥ 43。

双实现，算法层面独立：
  A = 密集邻接矩阵 + 全 5 子集代数判定（C(42,5)=850,668 个子集逐一裁决）
  B = 位并行 Bron–Kerbosch（Tomita 着色剪枝）求最大团，对 G 与补图分别验证 ≤ 4
注意：对 G 同时验证"无 5 团"和"无 5 独立集"即一次性覆盖了 G 与其补图双方。
"""
import numpy as np, json, hashlib, time, os, sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
G6FILE = os.path.join(HERE, "r55_42some.g6")

def read_g6_line(s):
    s = s.strip()
    n = ord(s[0]) - 63  # n ≤ 62 分支（本文件 n=42）
    bits = []
    for ch in s[1:]:
        v = ord(ch) - 63
        for k in range(5, -1, -1):
            bits.append((v >> k) & 1)
    A = np.zeros((n, n), dtype=bool)
    p = 0
    for j in range(1, n):
        for i in range(j):
            if bits[p]:
                A[i, j] = A[j, i] = True
            p += 1
    return A

# ---------- 实现 A：全 5 子集代数判定 ----------
COMBS = np.array(list(combinations(range(42), 5)))          # (850668, 5)
PAIRS = [(0,1),(0,2),(0,3),(0,4),(1,2),(1,3),(1,4),(2,3),(2,4),(3,4)]

def verify_A(A):
    """返回 (n_clique5, n_indep5)"""
    E = np.ones(len(COMBS), dtype=bool)   # 10 条边全在？
    N = np.ones(len(COMBS), dtype=bool)   # 10 条边全不在？
    for a, b in PAIRS:
        e = A[COMBS[:, a], COMBS[:, b]]
        E &= e
        N &= ~e
    return int(E.sum()), int(N.sum())

# ---------- 实现 B：位并行 Bron–Kerbosch（Tomita 着色界） ----------
def verify_B(A):
    """返回 (ω(G), ω(补))；位集编码，递归+贪心着色上界剪枝"""
    adj = [0]*42
    for i in range(42):
        m = 0
        for j in range(42):
            if A[i, j]:
                m |= 1 << j
        adj[i] = m
    def omega(mask):
        best = 0
        def color_sort(P):
            # 贪心着色，返回 (顶点序列, 色号上界序列)
            verts, bounds = [], []
            U = P; c = 0
            while U:
                c += 1
                avail = U
                while avail:
                    v = (avail & -avail).bit_length() - 1
                    verts.append(v); bounds.append(c)
                    U &= ~(1 << v)
                    avail &= ~(1 << v)
                    avail &= ~adj[v]
            return verts, bounds
        def expand(R, P):
            nonlocal best
            if not P:
                if R > best:
                    best = R
                return
            verts, bounds = color_sort(P)
            for k in range(len(verts) - 1, -1, -1):
                if R + bounds[k] <= best:
                    return
                v = verts[k]
                expand(R | (1 << v) if False else R + 1, P & adj[v])
                P &= ~(1 << v)
        expand(0, mask)
        return best
    full = (1 << 42) - 1
    w_g = omega(full)
    cadj = [full & ~adj[i] & ~(1 << i) for i in range(42)]
    adj_bak = adj[:]
    adj[:] = cadj
    w_c = omega(full)
    adj[:] = adj_bak
    return w_g, w_c

def g6_of_complement(A):
    """补图的 graph6 编码（用于核验"另外 328 个是补图"这一档案声明）"""
    n = 42
    bits = []
    for j in range(1, n):
        for i in range(j):
            bits.append(0 if A[i, j] else 1)
    while len(bits) % 6:
        bits.append(0)
    out = [chr(n + 63)]
    for k in range(0, len(bits), 6):
        v = 0
        for b in bits[k:k+6]:
            v = (v << 1) | b
        out.append(chr(v + 63))
    return "".join(out)

def main():
    t0 = time.time()
    raw = open(G6FILE, "rb").read()
    file_sha = hashlib.sha256(raw).hexdigest()
    lines = [l for l in raw.decode().splitlines() if l.strip()]
    assert len(lines) == 328, f"行数异常：{len(lines)}"

    graphs = [read_g6_line(l) for l in lines]
    edges = [int(A.sum() // 2) for A in graphs]
    degs = sorted(set(tuple(sorted(map(int, A.sum(axis=1)))) for A in graphs))

    print("实现 A（全 5 子集代数判定，C(42,5)=850,668/图）...", flush=True)
    tA0 = time.time()
    resA = [verify_A(A) for A in graphs]
    print(f"  完成，{time.time()-tA0:.1f}s；5 团总数={sum(r[0] for r in resA)}，5 独立集总数={sum(r[1] for r in resA)}", flush=True)
    assert all(r == (0, 0) for r in resA), "实现 A 发现违例！"

    print("实现 B（位并行 Bron–Kerbosch 最大团，G 与补图）...", flush=True)
    tB0 = time.time()
    resB = [verify_B(A) for A in graphs]
    print(f"  完成，{time.time()-tB0:.1f}s；max ω(G)={max(r[0] for r in resB)}，max ω(补)={max(r[1] for r in resB)}", flush=True)
    assert all(r[0] <= 4 and r[1] <= 4 for r in resB), "实现 B 发现违例！"

    # 档案声明核验：328 个图的补图均不在文件内
    g6set = set(l.strip() for l in lines)
    comp_in_file = sum(1 for A in graphs if g6_of_complement(A) in g6set)

    cert = {
        "entry": "CAND-0001 迷你锚点：R(5,5) ≥ 43 见证图独立复算",
        "conclusion": "328 个 42 顶点图全部同时无 5 团、无 5 独立集 ⟹ R(5,5) > 42，即 R(5,5) ≥ 43",
        "source": {
            "file": "r55_42some.g6",
            "url": "https://users.cecs.anu.edu.au/~bdm/data/ramsey.html",
            "file_sha256": file_sha,
            "provenance": "Exoo 1989 首构；McKay & Radziszowski 扩至 656（文件收 328，其余为补图）",
        },
        "verifier_A": {"method": "全 5 子集代数判定（850,668 子集 × 10 边 × 328 图）",
                       "clique5_found": 0, "indep5_found": 0, "seconds": round(time.time()-tA0, 1)},
        "verifier_B": {"method": "位并行 Bron–Kerbosch（Tomita 着色界），G 与补图双跑",
                       "max_omega_G": max(r[0] for r in resB),
                       "max_omega_complement": max(r[1] for r in resB),
                       "seconds": round(time.time()-tB0, 1)},
        "cross_checks": {
            "graph_count": 328,
            "edge_count_range": [min(edges), max(edges)],
            "distinct_degree_sequences": len(degs),
            "complement_also_in_file": comp_in_file,
            "note": "对每图同验'无5团+无5独立集'即同时覆盖其补图，故 328 行实际认证了全部 656 个已知见证",
        },
        "verdict": "PASS（双实现一致；与 Exoo/McKay–Radziszowski 档案声明一致）",
        "wall_seconds": round(time.time() - t0, 1),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    cert_path = os.path.join(HERE, "out", "certificate_r55.json")
    run_path = os.path.join(HERE, "out", f"verify_run_{time.strftime('%Y%m%d_%H%M%S')}.json")
    with open(run_path, "w", encoding="utf-8") as f:
        json.dump(cert, f, ensure_ascii=False, indent=2)
    # D1 修复（2026-12-12）：核验运行写 verify_run_<ts>.json，不覆写原证书；
    # 与原证书比对时剔除易变字段（timestamp/wall_seconds/seconds），不一致即退出码 1。
    if os.path.exists(cert_path):
        VOLATILE = {"timestamp", "wall_seconds", "seconds"}
        def strip(d):
            if isinstance(d, dict):
                return {k: strip(v) for k, v in d.items() if k not in VOLATILE}
            if isinstance(d, list):
                return [strip(x) for x in d]
            return d
        old = strip(json.load(open(cert_path, encoding="utf-8")))
        new = strip(cert)
        if old == new:
            print("与原证书比对（剔除易变字段）：一致 PASS")
        else:
            diff = [k for k in set(old) | set(new) if old.get(k) != new.get(k)]
            print(f"与原证书比对：不一致 FAIL，差异字段 {diff}")
            sys.exit(1)
    else:
        with open(cert_path, "w", encoding="utf-8") as f:
            json.dump(cert, f, ensure_ascii=False, indent=2)
        print("（首次运行：写入原证书）")
    print("\n判定：PASS —— R(5,5) ≥ 43 独立复算成立")
    print(json.dumps({k: cert[k] for k in ("cross_checks", "wall_seconds")}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
