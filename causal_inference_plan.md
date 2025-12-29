# 理性的反噬：算法干预对知识社区极化的因果效应
## ——基于 ZhihuRec 大规模数据的反事实模拟实验计划

### 1. 研究背景与 Puzzle (冲突性)

**中国现实痛点**：
中国互联网治理正面临“共识焦虑”。知乎作为中国典型的“知识精英/中产阶级”社区，本应是最理性、最开放的群体。然而，现实观察表明，算法推荐似乎加剧了“回声室”效应，导致了不同圈层间的剧烈冲突和“鄙视链”的固化。

**核心 Puzzle (理论张力)**：
*   **理论预期 (Contact Theory)**：经典的接触理论认为，增加不同群体的信息接触，能够促进理解，减少偏见。
*   **Stylized Fact (反直觉事实)**：在算法强行把不同圈层的人拉在一起（如热榜）时，结果并非共识，而是更深的裂痕和极化。
*   **冲突点**：为什么**“知识盈余”**（获取多元信息成本极低）和**“算法连接”**（强制曝光异质内容）反而导致了**“社会断裂”**？

### 2. 研究假设 (Hypotheses)

*   **H1 (认知负担假说)**：过量的异质信息（不同观点）会造成认知负担，导致用户采取“防御性极化”策略（只看赞同的）或“退出”策略（降低活跃度）。
*   **H2 (精英抵抗假说)**：社区中的精英用户（KOL）比普通用户更难以被算法“去极化”，他们是极化结构的核心维护者。

### 3. 研究设计 (Research Design): 虚拟随机对照试验 (Virtual RCT)

鉴于无法在真实 APP 上进行 A/B 测试，本研究采用 **Simulation-based RCT** 方法，利用 ZhihuRec 数据构建 Agent-based Model (ABM)。

#### 3.1 总体 (Population)
从 `info_user.csv` 和 `inter_impression.csv` 中筛选出 5,000 名活跃核心用户（Agents），基于其历史行为拟合其偏好参数。

#### 3.2 干预设计 (Treatments)
构建模拟推荐引擎，设置三组实验条件：
*   **$T_0$ (Control Group): Laissez-faire (自由放任)**
    *   策略：纯协同过滤 (LightGCN) 或 历史热度推荐。
    *   含义：模拟无外部干预下的社区自然演化。
*   **$T_1$ (Treatment Group 1): Paternalism (父爱主义/公约数)**
    *   策略：强制混入 30% “高赞同、跨圈层”的内容（高赞、低反对）。
    *   含义：模拟试图寻找“最大公约数”的温和引导策略。
*   **$T_2$ (Treatment Group 2): Forced Diversity (强制多元/休克疗法)**
    *   策略：强制混入 30% 用户历史兴趣“对立面”的内容。
    *   含义：模拟西方推崇的“打破过滤气泡”策略。

#### 3.3 结果指标 (Outcome Measures)
*   **极化指数 (Polarization Index)**：
    *   计算用户交互内容的话题向量的 HHI (Herfindahl–Hirschman Index) 或 Gini 系数。
    *   指标越高，代表注意力越集中，极化越严重。
*   **活跃度 (Engagement)**：
    *   每日点击量 (Clicks) 或 停留时长 (Session Length)。
    *   用于验证“认知负担”导致的退出行为。

### 4. 数据验证与 Stylized Facts (初步分析计划)

在进行复杂的模拟之前，必须先从现有 Log 数据中挖掘出支持 Puzzle 的证据。

**验证目标**：
验证“关注广度”与“极化程度”的关系。如果关注话题多的人，实际上交互却非常集中，则 Puzzle 成立。

**执行步骤**：
1.  **计算关注广度 (Breadth)**：
    *   使用 `info_user.csv` 中的 `followed_topic_ids`，计算每个用户关注的话题数量。
2.  **计算交互集中度 (Concentration)**：
    *   使用 `inter_impression.csv` (点击样本)，找到用户实际点击的 Answer，关联 `info_answer.csv` 得到 Answer 的 Topic。
    *   计算每个用户点击话题的分布熵 (Entropy) 或 HHI。
3.  **相关性分析**：
    *   绘制 Scatter Plot: X=关注话题数, Y=交互集中度。
    *   预期：斜率为正或不显著下降（即关注变广并未显著降低交互的集中度）。

### 5. 异质性分析 (Heterogeneity)

利用 `info_author.csv` 中的 `is_excellent_author` 字段，将用户分为：
*   **Elites (精英)**：优秀答主、高粉丝用户。
*   **Masses (大众)**：普通用户。

分析两组用户在 $T_1, T_2$ 干预下的不同反应（ATE 的差异）。

---
**技术路线图**：
1. 数据清洗 & Stylized Fact 验证 (Python/Pandas) -> **当前阶段**
2. Agent 建模 (用户偏好拟合)
3. 模拟器搭建 (基于 GNN/Rule-based 推荐)
4. 运行仿真实验 (生成反事实 Log)
5. 因果效应评估 (R/Stata 回归分析)
