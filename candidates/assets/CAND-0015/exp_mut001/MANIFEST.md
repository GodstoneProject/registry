# EXP-MUT-001 第 0 步材料清单（MANIFEST）

> 2026-12-13 ｜ 方案 v0.2 §8「先干后湿」第 0 步产物。

## 源码切片出处

- 镜像：`https://gitee.com/huangshangwu/mathlib4.git`（mathlib4 的 gitee 镜像；
  正本 `github.com/leanprover-community/mathlib4`，Apache-2.0）
- HEAD：`06d95e5f5311594940c0c3dff5381fabe4fcabe7`（git ls-remote 实测，2026-12-13）
- 稀疏检出路径：`Mathlib/Data/Nat`、`Mathlib/Algebra/Order`（350 个 .lean 文件，6.2 MB）
- 克隆方式：`git clone --depth 1 --filter=blob:none --sparse`
- 切片存放：`/tmp/m4slice`（本机临时目录，**不入库**；重建命令见上）

## 生成器

`mutgen.py`（seed=20261213 钉死）。六类陈述级算子，与 mCoq 定义级
FP 算子显式区分。产出：

| 文件 | 内容 | 规模 |
|---|---|---|
| theorems.jsonl | 抽取的中等定理（签名 80–600 字符、有完整证明、无 sorry） | 1000 条 |
| mutants.jsonl | 变异体（含算子、方向、原文、变异文） | 2148 个 |
| ledger.csv | 算子台账（产出/尝试/适用率） | 6 行 |

## 算子适用率实录（首跑）

| 算子 | 产出 | 适用率 | 注 |
|---|---|---|---|
| strict_nonstrict | 551 | 55.1% | 与 direction_reverse 同候选池 |
| direction_reverse | 551 | 55.1% | 同上 |
| boundary_shift | 252 | 25.2% | 需签名含独立小整数 |
| constant_tweak | 252 | 25.2% | 同上 |
| hypothesis_drop | 541 | 54.1% | 需 (h : P) 形式假设 |
| quantifier_swap | 1 | 0.1% | mathlib 显式 ∀∃ 相邻极稀，符合预期 |

## 已知局限（诚实条款）

1. 语法级变异，无语义过滤——病构变异体（类型错误）需 Lean 类型检查
   过滤，这是第 2 步（环境通后）的第一道工序；
2. 抽取为正则级解析， binder 跨行/嵌套注释等边角情形可能漏抽或误抽——
   误抽的样本在重放阶段会被类型检查自然淘汰；
3. quantifier_swap 在当前切片几乎无产出，后续批次需换 `∃` 密集模块
   （如 Mathlib/Topology、Mathlib/MeasureTheory）补充；
4. 变异体的"强化/侧向"方向分类暂未标注——重放前按方案 v0.2 §2
   的方向性条款补标注器。
