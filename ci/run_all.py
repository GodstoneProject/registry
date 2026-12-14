# -*- coding: utf-8 -*-
"""registry CI 总入口：顺序跑四件套，汇总退出码。
用法：python ci/run_all.py  （库根任意 cwd 均可）"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS = ["lint_frontmatter.py", "check_hashes.py",
          "check_links.py", "guard_reports.py"]

def main():
    fails = []
    for name in CHECKS:
        print(f"\n{'='*60}\n▶ {name}\n{'='*60}")
        r = subprocess.run([sys.executable, os.path.join(HERE, name)])
        if r.returncode:
            fails.append(name)
    print(f"\n{'='*60}")
    if fails:
        print(f"✗ 失败项：{', '.join(fails)}")
        return 1
    print("✓ 四件套全绿")
    return 0

if __name__ == "__main__":
    sys.exit(main())
