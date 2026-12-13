# -*- coding: utf-8 -*-
"""组装手稿单一稿件：摘要 + §1..§8 + Methods + references.md
用法：python assemble.py  （在 manuscript 目录内运行）
输出：phases_of_senescence_vX.X.md（版本号由 OUT 指定，手动递增）
"""
import re

OUT = "phases_of_senescence_v0.2.md"

order = ["sec1_introduction_v0.1.md","sec2_framework_v0.1.md","sec3_human_aging_mechanism1_v0.1.md",
"sec4_bridge_v0.1.md","sec5_three_phases_v0.1.md","sec5b_strong_form_gamma_map_v0.1.md",
"sec6_two_quantitative_laws_v0.1.md","sec7_predictions_v0.1.md","sec8_discussion_v0.1.md","methods_v0.1.md"]
sec_heads = {
"sec1_introduction_v0.1.md":"## 1. Introduction",
"sec2_framework_v0.1.md":"## 2. The viability-kernel framework",
"sec3_human_aging_mechanism1_v0.1.md":"## 3. Human aging is mechanism 1",
"sec4_bridge_v0.1.md":"## 4. The bridge: when does the shadow track the object?",
"sec5_three_phases_v0.1.md":"## 5. Three phases of senescence",
"sec5b_strong_form_gamma_map_v0.1.md":"## 5b. The strong form: the Γ map",
"sec6_two_quantitative_laws_v0.1.md":"## 6. Two quantitative laws",
"sec7_predictions_v0.1.md":"## 7. Predictions and how to kill them",
"sec8_discussion_v0.1.md":"## 8. Discussion",
"methods_v0.1.md":"## Methods",
}

def clean(path):
    txt = open(path, encoding='utf-8').read()
    txt = re.split(r"\n---\n\n### Writing notes|\n### Writing notes|\n### 注记", txt)[0]
    lines = txt.split("\n")[1:]  # drop own title
    out = []
    for ln in lines:
        if ln.startswith(("**Manuscript draft","**Sources","**Supersedes")):
            continue
        out.append(ln)
    return sec_heads[path] + "\n" + "\n".join(out).strip()

abs_txt = open("abstract_v1.0.md", encoding='utf-8').read()
abs_body = re.split(r"\n（\d+ words", abs_txt)[0]
abs_body = re.split(r"^---\s*$", abs_body, flags=re.M)[-1].strip()

title = """# Phases of senescence: a viability-kernel theory linking critical slowing down to the shape of mortality laws

Yonggang Liu¹ (independent researcher) — GodstoneProject@163.com · Yajun Li² (affiliation TBD — to be confirmed)
Manuscript v0.3 (assembled by assemble.py). Target: arXiv q-bio.QM, cross-list cond-mat.stat-mech.

## Abstract

""" + abs_body + "\n"

body = "\n\n".join(clean(f) for f in order)
refs = open("references.md", encoding='utf-8').read().strip()
out = title + "\n" + body + "\n\n" + refs + "\n"

# demote inner subsection headings
out = re.sub(r"^## (\d+\.\d)", r"### \1", out, flags=re.M)
out = re.sub(r"^## (M\.\d)", r"### \1", out, flags=re.M)

open(OUT, "w", encoding='utf-8').write(out)
print("written:", OUT, len(out), "chars")
