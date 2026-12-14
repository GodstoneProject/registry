---
id: STONE-0000
name: 围棋上帝棋谱集（God's Game-Record Set）
status: active
fields:
  statement:
    natural_language: >
      固定规则 R（中国数子法、positional superko、贴目 k=7.5）下，
      19×19 围棋的三元组 (X, Σ*, G*)：X 为双方最优着法下的贴目真值，
      Σ* 为最优策略集，G* 为最优棋谱集（上帝棋谱集）。
      核心问题：求 X 的非平凡认证区间 [L,U]（平凡界 [0,361]），
      并刻画 G* 的基数与结构（是否"小而低变"）。
    machine_checkable: 待 Lean 形式化（工作项 I1）；当前以 KataGo SGF 输入规范为准
    rules_hash: chinese-scoring_positional-superko_komi-7.5
  proposer:
    who: 刘永刚（人机协作讨论中析出，2026-12）
    how: "AI 超越人类棋力后自然结晶的问题；公理化见论文《Bounding God》（arXiv: 待回填）"
  weight:
    solver_class: any-algorithm
    budget: 多项式时间/可设想算力
    lower_bound: Robson 1983，广义围棋 EXPTIME 完备（PROVED 层）
    level: 3
    resistance_type: resource
    evidence: >
      见论文 §3；已发表严格求解前沿为 5×6（van der Werf & Winands 2009，30 交叉点）；
      6×6 平衡值（数子法贴 2 子）有社区报告与会议演讲记录，
      但无正式发表、机器可复核的完整证书（ESTIMATED 层）；
      7×7 为下一个完全未触及的方棋盘。
  resistance:
    epsilon_series: >
      KataGo 各代际贴目估计 X≈7（中国规则）/ 6（日本规则）——ESTIMATED 层。
      OP5b 回溯测量试点（2026-12-12，VERIFIED 层）：3×3 全解真值表
      （49,426 状态，PROVED）上，四代 KataGo 权重 × 2,000 局面 × B=100：
      b10c128(2020) P(Δ=0)=0.770, E[Δ]=0.41；b15c192(2020) 0.754, 0.63；
      b18c384nbt(2024) 0.766, 0.27；zhizi-b40c768nbt(2026) 0.759, 0.50。
      首观测：代际间无显著单调增益（平坦 ε(t)），与"已解决域"校准假设一致。
      协议与脚本（gtp_backtest.py）公开可复算，SHA-256 清单见各 run 目录。
    best_known: 认证下界 L=0、上界 U=361（平凡界，PROVED 层）
  fertility:
    spawned: [OP1 非平凡上界, OP2 求解7×7/9×9, OP3 天元消除,
              OP4 贴目值函数结构, OP5 真值基准, OP6 上帝云几何,
              STONE-0001 最优谱空间的拓扑]
    citations: 论文参考文献（Schaeffer、Takizawa、van der Werf、
               Berlekamp-Wolfe、Müller、lightvector 等）
  refinements: >
    已知细化方向（2026-12-12 备忘录）：① G* 应模掉棋盘对称与换序等价
    （trace/event structure），序列计数无内在意义；② 每个最优谱配稳健性权重
    w(ω)=沿途最优分支自由度之积；③ 上帝熵率 H(ε)=log|G_ε|（OP5 零成本可测）；
    ④ 可解海岸线 R(t)：从官子向中盘推进的完全可解深度前沿。
canonization:
  family_abstraction: >
    纲领的 schema 首实例：(X, Σ*, G*) 三元组——贴目真值、最优策略集、
    最优棋谱集——把"上帝如何下围棋"这一模糊直觉公理化为三元组结构问题；
    论文 §8 论证了五字段如何从该 schema 抽象而来（一个围棋问题 → 一个纲领）。
  depth_argument: >
    19×19 围棋是 AI 超越人类的第一个标志域；其最优着法问题连着组合博弈论、
    计算复杂性（Robson EXPTIME-完备）与搜索方法论三条主动脉；
    对它的一切收紧都直接改写"AI 距离完美还有多远"的度量衡。
  taste_review: 发起人自审（2026-12，过渡安排；待委员会成立后追认）
prize:
  amount: 待定（分级兑付方案见《悬赏规则》；金额以托管激活公告为准）
  status: 招商中
  sponsor: 待定
history:
  - 2026-12-11 入册，石头零号，作为五字段格式范本
---
