# registry CI（四件套）

把登记纪律变成机器。每次 push / PR 自动运行；本地预跑：

```bash
python ci/run_all.py
```

## 四道闸

| # | 脚本 | 纪律来源 | 检查内容 |
|---|---|---|---|
| 1 | `lint_frontmatter.py` | 登记纪律：五字段齐全、留痕有序 | stones/candidates 卡片的 front matter：id=文件名、status 枚举、五字段（statement/proposer/weight/resistance/fertility）+ delta_contribution、history 日期合法且单调 |
| 2 | `check_hashes.py` | 读数带锚点：一切哈希可复算 | Markdown 表格/JSON 清单中的 SHA-256（64 全值或注明的 16 前缀）与库内实际文件复算比对；文件不在库仅警告（外部锚定，人工复核） |
| 3 | `check_links.py` | 证据链不断 | 全部 Markdown 内部相对链接/图片必须指向库内存在文件 |
| 4 | `guard_reports.py` | 早产报告必撤回 | G1 每份报告必须引用可定位的数据资产；G2 manifest 完整性闸（entries_done=期望数）；G3 撤回语义一致性 |

退出码：任一 ERROR → 1（CI 红）。WARN 不阻断，但全部打印，供人工复核。

## 锚点写法约定（新文件请照此办理）

- Markdown：表格行 `| 文件名 | 64位十六进制 |`，文件名用反引号或裸写均可，CI 按同行解析。
- 前缀锚点：必须注明"前缀"字样，16 位。
- JSON 清单：键名 `<说明>_sha256`（全值）或 `_sha256_16`（前缀），
  并在同对象给 `"file": "相对路径"`；不给 file 时 CI 尝试键名词干
  前缀匹配同目录文件，匹配不到只警告。
- 超大文件不入库：照常给哈希，CI 记 WARN"外部锚定"，不阻断。

## 豁免

确有历史原因无法过闸的条目，在 `ci/known_issues.yaml` 登记
（文件 + 检查项 + 理由 + 到期日），到期未修复自动转回 ERROR
（v1 暂未实现到期机制，先人工维护）。
