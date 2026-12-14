# -*- coding: utf-8 -*-
"""CI-1 front matter lint：stones/STONE-*.md 与 candidates/CAND-XXXX.md 的
头件完整性、id 一致性、状态枚举、history 日期纪律。"""
import os, re, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STONE_STATUS = {"active", "proved", "withdrawn"}
CAND_STATUS = {"candidate", "candidate-draft", "provisional", "promoted",
               "withdrawn", "rejected"}

FM_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n", re.S)
DATE_RE = re.compile(r"^\s*(\d{4})-(\d{2})-(\d{2})")

def load_yaml(text):
    import yaml
    return yaml.safe_load(text)

def lint_file(path, kind):
    errs, warns = [], []
    rel = os.path.relpath(path, ROOT)
    text = open(path, encoding="utf-8").read()
    m = FM_RE.match(text)
    if not m:
        errs.append("缺少 front matter（--- 头件）")
        return errs, warns
    try:
        fm = load_yaml(m.group(1))
    except Exception as e:
        errs.append(f"front matter YAML 解析失败：{e}")
        return errs, warns
    if not isinstance(fm, dict):
        errs.append("front matter 不是映射")
        return errs, warns

    stem = os.path.splitext(os.path.basename(path))[0]
    fid = fm.get("id")
    if fid != stem:
        errs.append(f"id（{fid!r}）≠ 文件名（{stem!r}）")
    if not fm.get("name"):
        errs.append("缺少 name")

    raw_status = str(fm.get("status", ""))
    status = raw_status.split("#")[0].strip()
    allowed = STONE_STATUS if kind == "stone" else CAND_STATUS
    if status not in allowed:
        errs.append(f"status {status!r} 不在枚举 {sorted(allowed)}")
    if "#" not in raw_status and kind == "candidate" and status == "candidate":
        warns.append("status 无评审注记（# 后建议注明类别/通道）")

    fields = fm.get("fields")
    is_family = str(fm.get("kind", "")).strip() == "family"
    if is_family:
        if not isinstance(fm.get("sub_stones"), (list, dict)) or not fm.get("sub_stones"):
            errs.append("族条目缺少 sub_stones")
        if not fm.get("note"):
            errs.append("族条目缺少 note（切分说明）")
        fields = {}
    elif not isinstance(fields, dict):
        errs.append("缺少 fields 映射")
        fields = {}
    if not is_family:
        st = fields.get("statement") or {}
        for k in ("natural_language", "machine_checkable", "rules_hash"):
            if not (isinstance(st, dict) and st.get(k)):
                errs.append(f"fields.statement.{k} 缺失或为空")
        prop = fields.get("proposer") or {}
        if not (isinstance(prop, dict) and prop.get("who")):
            errs.append("fields.proposer.who 缺失")
        weight = fields.get("weight") or {}
        if not (isinstance(weight, dict) and weight.get("lower_bound")):
            errs.append("fields.weight.lower_bound 缺失（困难性证据）")
        if not fields.get("resistance"):
            errs.append("fields.resistance 缺失（抗性字段）")
        if not fields.get("fertility"):
            errs.append("fields.fertility 缺失（繁殖力字段）")
    if kind == "stone":
        if not fm.get("canonization"):
            errs.append("canonization 缺失（石头卡的升华记录）")
    else:
        dc = fm.get("delta_contribution") or {}
        if not (isinstance(dc, dict) and dc.get("statement")):
            errs.append("delta_contribution.statement 缺失（增量陈述）")

    hist = fm.get("history")
    if not isinstance(hist, list) or not hist:
        errs.append("history 缺失或为空（登记纪律：每次变更留痕）")
    else:
        dates, bad = [], 0
        for h in hist:
            d = DATE_RE.match(str(h))
            if not d:
                bad += 1
                continue
            try:
                dates.append(datetime.date(*map(int, d.groups())))
            except ValueError:
                bad += 1
        if bad:
            errs.append(f"history 有 {bad} 条不以 YYYY-MM-DD 开头或日期非法")
        if dates != sorted(dates):
            errs.append("history 日期非单调递增（留痕顺序倒置）")
    return errs, warns

def main():
    targets = []
    import glob
    for p in glob.glob(os.path.join(ROOT, "stones", "STONE-*.md")):
        targets.append((p, "stone"))
    for p in glob.glob(os.path.join(ROOT, "candidates", "CAND-[0-9][0-9][0-9][0-9].md")):
        targets.append((p, "candidate"))

    n_err = n_warn = 0
    ids = {}
    for path, kind in sorted(targets):
        errs, warns = lint_file(path, kind)
        rel = os.path.relpath(path, ROOT)
        fm_id = os.path.splitext(os.path.basename(path))[0]
        ids.setdefault(fm_id, []).append(rel)
        for e in errs:
            print(f"[ERROR] {rel}: {e}")
            n_err += 1
        for w in warns:
            print(f"[WARN ] {rel}: {w}")
            n_warn += 1
    for fid, paths in ids.items():
        if len(paths) > 1:
            print(f"[ERROR] id 重复：{fid} → {paths}")
            n_err += 1
    print(f"front-matter lint：{len(targets)} 文件，{n_err} 错误，{n_warn} 警告")
    return 1 if n_err else 0

if __name__ == "__main__":
    sys.exit(main())
