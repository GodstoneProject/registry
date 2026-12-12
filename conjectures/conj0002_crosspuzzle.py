# -*- coding: utf-8 -*-
"""conj0002_crosspuzzle.py — CONJ-0002 跨谜题检验（v0.1）

数据源（全部已发表/自产，逐表可核）：
  2×2×2 HTM   本项目自产全表（dist_htm_u8.npy，双实现证书）
  3×3×3 HTM   cube20.org（d=0–15 精确，16–20 官方估计；μ 按官方 μ=17.885 引用）
  Clock       cube20.org/clock（2025-03-04 发布，OEIS A256586，Abelian 谜题）
  Pyraminx    Wikipedia / Jaap Scherphuis 表（不计 tips，8 动）
  Skewb       rubikssolver.app 复算表（与 Jaap 表一致，8 动）
  Pyramorphix rubikssolver.app（9 动，同 2×2 生成元结构）

指标：
  μ/g   归一化平均距离（CONJ-0002a：→1？）
  g/L   上帝数 / 严格非回溯计数下界（CONJ-0002b：→1？）
        L = min{ d : 1 + Σ_{k=1..d} b1·b2^(k-1) ≥ N }
        b1 = 一步位置数（=分布表 d=1 行，内置一致性检查）
        b2 = 非同轴续接数（2×2/Pyramorphix:6, Pyraminx/Skewb:6, 3×3:15,
             Clock: 319 = 330−11 同轮同钉合并；Clock 另报交换律收紧版 L*）
"""
from fractions import Fraction as F
import numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))

PUZZLES = {}

# --- 2×2×2（自产） ---
dist = np.load(os.path.join(HERE, "out", "dist_htm_u8.npy"))
counts2 = [int((dist == d).sum()) for d in range(int(dist.max()) + 1)]
PUZZLES["2×2×2 (HTM, 自产)"] = dict(counts=counts2, b1=9, b2=6,
    src="本项目 dist_htm_u8.npy（SHA-256 入证书）")

# --- Pyramorphix（Jaap 表 / rubikssolver 复算） ---
PUZZLES["Pyramorphix"] = dict(
    counts=[1, 9, 54, 321, 1835, 9716, 39536, 68424, 16120, 64],
    b1=9, b2=6, src="rubikssolver.app 复算表（=Jaap 表）")

# --- Pyraminx（不计 tips） ---
PUZZLES["Pyraminx (no tips)"] = dict(
    counts=[1, 8, 48, 288, 1728, 9896, 51808, 220111, 480467,
            166276, 2457, 32],
    b1=8, b2=6, src="Wikipedia / Jaap 表")

# --- Skewb ---
PUZZLES["Skewb"] = dict(
    counts=[1, 8, 48, 288, 1728, 10248, 59304, 315198, 1225483,
            1455856, 81028, 90],
    b1=8, b2=6, src="rubikssolver.app 复算表（=Jaap 表）")

# --- Clock（Abelian） ---
PUZZLES["Clock (Abelian)"] = dict(
    counts=[1, 330, 51651, 4947912, 317141342, 14054473232,
            428862722294, 8621633953202, 101600180118726,
            528107928328516, 613251601892918, 31893880879492, 39248],
    b1=330, b2=319, src="cube20.org/clock 2025（OEIS A256586）",
    abelian=True)

# --- Square-1（FTM，分支塌缩型） ---
# Shuang Chen 2017-12（speedsolving 发布，对称约化 + 722GB 磁盘 BFS）；
# 2026-01 UMichSpeedCubist 在同一帖报告 d=0..15 独立复算一致（VERIFIED 层）。
# 注意：b2=14 是"非同轴续接"的朴素假设，但 Square-1 的合法移动数随形状
# 剧烈变化（大量形状仅 "/" 合法），实测 d=2 分支比 69/15=4.6 ≪ 14——
# 朴素计数下界 L 对此谜题系统性失效，这正是它的诊断价值。
SQ1 = [1, 15, 69, 212, 1141, 3933, 14029, 44188, 138952, 446720,
       1316172, 4175446, 12147472, 37884628, 109466234, 332879292,
       956379612, 2830921668, 8002926230, 22662798296, 61124357782,
       160994777902, 396626886108, 927646447818, 1889794966390,
       3128948769310, 3301932153566, 1766634454944, 281534253876,
       8469254908, 8987110, 376]
PUZZLES["Square-1 (FTM)"] = dict(
    counts=SQ1, b1=15, b2=14,
    src="Shuang Chen 2017 speedsolving 帖（2026-01 独立复算 d≤15 一致）",
    branching_collapse=True)

# --- 3×3×3（官方表；d≥16 为估计，μ 引官方值） ---
PUZZLES["3×3×3 (HTM)"] = dict(
    counts=None,  # 不全用表
    g=20, mu=F(17885, 1000), N=None, L=17,
    src="cube20.org（μ=17.885 官方；L 由 18·15^(k−1) 计数）")

def counting_L(b1, b2, N):
    tot, k, term = 1, 0, 1
    while tot < N:
        k += 1
        term = b1 if k == 1 else term * b2
        tot += term
        if k > 200:
            raise RuntimeError
    return k

def clock_abelian_L(N):
    """交换律收紧版：轮 u/d 的转动可排序交换，结果数 ≤ Σ_{i+j≤d} C(165,i)C(165,j)
    （每轮 15 钉组合 × 11 量 = 165 种单轮单步，无序选取）"""
    from math import comb
    for d in range(1, 30):
        tot = sum(comb(165, i) * comb(165, j)
                  for i in range(d + 1) for j in range(d + 1 - i))
        if tot >= N:
            return d
    return None

rows = []
for name, p in PUZZLES.items():
    if p["counts"] is not None:
        cs = p["counts"]
        N = sum(cs); g = len(cs) - 1
        assert cs[1] == p["b1"], f"{name}: d=1 行 {cs[1]} ≠ b1 {p['b1']}"
        mu = F(sum(d * c for d, c in enumerate(cs)), N)
        L = counting_L(p["b1"], p["b2"], N)
        last = cs[-1]
    else:
        g, mu, L, N, last = p["g"], p["mu"], p["L"], None, None
    row = dict(puzzle=name, g=g, N=N,
               mu=float(mu), mu_exact=str(mu),
               mu_over_g=float(mu / g), L=L, g_over_L=float(F(g) / L),
               farthest_share=(float(F(last) / N) if N else None),
               src=p["src"])
    if p.get("abelian"):
        Ls = clock_abelian_L(N)
        row["L_abelian"] = Ls
        row["g_over_L_abelian"] = float(F(g) / Ls)
    if p.get("branching_collapse"):
        # 实测早期有效分支比（诊断分支塌缩）
        cs = p["counts"]
        row["b_eff_k2"] = float(F(cs[2], cs[1]))
        row["b_eff_k3"] = float(F(cs[3], cs[2]))
        row["b_eff_peak"] = max(float(F(cs[k], cs[k-1]))
                                for k in range(2, len(cs)))
    rows.append(row)

rows.sort(key=lambda r: r["g"])
print(f"{'谜题':<22}{'g':>3}{'μ':>9}{'μ/g':>8}{'L':>4}{'g/L':>8}  备注")
for r in rows:
    note = ""
    if "L_abelian" in r:
        note = f"交换律收紧 L*={r['L_abelian']} → g/L*={r['g_over_L_abelian']:.3f}"
    print(f"{r['puzzle']:<22}{r['g']:>3}{r['mu']:>9.4f}{r['mu_over_g']:>8.4f}"
          f"{r['L']:>4}{r['g_over_L']:>8.4f}  {note}")

out = os.path.join(HERE, "out", "conj0002_crosspuzzle.json")
json.dump(rows, open(out, "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\nsaved", out)
