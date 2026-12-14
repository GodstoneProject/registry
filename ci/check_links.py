# -*- coding: utf-8 -*-
"""CI-3 死链检查：Markdown 相对链接与图片必须指向库内存在的文件。
外链（http/https/mailto）、纯锚点（#）跳过。"""
import os, re, sys, glob
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")

def main():
    errors, warns = [], []
    checked = 0
    for p in glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True):
        if os.sep + ".git" + os.sep in p:
            continue
        rel = os.path.relpath(p, ROOT)
        base = os.path.dirname(p)
        for ln, line in enumerate(open(p, encoding="utf-8"), 1):
            for m in LINK_RE.finditer(line):
                target = unquote(m.group(1))
                if target.startswith(("http://", "https://", "mailto:", "#",
                                      "kimi-cite:")):
                    continue
                target = target.split("#")[0].split("?")[0]
                if not target:
                    continue
                checked += 1
                if target.startswith("/"):
                    cand = os.path.join(ROOT, target.lstrip("/"))
                else:
                    cand = os.path.normpath(os.path.join(base, target))
                if not os.path.exists(cand):
                    errors.append(f"{rel}:{ln} 死链 → {m.group(1)}")
    for e in errors:
        print(f"[ERROR] {e}")
    for w in warns:
        print(f"[WARN ] {w}")
    print(f"死链检查：{checked} 个内部链接，{len(errors)} 错误，{len(warns)} 警告")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
