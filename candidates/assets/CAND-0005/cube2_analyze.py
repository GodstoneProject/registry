# -*- coding: utf-8 -*-
"""
cube2_analyze.py — 双实现证书合并 + 已发表数据三方对表 + 跨域空洞对照分析

已发表分布来源：Jaap's Puzzle Page（Pocket Cube, God's Algorithm 表），
亦见 OEIS A079761（HTM）/ A079762（QTM）。
"""
import numpy as np, json, os, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

# Jaap's Puzzle Page / OEIS A079761 (HTM) 与 A079762 (QTM)
PUBLISHED = {
    "htm": [1, 9, 54, 321, 1847, 9992, 50136, 227536, 870072, 1887748, 623800, 2644],
    "qtm": [1, 6, 27, 120, 534, 2256, 8969, 33058, 114149, 360508, 930588, 1350852, 782536, 90280, 276],
}

def load(fn):
    with open(os.path.join(OUT, fn), encoding="utf-8") as f:
        return json.load(f)

def stats(counts):
    total = sum(counts)
    mean = sum(i * c for i, c in enumerate(counts)) / total
    top = max(range(len(counts)), key=lambda i: counts[i])
    tail = counts[-1] / total
    topfrac = counts[top] / total
    return {"total": total, "mean": round(mean, 4), "mode_d": top,
            "mode_frac": round(topfrac, 4), "max_d": len(counts) - 1,
            "tail_frac_at_max": round(tail, 6)}

def main():
    main_cert = load("certificate_main.json")
    stk_cert = load("certificate_sticker.json")

    cert = {"entry": "CAND-0005（2×2×2 口袋魔方迷你上帝地图）",
            "triangulation": {}, "spectra": {}}
    ok_all = True
    for metric in ("qtm", "htm"):
        a = main_cert["results"][metric]["distance_counts"]
        b = stk_cert["results"][metric]["distance_counts"]
        c = PUBLISHED[metric]
        agree = (a == b == c)
        ok_all &= agree
        cert["triangulation"][metric] = {
            "main_equals_sticker": a == b,
            "main_equals_published_oeis": a == c,
            "counts": a,
        }
        cert["spectra"][metric] = stats(a)
    cert["certificate_verdict"] = "PASS（主实现 = 贴纸实现 = OEIS 已发表分布，逐层一致）" if ok_all else "FAIL"
    cert["hashes"] = {m: main_cert["results"][m]["dist_sha256"] for m in ("qtm", "htm")}

    # —— 跨域空洞对照：3×3 围棋（CGT 值谱）vs 2×2×2 魔方（距离谱） ——
    go_spec = {"domain": "3×3 围棋 CGT 值谱",
               "value_range": "[-9, 9] 整数",
               "realized": "Spec = {0, ±1..±6, ±9}",
               "holes": "±7, ±8（±8 已有所有权论证证明；±7 机制未解）",
               "extreme_mass": "|v|=9 的状态占 74.2%（胖尾）",
               "source": "STONE-0001 / CONJ-0001 证据页 v0.1"}
    cube_spec = {"domain": "2×2×2 魔方上帝距离谱",
                 "value_range_QTM": "[0, 14]", "value_range_HTM": "[0, 11]",
                 "realized": "全部整数值，无任何空洞（BFS 层非空是 Cayley 图的构造性结果）",
                 "holes": "无 —— 阴性结果",
                 "extreme_mass": f"QTM 最远层仅 {cert['spectra']['qtm']['tail_frac_at_max']*100:.3f}% 的状态（薄尾）；众数层 d={cert['spectra']['qtm']['mode_d']} 占 {cert['spectra']['qtm']['mode_frac']*100:.1f}%",
                 "source": "本目录 out/certificate_main.json + certificate_sticker.json + OEIS A079761/A079762"}
    cert["cross_domain_hole_test"] = {
        "hypothesis": "若'值谱结构性空洞'是'最优值'的普遍性质，则魔方距离谱也应出现空洞",
        "result": "阴性。魔方距离谱完整连续；围棋 CGT 值谱存在 ±7/±8 空洞",
        "refinement_of_CONJ-0001": ("空洞现象与'有界贴目计分'（bounded scoring）语义绑定，"
            "而非'最优值'概念的普遍性质。CGT 值由终局计分反向传播，计分边界的整量化"
            "（ integer quantization at the scoring boundary ）制造了谱的刚性约束；"
            "Cayley 图距离无此边界，故无空洞。CONJ-0001 的适用域应限定为"
            "'带整数值终局计分的完美信息博弈'。"),
        "tail_contrast": ("围棋胖尾（74.2% 挤在极值）vs 魔方薄尾（0.0075% 在极值，"
            "众数层占 36.8%）。含义：围棋的'平凡必胜'局面占绝对多数，"
            "魔方的'最远点'是稀有孤岛 —— 两类系统的难度质量分布形态相反。"),
        "go_counterpart": go_spec, "cube_counterpart": cube_spec,
    }

    with open(os.path.join(OUT, "certificate_merged.json"), "w", encoding="utf-8") as f:
        json.dump(cert, f, ensure_ascii=False, indent=2)

    print(json.dumps(cert["triangulation"], ensure_ascii=False, indent=1))
    print("\n判定：", cert["certificate_verdict"])
    print("\n谱统计：")
    for m in ("qtm", "htm"):
        print(f"  {m.upper()}: 均值 {cert['spectra'][m]['mean']}, 众数层 d={cert['spectra'][m]['mode_d']} "
              f"({cert['spectra'][m]['mode_frac']*100:.1f}%), 最远层占比 {cert['spectra'][m]['tail_frac_at_max']*100:.4f}%")
    print("\n跨域对照已写入 out/certificate_merged.json")

if __name__ == "__main__":
    main()
