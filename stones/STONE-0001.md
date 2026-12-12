---
id: STONE-0001
name: 最优谱空间的拓扑（Topology of the Optimal-Play Space）
status: active
fields:
  statement:
    natural_language: >
      固定规则 R 下，n×n 围棋的最优着法 DAG（节点 = 最优对弈可达局面，
      边 = 最优着法，模掉棋盘对称与互不干涉着手的交换序）的拓扑结构：
      它是否连通（上帝只有一派，还是碎裂成多个互不连通的"流派"）？
      它的高阶结构（洞、腔）是什么？首个里程碑：枚举 4×4 全部状态，
      提取完整最优谱 DAG，画出人类第一张"上帝完整地图"。
    machine_checkable: >
      枚举器 go4.py + enumerate.py + godmap.py（05_四乘四枚举器/）；
      输出 = 状态图 + 最优子图 + 路径计数 + 拓扑不变量，全部附 SHA-256 清单
    rules_hash: chinese-scoring_simple-ko_komi-fair（超级劫处理方案立项评审中，见 README 启动前清单）
  proposer:
    who: 刘永刚（人机协作讨论中析出，2026-12-12）
    how: 石头零号的结构子问题：G* 不只要求大小，还要求形状
  weight:
    solver_class: 全状态枚举 + 图拓扑分析
    budget: 4×4 里程碑为工程可达（状态数估计 10⁷–10⁸）；一般 n 为组合爆炸
    lower_bound: >
      3×3 已完成并验证（PROVED 层）：2×2=和、3×3=黑+9 与文献对表一致；
      7 项结构性测试通过；枚举器输出可复算
    level: 2
    resistance_type: computation（枚举难度，非引擎抗性）
    evidence: >
      3×3 公平贴目 9 下：最优子图 12,098 局面（占全图 24.5%），
      35,093 条最优边（含 583 条劫争回边），最优棋谱总数 1.22×10²³（序列计数，
      未模等价）。首个附件：godmap_3x3.png（上帝地图·小样）
  resistance:
    epsilon_series: 不适用（枚举类问题；引擎交叉验证为工作计划第 4 项）
    best_known: 3×3 完整地图（PROVED，本登记处 2026-12-12）；4×4 待性能改造
  fertility:
    spawned: [上帝熵率 H(ε)（写入 OP5 协议）, G* 的 trace 等价细化,
              劫循环结构分析（696 个 3×3 劫争局面的来源与作用）,
              上帝地图可视化管线（河流图正式版）]
    citations: 问题细化备忘录附录③（01_战略文档/石头零号_问题细化备忘录_v0.1.md）
prize:
  amount: 不设（工程可达问题，以首证荣誉代替）
  status: 不需要
  sponsor: —
history:
  - 2026-12-12 入册；同日完成 3×3 里程碑（枚举器 v0.2 + 上帝地图小样）
---
