# 路径 A、B、C 可行性分析与实施方案

## 一、 数据集深度解读：我们到底拥有什么？

基于您提供的 `ZhihuRec-100M` 数据集详细说明，我们对数据的性质有了明确的判断。

### 1. `inter_impression.csv` 到底是什么？
**结论：它是“算法推荐流 (Feeds)”的记录，而非搜索结果。**

*   **证据 I (文件分离)**：数据集明确将 `inter_query.csv` (用户搜索查询) 与 `inter_impression.csv` (曝光) 分开存储。如果曝光包含搜索结果，通常会有一个 `source` 字段标记来源，但这里没有。
*   **证据 II (数据量级)**：
    *   Impressions: ~1 亿条
    *   Queries: ~390 万条
    *   比例约为 25:1。这符合知乎等内容社区的典型特征：用户绝大多数时间在刷推荐流 (Feeds)，而非主动搜索。
*   **科学推论**：我们可以安全地将 `inter_impression.csv` 中的曝光数据视为 **$Q_{rec}$ (System Recommendation Distribution)**，即算法“喂”给用户的内容。这是执行 **路径 B (算法中介)** 的完美数据基础。

### 2. `inter_query.csv` 的角色
**结论：它是“主动意图”的稀疏记录，难以直接用于构建连续的“搜索进入”行为流。**

*   **局限性**：该文件只记录了 `user_id` 和 `token_ids` (搜索词)，**没有记录用户点击了哪个 Answer**。
*   **链接难题**：虽然可以通过时间戳 ($T_{query} \approx T_{click}$) 尝试将搜索与 `inter_impression` 中的点击进行模糊匹配，但这种匹配在学术上是不严谨的 (Noisy Matching)。
*   **决策**：**放弃直接对比“搜索 vs 推荐”的 HHI (原建议中的对比实验)**，因为搜索带来的具体消费内容无法精准定位。我们将专注于 **路径 B (算法推荐 vs 用户关注)** 的对比，这在数据上是闭环且严谨的。

---

## 二、 三大路径的可行性分析与实施细节

### 路径 A：真·博学 (The "Span" Hypothesis)
**核心目标**：证明“跨度”比“数量”更能代表博学。

#### 1. 数据支撑
*   **可用数据**：
    *   `info_token.csv`: 包含 64维的 Word2Vec 词向量 (Pre-trained)。
    *   `info_answer.csv`: 提供了 Answer -> Tokens 和 Answer -> Topics 的映射。
*   **挑战**：我们只有 Token (词) 的向量，没有 Topic (话题) 的向量。
*   **解决方案 (Embedding Aggregation)**：
    *   **第一步**：对于每个 Topic $T_i$，找到属于该 Topic 的所有 Answers。
    *   **第二步**：抽取这些 Answers 中的 Top Keywords (Tokens)。
    *   **第三步**：将 Tokens 的向量取平均 (Mean Pooling)，生成 **Topic Embedding ($V_{T_i}$)**。
    *   **结果**：我们将获得一个 64维的 Topic 向量空间。在此空间中，“足球”与“篮球”的距离 ($1 - \cos\theta$) 会很近，而与“烹饪”的距离会很远。

#### 2. 测量指标
*   **话题跨度分数 (Topic Span Score)**：
    对于用户 $u$ 关注的话题集合 $\{T_1, T_2, ..., T_n\}$：
    $$ \text{Span}_u = \frac{1}{n(n-1)} \sum_{i \neq j} \text{Distance}(V_{T_i}, V_{T_j}) $$
    *   即：用户关注的话题之间，平均“排斥”得有多远。

#### 3. 预期假设
*   控制关注数量 ($N_{follow}$) 后，$\text{Span}_u$ 越高的用户，其消费内容的 HHI 越低（越不容易陷入回音室）。

---

### 路径 B：算法中介 (The Algorithm Mediation)
**核心目标**：量化“狭隘”在多大程度上是由算法强加的。

#### 1. 数据支撑
*   **分布 P (User Interest)**: 基于 `info_user.csv` 中的 `followed_topic_ids`。
*   **分布 Q (Algo Recommend)**: 基于 `inter_impression.csv` 中推给该用户的 `answer_id` 对应的 `topic_ids`。

#### 2. 测量指标
*   **算法偏差度 (Algorithm Divergence)**：使用 **KL 散度 (Kullback-Leibler Divergence)** 或 **JS 散度 (Jensen-Shannon Divergence)**。
    $$ D_{KL}(P || Q) = \sum P(topic) \log \frac{P(topic)}{Q(topic)} $$
*   **物理含义**：
    *   如果 $D_{KL}$ 很大：说明算法推的东西和你关注的东西**完全不在一个频道**。
    *   如果 $D_{KL}$ 很小：说明算法是忠实的执行者。

#### 3. 严谨性处理
*   **Top-K 截断**：由于话题总数多达 7万+，计算全量分布太稀疏。我们将只计算 Top 1000 热门话题的分布，其余归为 "Others"。

---

### 路径 C：极端样本切片 (Extreme Group Analysis)
**核心目标**：剔除“伪博学者” (幸存者偏差)，在纯净样本中验证 Paradox。

#### 1. 筛选标准
基于我们刚才的初步分析，定义 **活跃关注比 (Active Ratio)**：
$$ \text{Active Ratio}_u = \frac{\text{Count}(\text{Followed Topics} \cap \text{Clicked Topics})}{\text{Count}(\text{Followed Topics})} $$

#### 2. 分组设计
*   **Group High (真爱组)**: Active Ratio > 0.5 (关注了就会看)。
*   **Group Low (跟风组)**: Active Ratio < 0.1 (关注了基本不看，纯装饰)。

#### 3. 统计检验 (Chow Test)
*   我们需要验证：在 **Group High** 中，Regression Slope ($\beta_{high}$) 是否比 **Group Low** ($\beta_{low}$) 更陡峭？
    $$ HHI = \alpha + \beta_1 \cdot \text{FollowCount} + \beta_2 \cdot \text{GroupDummy} + \beta_3 \cdot (\text{FollowCount} \times \text{GroupDummy}) + \epsilon $$
*   如果交互项系数 $\beta_3$ 显著且方向符合预期，则证明了 Paradox 在剔除噪音后依然成立（甚至更强）。

---

## 三、 执行计划 (Next Steps)

基于上述分析，建议立即执行以下计算流程：

1.  **构建向量空间 (For Path A)**:
    *   加载 `info_token.csv`。
    *   计算 Topic Embeddings。
    *   生成 Topic Distance Matrix。

2.  **计算用户级指标**:
    *   为每个用户计算：Span Score (Path A), KL Divergence (Path B), Active Ratio (Path C)。

3.  **最终回归分析**:
    *   将上述新指标纳入回归模型，替代原始简单的 `num_followed_topics`。

该计划完全基于现有数据字段，逻辑闭环，无需额外的外部数据，且符合顶级社会科学期刊对“机制分析”的要求。
