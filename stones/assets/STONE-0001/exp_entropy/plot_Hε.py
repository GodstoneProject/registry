# -*- coding: utf-8 -*-
"""plot_Hε.py — 上帝熵率 H(ε) 首测图：3×3 三口径 + 4×4（有则并入）"""
import csv, glob, math, os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False

HERE = os.path.dirname(os.path.abspath(__file__))


def load(tag):
    p = os.path.join(HERE, f"Hε_{tag}.csv")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    return ([float(r["eps"]) for r in rows],
            [float(r["log2_G"]) for r in rows],
            rows)


fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.6))

# ── 左：3×3 三口径 ─────────────────────────────
ax = axes[0]
for tag, style, label in [
    ("3x3_rootdfs", dict(color="#c0392b", lw=2.2, marker="o", ms=4),
     "rootdfs（发布口径·godmap 同制）"),
    ("3x3_peel", dict(color="#2980b9", lw=1.4, marker="s", ms=3, ls="--"),
     "peel（剥离 DP 对照）"),
    ("3x3_fixed", dict(color="#27ae60", lw=1.6, marker="^", ms=4, ls=":"),
     "fixed（固定剪枝·单调下界）"),
]:
    d = load(tag)
    if d:
        ax.plot(d[0], d[1], **style, label=label)
ax.axhline(76.697, color="#7f8c8d", lw=1, ls="-.", alpha=0.8)
ax.text(9.1, 76.697, "godmap 结局保持 76.70 bit（ε=0 复现闸）", va="center",
        fontsize=8, color="#7f8c8d")
ax.annotate("非单调点\n154.04→138.16", xy=(9, 138.16), xytext=(6.2, 155),
            fontsize=8, color="#c0392b",
            arrowprops=dict(arrowstyle="->", color="#c0392b", lw=0.8))
ax.set_xlabel("ε（目，逐边损失上限）"); ax.set_ylabel("H(ε) = log2|G_ε|（bit）")
ax.set_title("3×3（非规范图，49,426 状态）")
ax.legend(fontsize=8, loc="upper left"); ax.grid(alpha=0.25)

# ── 右：4×4 退化说明 + 每局面代理 ──────────────
ax = axes[1]
ax.text(0.5, 0.72, "4×4：带主导退化", ha="center", fontsize=13,
        color="#8e44ad", weight="bold", transform=ax.transAxes)
ax.text(0.5, 0.55,
        "根局面和棋带 1..16（循环=和）\n"
        "一手之后子状态即入劫带，单边值表无法定序\n"
        "ε=0 可达集 = {根}，H(ε) 边际语义退化\n"
        "（值表经 k=0 逆向求解 99.30% 对表一致，\n"
        "不一致 0.70% = 带状态；详见首测报告 §4）",
        ha="center", va="center", fontsize=9, color="#555", transform=ax.transAxes)
ax2 = ax.twinx()
d3 = load("3x3_rootdfs")
if d3:
    ax2.plot(d3[0], [float(r["proxy_mean_all"]) for r in d3[2]],
             color="#e67e22", lw=1.4, ls="--", marker=".", ms=4,
             label="n_ε 全图均值（3×3，右轴）")
ax.set_xlabel("ε（目）"); ax.set_ylabel("H(ε)（bit）")
ax2.set_ylabel("n_ε（每局面 ε-着法数）", color="#e67e22")
ax.set_title("4×4（规范图，12.4M 状态）与每局面代理")
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, fontsize=8, loc="upper left"); ax.grid(alpha=0.25)

fig.suptitle("上帝熵率 H(ε) 首测（规范 v0.2，2026-12-14）", fontsize=13)
fig.tight_layout()
out = os.path.join(HERE, "fig_Hε.png")
fig.savefig(out, dpi=160)
print("saved", out)
