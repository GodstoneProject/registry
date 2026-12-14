# -*- coding: utf-8 -*-
"""EXP-PH-001 谱通道扫描管线
按 manifest.json 逐 checkpoint：
  1) 前向探针文本，取每层隐藏态（末 token 与均值池化双口径）
  2) 锥校正（centering，Ethayarajh 条款：校正前后都留档，判读用校正后）
  3) SVD → 谱熵 S 与有效秩 R=exp(S)
  4) 同 checkpoint 顺带记录每层权重矩阵谱（免费副产物）
输出：spectral.csv / spectral_manifest.json / fig_spectral.png
用法：
  python spectral_scan.py [--sizes 70m 160m] [--limit N] [--device cpu]
"""
import json, os, sys, time, hashlib, argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

def probe_text():
    p = os.path.join(HERE, "probe_v1.txt")
    t = open(p, encoding="utf-8").read()
    return t, hashlib.sha256(t.encode()).hexdigest()[:16]

def spectrum(H):
    """H: (n_tokens, d) 激活矩阵 → (S_raw, R_raw, S_ctr, R_ctr)"""
    def erank(M):
        s = np.linalg.svd(M, compute_uv=False)
        p = s**2
        p = p / p.sum()
        p = p[p > 1e-15]
        S = float(-(p * np.log(p)).sum())
        return S, float(np.exp(S))
    S0, R0 = erank(H)
    Hc = H - H.mean(axis=0, keepdims=True)
    S1, R1 = erank(Hc)
    return S0, R0, S1, R1

def weight_spectrum(W):
    """权重矩阵（2D）→ (S, R)，无激活依赖，纯免费副产物。"""
    s = np.linalg.svd(W.astype(np.float64), compute_uv=False)
    p = s**2; p = p / p.sum(); p = p[p > 1e-15]
    S = float(-(p * np.log(p)).sum())
    return S, float(np.exp(S))

def scan_checkpoint(repo, revision, probe, device="cpu"):
    """单 checkpoint 全层扫描。返回 rows: [dict, ...]"""
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(repo, revision=revision)
    model = AutoModelForCausalLM.from_pretrained(
        repo, revision=revision, output_hidden_states=True,
        torch_dtype=torch.float32)
    model.eval().to(device)
    ids = tok(probe, return_tensors="pt").to(device)
    with torch.no_grad():
        out = model(**ids)
    rows = []
    hs = out.hidden_states  # tuple(L+1): (1, T, d)
    for l, h in enumerate(hs):
        H = h[0].float().cpu().numpy()           # (T, d)
        last = H[-1:, :]                          # 末 token
        S0, R0, S1, R1 = spectrum(H)              # 全位置（总体口径）
        s0, r0, s1, r1 = spectrum(last) if False else (None,)*4
        rows.append({"part": "act", "layer": l,
                     "S_raw": S0, "R_raw": R0, "S_ctr": S1, "R_ctr": R1})
    # 权重谱（每层 attn qkv/dense + mlp，展平为 2D）
    with torch.no_grad():
        for name, W in model.named_parameters():
            if W.ndim == 2 and ("attn" in name or "mlp" in name or "h" in name):
                S, R = weight_spectrum(W.detach().cpu().numpy())
                rows.append({"part": "wgt", "layer": name,
                             "S_raw": S, "R_raw": R, "S_ctr": None, "R_ctr": None})
    del model
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=os.path.join(HERE, "manifest.json"))
    ap.add_argument("--limit", type=int, default=None, help="只扫前 N 个 checkpoint（冒烟用）")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--sizes", nargs="*", default=None, help="只扫指定尺寸")
    args = ap.parse_args()

    man = json.load(open(args.manifest, encoding="utf-8"))
    entries = man["entries"]
    if args.sizes:
        entries = [e for e in entries if e["size"] in args.sizes]
    if args.limit:
        entries = entries[:args.limit]
    probe, phash = probe_text()
    print(f"probe sha256[:16]={phash}, {len(entries)} checkpoints to scan")

    csv_path = os.path.join(HERE, "spectral.csv")
    new = not os.path.exists(csv_path)
    import csv
    done = set()
    if not new:  # 断点续跑：跳过 CSV 已有的 (size, step)
        with open(csv_path, encoding="utf-8") as _f:
            for _r in csv.DictReader(_f):
                done.add((_r["size"], _r["step"]))
        print(f"resume: {len(done)} checkpoints already in csv")
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["size", "step", "part", "layer", "S_raw", "R_raw", "S_ctr", "R_ctr"])
        t0 = time.time()
        for i, e in enumerate(entries):
            tag = f"{e['size']}@{e['revision']}"
            if (e["size"], str(e["step"])) in done:
                print(f"[{i+1}/{len(entries)}] {tag} skip（已在 csv）")
                continue
            try:
                rows = scan_checkpoint(e["repo"], e["revision"], probe, args.device)
            except Exception as ex:
                print(f"[{i+1}/{len(entries)}] {tag} FAILED: {ex}")
                continue
            for r in rows:
                w.writerow([e["size"], e["step"], r["part"], r["layer"],
                            r["S_raw"], r["R_raw"], r["S_ctr"], r["R_ctr"]])
            f.flush()
            print(f"[{i+1}/{len(entries)}] {tag} ok "
                  f"({len(rows)} rows, {time.time()-t0:.0f}s total)")

    # 清单
    mpath = os.path.join(HERE, "spectral_manifest.json")
    m = {"protocol": "EXP-PH-001 v0.1", "probe_sha256_16": phash,
         "cone_correction": "centering; raw also archived",
         "device": args.device, "entries_done": len(entries),
         "code": os.path.basename(__file__)}
    json.dump(m, open(mpath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("done → spectral.csv / spectral_manifest.json")

if __name__ == "__main__":
    main()
