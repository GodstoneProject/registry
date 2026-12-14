# -*- coding: utf-8 -*-
"""EXP-PH-001 谱曲线画图：spectral.csv → fig_spectral.png
左：R_ctr(l,t) 热力（层 × log 训练步）；右：选定层的 R(l,t) 曲线族。
用法：python plot_spectral.py [--size 70m]
"""
import os, argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default=None, help="只画一个尺寸；缺省全画")
    args = ap.parse_args()
    df = pd.read_csv(os.path.join(HERE, "spectral.csv"))
    act = df[df["part"] == "act"].copy()
    sizes = [args.size] if args.size else sorted(act["size"].unique())
    for sz in sizes:
        d = act[act["size"] == sz]
        steps = sorted(d["step"].unique())
        layers = sorted(d["layer"].unique(), key=lambda x: int(x))
        Z = np.full((len(layers), len(steps)), np.nan)
        for i, l in enumerate(layers):
            for j, st in enumerate(steps):
                sel = d[(d["layer"] == l) & (d["step"] == st)]["R_ctr"]
                if len(sel):
                    Z[i, j] = sel.iloc[0]
        fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(13, 4.5))
        im = ax0.imshow(Z, aspect="auto", origin="lower",
                        extent=[0, len(steps)-1, int(layers[0]), int(layers[-1])])
        ax0.set_xticks(range(len(steps)))
        ax0.set_xticklabels([str(s) for s in steps], rotation=90, fontsize=6)
        ax0.set_xlabel("step"); ax0.set_ylabel("layer")
        ax0.set_title(f"Pythia-{sz} effective rank R_ctr (cone-corrected)")
        fig.colorbar(im, ax=ax0, label="R")
        pick = [layers[0], layers[len(layers)//2], layers[-1]]
        for l in pick:
            ys = [d[(d["layer"] == l) & (d["step"] == st)]["R_ctr"].iloc[0]
                  if len(d[(d["layer"] == l) & (d["step"] == st)]) else np.nan
                  for st in steps]
            ax1.plot(range(len(steps)), ys, marker="o", ms=3, label=f"layer {l}")
        ax1.set_xticks(range(len(steps)))
        ax1.set_xticklabels([str(s) for s in steps], rotation=90, fontsize=6)
        ax1.set_xlabel("step"); ax1.set_ylabel("R_ctr"); ax1.legend()
        ax1.set_title("R(l,t) curves")
        fig.tight_layout()
        out = os.path.join(HERE, f"fig_spectral_{sz}.png")
        fig.savefig(out, dpi=150)
        plt.close(fig)
        print("saved", out)

if __name__ == "__main__":
    main()
