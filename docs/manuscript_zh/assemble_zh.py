# -*- coding: utf-8 -*-
"""组装中文版手稿单一稿件：sec0(标题/摘要) + §1..§8 + 方法 + references.md
用法：python assemble_zh.py  （在 manuscript_zh 目录内运行）
输出：phases_of_senescence_中文_vX.X.md（版本号由 OUT 指定，手动递增）
"""
import re

OUT = "phases_of_senescence_中文_v0.1.md"

order = ["sec1_introduction_v0.1.md","sec2_framework_v0.1.md","sec3_human_aging_mechanism1_v0.1.md",
"sec4_bridge_v0.1.md","sec5_three_phases_v0.1.md","sec5b_strong_form_gamma_map_v0.1.md",
"sec6_two_quantitative_laws_v0.1.md","sec7_predictions_v0.1.md","sec8_discussion_v0.1.md","methods_v0.1.md"]
sec_heads = {
"sec1_introduction_v0.1.md":"## 1. 引言",
"sec2_framework_v0.1.md":"## 2. 生存核框架",
"sec3_human_aging_mechanism1_v0.1.md":"## 3. 人类衰老是机制 1",
"sec4_bridge_v0.1.md":"## 4. 桥：影子何时追踪物体？",
"sec5_three_phases_v0.1.md":"## 5. 衰老的三个相",
"sec5b_strong_form_gamma_map_v0.1.md":"## 5b. 强形式：Γ 映射",
"sec6_two_quantitative_laws_v0.1.md":"## 6. 两条定量定律",
"sec7_predictions_v0.1.md":"## 7. 预测，以及如何杀死它们",
"sec8_discussion_v0.1.md":"## 8. 讨论",
"methods_v0.1.md":"## 方法",
}

def clean(path):
    txt = open(path, encoding='utf-8-sig').read()
    txt = re.split(r"\n---\n\n### 写作注记|\n### 写作注记|\n### Writing notes|\n### 注记", txt)[0]
    lines = txt.split("\n")[1:]  # drop own title
    out = []
    for ln in lines:
        if ln.startswith(("**Manuscript draft","**手稿草稿","**Sources","**来源","**Supersedes","**声明登记","**Claims register")):
            continue
        out.append(ln)
    return sec_heads[path] + "\n" + "\n".join(out).strip()

sec0 = open("sec0_title_abstract_v0.1.md", encoding='utf-8-sig').read()
title_block = re.split(r"\n---\n\n## 翻译注记|\n## 翻译注记", sec0)[0].strip()
title_block = title_block.replace("手稿 v0.1（中文版）。",
                                  "手稿 v0.1（中文版，由 assemble_zh.py 组装）。")

body = "\n\n".join(clean(f) for f in order)
refs = open("references.md", encoding='utf-8-sig').read().strip()
out = title_block + "\n\n" + body + "\n\n" + refs + "\n"

# demote inner subsection headings
out = re.sub(r"^## (\d+\.\d)", r"### \1", out, flags=re.M)
out = re.sub(r"^## (5b\.\d)", r"### \1", out, flags=re.M)
out = re.sub(r"^## (M\.\d)", r"### \1", out, flags=re.M)

open(OUT, "w", encoding='utf-8-sig').write(out)
print("written:", OUT, len(out), "chars")
