# -*- coding: utf-8 -*-
"""CI-4 早产报告守卫：报告不得先于其证据落地。
G1  每份 *报告*/判定/首测*.md 必须引用至少一个同目录（或库内唯一）
    存在的数据资产（csv/json/pkl/npy/png/log/txt/jsonl）。
G2  同目录 manifest.json 声明 n_models×n_steps_per_model 时，
    任一 *_manifest.json 的 entries_done 必须相等（完整性闸）。
G3  报告正文出现"撤回/RETRACTED"标记时，标题行必须同步标注，
    防止半撤回状态。"""
import os, re, sys, glob, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT_RE = re.compile(r"(报告|判定|首测).*\.md$")
ASSET_EXT = (".csv", ".json", ".pkl", ".npy", ".png", ".jpg", ".jpeg",
             ".log", ".txt", ".jsonl", ".safetensors")
TOKEN_RE = re.compile(r"[\w\-./一-鿿εκΩ]+(?:" +
                      "|".join(re.escape(e) for e in ASSET_EXT) + r")")

def repo_index():
    idx = {}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for f in filenames:
            idx.setdefault(f.lower(), []).append(
                os.path.relpath(os.path.join(dirpath, f), ROOT))
    return idx

def load_allowlist():
    p = os.path.join(ROOT, "ci", "known_issues.yaml")
    if not os.path.isfile(p):
        return {}
    import yaml
    out = {}
    for e in yaml.safe_load(open(p, encoding="utf-8")) or []:
        out.setdefault(e["file"], []).append(e)
    return out

def main():
    idx = repo_index()
    allow = load_allowlist()
    errors, warns = [], []
    reports = [p for p in glob.glob(os.path.join(ROOT, "**", "*.md"),
                                    recursive=True)
               if os.sep + ".git" + os.sep not in p
               and REPORT_RE.search(os.path.basename(p))]
    for p in sorted(reports):
        rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
        base = os.path.dirname(p)
        text = open(p, encoding="utf-8").read()

        # G1：至少一个落地资产引用
        found = False
        for tok in set(TOKEN_RE.findall(text)):
            if tok.startswith(("http", "kimi-")):
                continue
            cand = os.path.normpath(os.path.join(base, tok))
            if os.path.isfile(cand) and os.path.abspath(cand) != os.path.abspath(p):
                found = True
                break
            hits = idx.get(os.path.basename(tok).lower(), [])
            if len(hits) == 1 and hits[0] != rel:
                found = True
                break
        if not found:
            msg = (f"{rel}：G1 未引用任何可定位的数据资产"
                   f"（早产报告嫌疑）")
            exempt = [e for e in allow.get(rel, []) if e.get("check") == "G1"]
            if exempt:
                warns.append(msg + f"——已豁免：{exempt[0].get('reason', '无理由')}")
            else:
                errors.append(msg)

        # G2：完整性闸
        mf = os.path.join(base, "manifest.json")
        if os.path.isfile(mf):
            try:
                m = json.load(open(mf, encoding="utf-8"))
                expect = m.get("n_models", 0) * m.get("n_steps_per_model", 0)
                if expect:
                    for other in glob.glob(os.path.join(base, "*_manifest.json")):
                        try:
                            o = json.load(open(other, encoding="utf-8"))
                            done = o.get("entries_done")
                            if done is not None and done != expect:
                                errors.append(
                                    f"{rel}：G2 完整性闸失败——manifest "
                                    f"期望 {expect}，{os.path.basename(other)} "
                                    f"记 entries_done={done}")
                        except Exception:
                            pass
            except Exception:
                pass

        # G3：撤回一致性（报告级撤回标记，非"撤回主张"类行文）
        RETRACT_RE = re.compile(
            r"(本报告|本文|此报告|本文件).{0,6}撤回"
            r"|状态[:：]\s*撤回"
            r"|\bRETRACTED\b", re.I)
        body_retracted = bool(RETRACT_RE.search(text))
        head_retracted = bool(RETRACT_RE.search(
            "\n".join(text.splitlines()[:5])))
        if body_retracted and not head_retracted:
            warns.append(f"{rel}：G3 正文含撤回语义但标题/首部未标注，"
                         f"人工确认是否为半撤回状态")

    for e in errors:
        print(f"[ERROR] {e}")
    for w in warns:
        print(f"[WARN ] {w}")
    print(f"早产报告守卫：{len(reports)} 份报告，{len(errors)} 错误，"
          f"{len(warns)} 警告")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
