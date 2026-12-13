# EXP-MUT-001 第 1 步：Lean 连通性探针报告 v0.1

> 2026-12-13 ｜ 方案 v0.2 §8 案 A 命门验证。结论：**案 A 官方
> 路径断，但断点很窄——只有一个文件。**

## 探测实录

| 端点 | 结果 | 判定 |
|---|---|---|
| release.lean-lang.org（索引） | 200，JSON 清单正常（stable=v4.36.0, 2026-11-16） | 通 |
| releases.lean-lang.org（文件） | 302 → **github.com/leanprover/lean4/releases** | 转 GitHub |
| github.com releases | Connection reset / exit 35 | **断** |
| lakecache.blob.core.windows.net（mathlib cache，Azure） | 404/响应正常（主机活着，非连接重置） | **通** |
| gitee.com（mathlib4 源码镜像） | 克隆正常（第 0 步已用） | 通 |
| gitee lean4 编译器镜像 | 存在但被平台 block | 断 |

## 结论

- **断的只有一件东西**：Lean 工具链二进制（lean-4.36.0-windows.zip，
  ~300 MB），它从 releases.lean-lang.org 302 回 GitHub；
- **其余全通**：mathlib 源码（gitee）、mathlib 预编译 cache
  （Azure，主机存活确认）；
- elan 可跳过——zip 解压即用（自带 lean.exe / lake.exe），
  不需要 elan 管理器。

## 三条绕行（按推荐排序）

1. **浏览器下载**（推荐）：用户浏览器打开
   `https://github.com/leanprover/lean4/releases/download/v4.36.0/lean-4.36.0-windows.zip`
   （浏览器网络常与命令行不同，GitHub 网页在多数网络下可
   访问），存到 Downloads 后由我接管解压、配置、验证；
2. **代理**：若本机有代理（Clash/v2ray 等），告知端口，
   我给 curl/git 配 `http_proxy` 后自动完成全部下载；
3. ** hf-mirror 备选**：在 hf-mirror 上搜第三方上传的
   lean4 toolchain（未验证，成功率未知）。

## 后续工序（工具链就位后）

1. 解压 zip 到 `D:\KimiData\tools\lean-4.36.0\`，验证
   `lean --version`；
2. 小项目验证：单文件 `import Mathlib.Data.Nat.Basic` +
   `lake exe cache get`（测 Azure cache 实际拉取）；
3. 通过后进入方案 v0.2 第 2 步：变异体重放管线。
