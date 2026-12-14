# -*- coding: utf-8 -*-
"""EXP-PH-001 下载清单生成器
生成 Pythia（deduped）checkpoint 下载清单：sizes × sparse steps。
用法：
  python download_manifest.py                # 打印清单（默认 v1 范围）
  python download_manifest.py --sizes 70m 160m --full
输出：manifest.json（尺寸/步数/HF 路径/稀疏理由），供 spectral_scan.py 消费。
"""
import json, argparse, os

SIZES = ["70m", "160m", "410m", "1b", "1.4b", "2.8b", "6.9b", "12b"]

# Pythia 标准 checkpoint 命名：step0..step512（2 的幂）+ step1000..step143000（千步）
def all_steps():
    s = [0] + [2**i for i in range(10)]          # 0,1,2,...,512
    s += list(range(1000, 144000, 1000))          # 1000..143000
    return sorted(set(s))

def sparse_steps():
    """v1 稀疏子集：对数段全留 + 线性段每 8000 步一档 + 终点。"""
    s = [0] + [2**i for i in range(10)]
    s += list(range(8000, 144000, 8000))
    return sorted(set(s))

def gapfill_steps():
    """v1.1：v1 稀疏子集 + (512,8000) 窗口补采（E3 窗口事件升级判据，
    2026-12-14 EXP-PH-001 v0.2 报告 §5-1）。"""
    s = sparse_steps()
    s += list(range(1000, 8000, 1000))
    return sorted(set(s))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", nargs="+", default=["70m", "160m"])
    ap.add_argument("--full", action="store_true", help="全量 154 步而非稀疏子集")
    ap.add_argument("--gapfill", action="store_true",
                    help="v1.1：稀疏子集 + (512,8000) 窗口补采")
    args = ap.parse_args()
    steps = all_steps() if args.full else (
        gapfill_steps() if args.gapfill else sparse_steps())
    entries = []
    for sz in args.sizes:
        assert sz in SIZES, f"未知尺寸 {sz}"
        repo = f"EleutherAI/pythia-{sz}-deduped"
        for st in steps:
            entries.append({
                "size": sz, "step": st, "repo": repo,
                "revision": f"step{st}",
                "files": ["config.json", "model.safetensors"],
            })
    out = {
        "protocol": "EXP-PH-001 v0.1" if not args.gapfill else "EXP-PH-001 v0.2",
        "mode": ("full" if args.full else
                 ("sparse-v1.1-gapfill" if args.gapfill else "sparse-v1")),
        "n_models": len(args.sizes), "n_steps_per_model": len(steps),
        "entries": entries,
    }
    path = os.path.join(os.path.dirname(__file__), "manifest.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"manifest.json written: {len(entries)} checkpoints "
          f"({len(args.sizes)} sizes × {len(steps)} steps)")

if __name__ == "__main__":
    main()
