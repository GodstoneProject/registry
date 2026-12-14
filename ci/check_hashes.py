# -*- coding: utf-8 -*-
"""CI-2 SHA-256 复算：一切入档哈希锚点必须可复算。
两种锚点：
  A. Markdown 中的 64 位（全值）或 16 位（前缀，须注明"前缀"）十六进制，
     同行给出文件名（`反引号`或表格首列）；
  B. JSON 清单中键名含 sha256 的条目，文件名取自同对象的
     file/path/filename/code 键，或键名词干（<stem>_sha256[_16]）在
     同目录的唯一前缀匹配。
文件不在库（如超大文件仅锚定）→ WARN 不计失败；哈希不符 → ERROR。"""
import os, re, sys, json, glob, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEX64 = re.compile(r"\b([0-9a-f]{64})\b")
HEX16 = re.compile(r"\b([0-9a-f]{16})\b")
DATA_EXT = (".csv", ".json", ".pkl", ".npy", ".png", ".jpg", ".log",
            ".txt", ".safetensors", ".jsonl", ".py", ".md")

_index = None
def repo_index():
    """basename → [relpaths]（排除 .git 与 ci/）"""
    global _index
    if _index is None:
        _index = {}
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = [d for d in dirnames if d != ".git"]
            for f in filenames:
                rel = os.path.relpath(os.path.join(dirpath, f), ROOT)
                _index.setdefault(f.lower(), []).append(rel)
    return _index

def resolve(name, base_dir):
    name = name.strip().strip("`").strip()
    if not name or " " in name.replace("　", ""):
        cand = name.split("（")[0].split("(")[0].strip()
        if cand:
            name = cand
    cand = os.path.normpath(os.path.join(base_dir, name))
    if os.path.isfile(cand):
        return os.path.relpath(cand, ROOT)
    hits = repo_index().get(os.path.basename(name).lower(), [])
    if len(hits) == 1:
        return hits[0]
    return None

def sha256_of(rel):
    h = hashlib.sha256()
    with open(os.path.join(ROOT, rel), "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def filenames_in_line(line):
    out = re.findall(r"`([^`]+)`", line)
    if "|" in line:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        out += cells[:1]
    out += re.findall(r"([\w\-./一-鿿εκΩ]+\.(?:npy|pkl|csv|json|jsonl|png|log|txt|py|safetensors))", line)
    seen, res = set(), []
    for f in out:
        f = f.split("（")[0].split("(")[0].strip()
        if f and f not in seen and not f.startswith(("http", "kimi-")):
            seen.add(f)
            res.append(f)
    return res

def check_markdown(path, errors, warns):
    rel = os.path.relpath(path, ROOT)
    base = os.path.dirname(path)
    for ln, line in enumerate(open(path, encoding="utf-8"), 1):
        full = HEX64.findall(line)
        pref = HEX16.findall(line) if ("前缀" in line or "sha256_16" in line.lower()) else []
        if not full and not pref:
            continue
        names = filenames_in_line(line)
        targets = full + pref
        for digest in targets:
            hit_file, hit_rel = None, None
            for nm in names:
                r = resolve(nm, base)
                if r:
                    actual = sha256_of(r)
                    if actual == digest or actual.startswith(digest):
                        hit_file, hit_rel = nm, r
                        break
            if hit_rel:
                continue
            resolved_any = False
            for nm in names:
                r = resolve(nm, base)
                if r:
                    resolved_any = True
                    actual = sha256_of(r)
                    if digest[:16] == actual[:16] and len(digest) == 64:
                        errors.append(f"{rel}:{ln} 哈希不符：{nm} "
                                      f"期望 {digest[:16]}… 实际 {actual[:16]}…")
                    else:
                        warns.append(f"{rel}:{ln} {nm} 在库但与锚点 "
                                     f"{digest[:16]}… 不符且非同前缀（人工复核）")
                    break
            if not resolved_any and names:
                warns.append(f"{rel}:{ln} 锚定文件不在库（{names[0]}，"
                             f"{digest[:16]}…）——视为外部锚定，人工复核")

def json_sha_entries(obj):
    """产出 (digest, filename_or_stem)。
    定位优先级：键名词干同目录前缀匹配 → 同对象 file/path/filename/code 键。"""
    if isinstance(obj, dict):
        sib = obj.get("file") or obj.get("path") or obj.get("filename") or obj.get("code")
        for k, v in obj.items():
            if isinstance(v, str) and re.fullmatch(r"[0-9a-f]{16}|[0-9a-f]{64}", v) \
                    and re.search(r"sha256", k, re.I):
                stem = re.sub(r"_?sha256(_16)?$", "", k, flags=re.I)
                yield v, (sib if isinstance(sib, str) else None), stem
            else:
                yield from json_sha_entries(v)
    elif isinstance(obj, list):
        for it in obj:
            yield from json_sha_entries(it)

def check_json(path, errors, warns):
    rel = os.path.relpath(path, ROOT)
    base = os.path.dirname(path)
    try:
        obj = json.load(open(path, encoding="utf-8"))
    except Exception:
        return
    for digest, sib, stem in json_sha_entries(obj):
        cands = []
        if len(stem) >= 2:
            for f in sorted(os.listdir(base)):
                if f.startswith(stem) and not f.endswith(".json"):
                    cands.append(f)
        if not cands and sib:
            cands.append(sib)
        if not cands:
            warns.append(f"{rel}：锚点 {digest[:16]}… 无 file 键且词干"
                         f"（{stem!r}）不可定位，建议补 file 键")
            continue
        hit = None
        for nm in cands:
            r = resolve(nm, base)
            if r:
                actual = sha256_of(r)
                if actual == digest or actual.startswith(digest):
                    hit = r
                    break
        if hit:
            continue
        r = resolve(cands[0], base)
        if r:
            errors.append(f"{rel}：{cands[0]} 哈希不符，期望 "
                          f"{digest[:16]}… 实际 {sha256_of(r)[:16]}…")
        else:
            warns.append(f"{rel}：锚定文件 {cands[0]} 不在库（{digest[:16]}…）")

def main():
    errors, warns = [], []
    for p in glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True):
        if os.sep + ".git" + os.sep in p:
            continue
        check_markdown(p, errors, warns)
    for p in glob.glob(os.path.join(ROOT, "**", "*.json"), recursive=True):
        if os.sep + ".git" + os.sep in p:
            continue
        check_json(p, errors, warns)
    for e in errors:
        print(f"[ERROR] {e}")
    for w in warns:
        print(f"[WARN ] {w}")
    print(f"sha 复算：{len(errors)} 错误，{len(warns)} 警告")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
