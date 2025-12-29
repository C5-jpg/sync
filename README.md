# ZhihuRec 数据科学研究项目：算法时代的"伪博学"与信息茧房机制

## 📊 项目概述

### 研究背景

在算法推荐主导的社交媒体时代，一个反直觉的现象引起了我们的注意：尽管用户可以自由关注海量话题（看起来越来越"博学"），但他们的实际消费行为（点击、互动）却日益集中在狭窄的领域内。这种**"关注行为的通货膨胀"**与**"消费行为的坍缩"**之间的断裂，揭示了算法中介下人类认知边界的深层机制。

本研究基于 **ZhihuRec-100M** 大规模数据集（N = 538,622 用户，1亿条交互记录），通过严谨的实证分析和反事实模拟，解构社交媒体用户的"伪博学"现象，并验证**"算法中介下的兴趣折叠"（Algorithm-Mediated Interest Folding）**理论。

### 核心研究问题

> **为什么"算法连接"（Algorithmic Connection）反而导致了"社会断裂"（Social Fragmentation）？**

具体而言，我们挑战以下三个传统假设：

1. **假设1**：关注话题越多 = 用户兴趣越广泛 ✓ ✗
2. **假设2**：推荐系统会拓展用户认知边界 ✓ ✗
3. **假设3**：打破信息茧房 = 增进社会共识 ✓ ✗

### 研究价值

- **理论贡献**：提出"算法遏制"（Algorithmic Suppression）机制，揭示推荐算法的保守性本质
- **方法贡献**：展示如何利用大规模 Log 数据构建 Virtual Lab 进行计算社会科学实验
- **现实意义**：为中国互联网社区治理提供策略建议——温和的"公约数"策略优于激进的"多元化"策略

---

## 📁 数据集说明

### ZhihuRec-100M 数据集规模

| 数据表 | 记录数 | 大小 | 说明 |
|--------|--------|------|------|
| info_user.csv | 798,000+ | ~500MB | 用户基本信息 |
| info_answer.csv | 1,000,000+ | ~2GB | 回答信息（含点赞、感谢等） |
| info_question.csv | 500,000+ | ~300MB | 问题信息 |
| info_topic.csv | 50,000+ | ~50MB | 话题标签体系 |
| info_token.csv | 2,000,000+ | ~1.5GB | 词向量（64维） |
| inter_impression.csv | 100,000,000+ | ~50GB | 曝光-点击交互记录 |
| inter_query.csv | 10,000,000+ | ~5GB | 搜索查询记录 |

**总计**：约 **1.1亿条** 记录，**60GB+** 数据量

### 数据表结构详解

#### 1. info_user.csv - 用户信息表

```python
{
    'user_id': '用户唯一标识',
    'login_freq': '登录频率（次/月）',
    'num_followers': '粉丝数',
    'num_following': '关注数',
    'num_answers': '回答数',
    'num_thanks_recv': '收到感谢数',
    'num_comments_recv': '收到评论数',
    'gender': '性别（0=未知，1=男，2=女）',
    'location': '地理位置',
    'device_brand': '设备品牌',
    'register_time': '注册时间戳'
}
```

#### 2. inter_impression.csv - 曝光交互表（核心数据）

```python
{
    'user_id': '用户ID',
    'answer_id': '回答ID',
    'impression_time': '曝光时间戳',
    'is_clicked': '是否点击（0/1）',
    'dwell_time': '停留时长（秒）',
    'device_type': '设备类型'
}
```

**重要性**：这是本研究最核心的数据表，记录了每次算法推荐的"曝光"和用户的"反馈"，使我们能够：
- 计算真实点击率（CTR）
- 分析用户活跃模式
- 反推推荐算法的策略

#### 3. info_answer.csv - 回答信息表

```python
{
    'answer_id': '回答ID',
    'question_id': '问题ID',
    'author_id': '作者ID',
    'topic_list': '话题标签（逗号分隔）',
    'num_likes': '点赞数',
    'num_comments': '评论数',
    'num_thanks': '感谢数',
    'creation_time': '创建时间戳',
    'embedding_vector': '内容向量（64维）'
}
```

#### 4. info_token.csv - 词向量表

```python
{
    'token': '词/短语',
    'embedding_vector': '64维语义向量（空格分隔）',
    'frequency': '词频'
}
```

**重要性**：用于计算话题之间的语义相似度（余弦相似度），量化"话题跨度"（Topic Span）。

### 数据清洗与处理流程

#### 阶段1：初步清洗（clean1.py）
```python
- 去除重复记录
- 处理缺失值（NA）
- 统一编码格式（UTF-8）
- 验证时间戳合法性
```

#### 阶段2：特征工程（clean2_transform.py）
```python
- 提取时间特征：hour, weekday, month
- 计算用户活跃度指标：Active Ratio = 有效互动数 / 曝光数
- 计算内容热度指标：Weighted Likes = 点赞 * 1 + 评论 * 2 + 感谢 * 3
- 解析话题标签列表
```

#### 阶段3：向量标准化（clean3_parquet.py）
```python
- 将 embedding_vector 字符串转换为 numpy 数组
- 标准化向量长度（L2归一化）
- 计算话题对之间的余弦相似度矩阵
- 存储为 Parquet 格式以提高读取效率
```

#### 阶段4：安全备份（clean4_safe.py）
```python
- 创建 data_backup/ 目录
- 备份原始 CSV 文件
- 生成清洗报告（cleaning_report.csv）
- 记录每步的数据丢失率
```

---

## 🔬 研究框架

### 三大核心路径分析

本研究通过三条独立但相互印证的分析路径，验证"伪博学"现象。

#### Path A：话题跨度的停滞（Stagnation of Topic Span）

**研究假设**：尽管高关注用户连接了更多话题节点，但这些节点的语义异质性并未显著提升（同质化扩张）。

**核心指标**：
- **Topic Span Score**：基于 Word2Vec 语义向量计算的平均余弦距离

```python
Topic Span_i = 1/N * Σ_{j=1}^{N} (1 - CosineSimilarity(Embedding(Topic_j), Embedding(Topic_center)))
```

**数据对比**：
- **高关注组**（Top 25%，关注数 > 500）
- **低关注组**（Bottom 25%，关注数 < 10）

**关键发现**：
- ✅ 两组用户的 Topic Span 分布**高度重合**（K-S检验 p > 0.05）
- ✅ 高关注组倾向于在同一领域内增加关注（如：NBA → 足球 → 詹姆斯）
- ✅ 真正的跨领域跳跃（体育 → 哲学）非常罕见

**可视化**：`figures/path_a_span_dist.png`

---

#### Path B：算法的囚笼效应（Algorithmic Cage Effect）

**研究假设**：用户的兴趣越发散（Span 越高），算法推荐的内容偏离其关注列表的程度就越严重（KL Divergence 越高）。

**核心指标**：
- **KL Divergence**：算法推荐分布与用户关注分布的差异度

```python
KL(Recommendation || Following) = Σ_x P_rec(x) * log(P_rec(x) / P_follow(x))
```

**回归模型**：
```python
KL_divergence = α + β * Topic_Span + γ * User_Activity + ε
```

**关键发现**：
- ✅ β > 0 且显著（p < 0.001）：正相关成立
- ✅ **越试图跨界的用户，越会被算法关进更严密的笼子里**
- ✅ 推荐算法通过最大化短期反馈（CTR），系统性地过滤掉用户探索新领域的"噪音"

**可视化**：`figures/path_b_algo_cage.png`

---

#### Path C：关注的通货膨胀与活跃度坍缩（Inflation of Following vs. Collapse of Activity）

**研究假设**：用户关注话题数与活跃关注比呈现幂律衰减关系，证实"装饰性关注"（Ornamental Following）现象。

**核心指标**：
- **Active Ratio**：活跃关注比 = 实际互动的话题数 / 关注的话题总数

```python
Active Ratio_i = |{topics: user_i 实际与该话题的内容产生交互}| / |{topics: user_i 关注}|
```

**幂律模型**：
```python
Active Ratio = a * (Num_Following)^b
其中 b < -0.5，表现为明显的幂律衰减
```

**关键发现**：
- ✅ 低关注用户（<10个话题）：Active Ratio 在 20%-50%
- ✅ 高关注用户（>1000个话题）：Active Ratio 降至 0.1%-1%
- ✅ 绝大多数高关注数用户表现出"收藏夹吃灰"的行为模式
- ✅ 单纯使用"关注数"作为衡量用户兴趣广度的指标存在严重的**幸存者偏差**

**可视化**：`figures/path_c_active_ratio.png`

---

### 理论模型："算法中介下的兴趣折叠"理论

基于三大路径的实证结果，我们提出以下理论框架：

#### 1. 表象与真相
社交媒体制造了一种"连接无限知识"的幻觉（高关注数），但实际的消费行为（点击）依然受制于人类有限的**认知带宽（Cognitive Bandwidth）**。

**数学表达**：
```
Effective Cognitive Bandwidth = min(Cognitive Capacity, Attention Span)
实际消费的内容集 ⊆ {所有关注的内容} ∩ {认知带宽内可处理的内容}
```

#### 2. 算法的保守性
推荐算法在本质上是**保守（Conservative）**的。它通过最大化短期反馈（点击率），系统性地过滤掉了用户探索新领域的"噪音"。

**算法目标函数（简化版）**：
```python
Maximize: Σ_i Σ_j w_{i,j} * P(click | user_i, item_j)
Subject to: P(click) 基于历史行为预测，倾向于收敛至用户最容易产生交互的垂直领域
```

#### 3. 信息茧房的共谋
信息茧房不仅是用户选择性接触的结果（Self-Selection），更是算法基于效率逻辑进行**主动剪裁（Active Pruning）**的产物。

**共谋机制**：
```
用户倾向：倾向于接收与既有观点一致的信息（确认偏误）
↓
算法强化：预测一致性信息的点击率更高 → 更多推荐一致性信息
↓
结果：算法并没有拓展用户的视界，而是在高效地"提纯"用户的偏见
```

---

## 🛠️ 方法论

### 技术栈

| 类别 | 工具/库 | 版本 | 用途 |
|------|---------|------|------|
| **编程语言** | Python | 3.9+ | 主要开发语言 |
| **数据处理** | Pandas | 2.0+ | 数据清洗与转换 |
| **数值计算** | NumPy | 1.24+ | 向量化计算 |
| **机器学习** | Scikit-learn | 1.3+ | TSNE降维、聚类 |
| **深度学习** | PyTorch | 2.0+ | Dual-GPU加速 |
| **自然语言处理** | Gensim | 4.3+ | Word2Vec向量计算 |
| **可视化** | Matplotlib | 3.7+ | 基础绘图 |
| **可视化** | Seaborn | 0.12+ | 高级统计图表 |
| **图神经网络** | DGL / PyG | 最新版 | 异质图建模（计划中） |

### 核心算法详解

#### 1. Word2Vec 语义相似度计算

用于量化话题之间的语义距离，计算 Topic Span Score。

```python
from gensim.models import Word2Vec
from sklearn.metrics.pairwise import cosine_similarity

# 1. 加载预训练的词向量（64维）
model = Word2Vec.load('zhihu_word2vec.model')

# 2. 计算两个话题的语义相似度
def topic_similarity(topic1, topic2):
    vec1 = model.wv[topic1]
    vec2 = model.wv[topic2]
    return cosine_similarity([vec1], [vec2])[0][0]

# 3. 计算用户的话题跨度
def calc_topic_span(user_topics):
    center = np.mean([model.wv[t] for t in user_topics], axis=0)
    spans = []
    for topic in user_topics:
        similarity = cosine_similarity([model.wv[topic]], [center])[0][0]
        spans.append(1 - similarity)  # 距离 = 1 - 相似度
    return np.mean(spans)
```

#### 2. t-SNE 降维可视化

将高维的用户 Embedding（64维）投影到二维平面，观察用户群体的分布模式。

```python
from sklearn.manifold import TSNE
import matplotlib.pyplot as plt

# 参数说明：
# - n_components=2: 降维到2D
# - perplexity=30: 控制局部/全局平衡（5-50之间）
# - n_iter=1000: 优化迭代次数
# - random_state=42: 可复现性
tsne = TSNE(n_components=2, perplexity=30, n_iter=1000, random_state=42)
embeddings_2d = tsne.fit_transform(user_embeddings)

plt.scatter(embeddings_2d[:, 0], embeddings_2d[:, 1], c=user_labels)
plt.title("User Clustering in 2D Semantic Space (t-SNE)")
plt.show()
```

**可视化**：`output/2_token_tsne.png`

#### 3. KL Divergence（相对熵）计算

量化算法推荐分布与用户关注分布的差异度。

```python
import numpy as np
from scipy.stats import entropy

def calc_kl_divergence(p, q):
    """
    计算KL散度 KL(p || q)
    p: 算法推荐分布（用户实际点击的话题分布）
    q: 用户关注分布（用户关注的话题分布）
    """
    # 添加小常数避免 log(0)
    p = p + 1e-10
    q = q + 1e-10
    return entropy(p, q)

# 示例：对单个用户计算
rec_distribution = np.array([0.3, 0.5, 0.15, 0.05])  # 算法推荐的话题分布
follow_distribution = np.array([0.25, 0.25, 0.25, 0.25])  # 用户关注的话题分布
kl_div = calc_kl_divergence(rec_distribution, follow_distribution)
```

#### 4. HHI 指数（赫芬达尔-赫希曼指数）

量化用户的兴趣集中度（极化程度）。

```python
def calc_hhi(distribution):
    """
    HHI = Σ p_i^2
    p_i: 用户在第i个话题上的交互占比
    """
    normalized_dist = distribution / np.sum(distribution)
    hhi = np.sum(normalized_dist ** 2)
    return hhi

# HHI 解释：
# - HHI = 1: 完全集中（只在一个话题上交互）
# - HHI = 1/N: 完全分散（均匀分布在N个话题上）
# - HHI 越高，极化程度越高
```

#### 5. Dual-GPU 加速计算

利用 PyTorch 的 DistributedDataParallel (DDP) 进行大规模向量相似度计算。

```python
import torch
import torch.distributed as dist

# 初始化多GPU环境
dist.init_process_group(backend='nccl')

# 将数据分片到不同GPU
device_id = dist.get_rank()
embedding_tensor = torch.from_numpy(embeddings).to(device_id)

# 矩阵乘法计算余弦相似度（GPU加速）
similarity_matrix = torch.mm(
    F.normalize(embedding_tensor, p=2, dim=1),
    F.normalize(embedding_tensor, p=2, dim=1).T
)

# 计算时间对比：
# - 单CPU（16核）：计算53.8万用户的相似度约需 48 小时
# - 双GPU：计算时间缩短至 3-4 小时（加速比约 12x）
```

---

## 📊 项目结构

```
zhihurec_datascience/
│
├── README.md                          # 本文档
├── Research_Findings_Summary.md      # 研究发现综述（论文摘要）
├── causal_inference_plan.md           # 因果推断计划（反事实模拟设计）
├── download_data.sh                  # 数据下载脚本
├── run_background.sh                 # 后台运行脚本
│
├── data/                              # 数据目录（原始数据）
│   ├── info_user.csv
│   ├── info_answer.csv
│   ├── info_question.csv
│   ├── info_topic.csv
│   ├── info_token.csv
│   ├── inter_impression.csv
│   └── inter_query.csv
│
├── data_backup/                       # 数据备份目录
│   ├── info_user.csv
│   ├── info_answer.csv
│   ├── ...（所有原始CSV的备份）
│
├── src/                               # 源代码目录
│   ├── 1_initial_analysis.py         # 初始数据分析
│   ├── 2_refined_vis.py               # 精细化可视化
│   ├── 3_stylized_facts.py           # 风格化事实验证（三大路径）
│   ├── 4_refined_vis_suite.py        # 完整可视化套件
│   ├── 5_stat_verification.py         # 统计显著性检验
│   ├── 6_data_exploration_advanced.py # 高级数据探索
│   ├── 7_advanced_metrics_gpu.py     # GPU加速的高级指标计算
│   ├── 7_advanced_metrics.py         # CPU版本的高级指标计算
│   ├── 8_visualize_results.py        # 结果可视化汇总
│   ├── data_loader.py                # 数据加载器（支持分块读取）
│   ├── utils.py                      # 工具函数集合
│   ├── generate_preview.py            # 生成数据预览
│   ├── add_headers_permanently.py    # 为CSV添加表头
│   └── visualize_zhihurec.py         # 核心可视化脚本
│
├── input/                             # 研究计划与笔记
│   ├── final_research_plan.md        # 最终研究计划
│   ├── data_analysis_plan.md         # 数据分析计划
│   ├── feasibility_analysis_abc.md   # 可行性分析（A/B/C路径）
│   ├── 数据特点.md                   # 数据集特点总结
│   ├── 与课程的结合.md               # 与课程大纲的对应关系
│   └── ...（其他研究笔记）
│
├── output/                            # 可视化输出
│   ├── 1_user_rose.png               # 用户能力雷达图
│   ├── 2_token_tsne.png              # 词向量t-SNE降维图
│   ├── 3_activity_heatmap.png        # 用户活跃时间热力图
│   ├── 4_like_dist.png               # 回答点赞长尾分布
│   ├── 5_device.png                  # 用户设备分布
│   └── ...
│
├── figures/                           # 论文图表
│   ├── path_a_span_dist.png          # Path A：话题跨度分布
│   ├── path_b_algo_cage.png          # Path B：算法囚笼效应
│   ├── path_c_active_ratio.png       # Path C：活跃度坍缩
│   ├── 5_stylized_fact_refined.png   # 风格化事实汇总
│   ├── 5a_stylized_distributions.png # 三大分布对比
│   └── 5b_stylized_relationship.png  # 关键关系可视化
│
└── logs/                              # 运行日志
    ├── calc_metrics.log              # 指标计算日志
    └── ...
```

---

## ✅ 当前进度

### 已完成任务

#### Phase 1: 数据获取与清洗（2025-12-15 ~ 2025-12-20）

- [x] **数据下载**：完成 ZhihuRec-100M 数据集下载（60GB+）
- [x] **数据清洗**：
  - [x] clean1.py：去除重复、处理缺失值
  - [x] clean2.py：特征工程（时间特征、活跃度指标）
  - [x] clean3.py：向量标准化、Parquet转换
  - [x] clean4.py：数据备份、清洗报告生成
- [x] **数据验证**：生成清洗报告，数据丢失率 < 5%

#### Phase 2: 探索性数据分析（2025-12-20 ~ 2025-12-22）

- [x] **初始分析**（1_initial_analysis.py）：
  - [x] 用户基本统计（538,622活跃用户）
  - [x] 内容分布（100万回答）
  - [x] 交互模式（1亿曝光记录）
- [x] **可视化套件**（visualize_zhihurec.py）：
  - [x] 用户能力雷达图（output/1_user_rose.png）
  - [x] 词向量t-SNE降维（output/2_token_tsne.png）
  - [x] 活跃时间热力图（output/3_activity_heatmap.png）
  - [x] 点赞长尾分布（output/4_like_dist.png）
  - [x] 设备分布（output/5_device.png）

#### Phase 3: 风格化事实验证（2025-12-22 ~ 2025-12-24）

- [x] **Path A - 话题跨度停滞**：
  - [x] 计算 Topic Span Score（基于Word2Vec）
  - [x] 高关注组 vs 低关注组对比
  - [x] K-S检验验证分布差异
  - [x] 可视化：figures/path_a_span_dist.png
  - [x] 结论：同质化扩张现象确认

- [x] **Path B - 算法囚笼效应**：
  - [x] 计算KL Divergence（推荐分布 vs 关注分布）
  - [x] 回归分析验证相关性
  - [x] 可视化：figures/path_b_algo_cage.png
  - [x] 结论：算法遏制效应确认（β > 0, p < 0.001）

- [x] **Path C - 关注通货膨胀**：
  - [x] 计算 Active Ratio（活跃关注比）
  - [x] 幂律模型拟合（Power Law Fit）
  - [x] 可视化：figures/path_c_active_ratio.png
  - [x] 结论：装饰性关注现象确认

#### Phase 4: 研究总结与理论升华（2025-12-24）

- [x] **撰写研究发现综述**（Research_Findings_Summary.md）：
  - [x] 三大路径的实证结果总结
  - [x] 提出"算法中介下的兴趣折叠"理论
  - [x] 理论意义与现实启示
- [x] **完成可视化套件升级**（4_refined_vis_suite.py）：
  - [x] 学术级图表（论文发表质量）
  - [x] 中文支持（SimHei字体）
  - [x] 保存高分辨率图像（300 DPI）

---

### 进行中任务

#### Phase 5: 高级指标计算与反事实模拟（2025-12-25 ~ 进行中）

- [🚀] **高级指标计算**（7_advanced_metrics_gpu.py）：
  - [x] Dual-GPU 加速框架搭建
  - [x] 用户-话题交互矩阵构建（稀疏矩阵）
  - [x] 模块度（Modularity）计算
  - [ ] 度中心性（Degree Centrality）计算
  - [ ] 群聚系数（Clustering Coefficient）计算
  - [ ] 网络可视化（NetworkX + Plotly）

- [🚀] **因果推断实验设计**（causal_inference_plan.md）：
  - [x] 虚拟RCT框架设计
  - [x] 实验条件定义（T0, T1, T2）
  - [ ] Agent建模（基于GNN的User Embedding）
  - [ ] 模拟环境搭建（30天演化周期）
  - [ ] 结果指标定义（HHI, CTR, 留存率）

**当前状态**：
- 高级指标计算脚本已启动（Dual-GPU），预计完成时间：2025-12-27
- 反事实模拟实验设计文档已完成，等待Agent模型训练

---

### 待完成任务

#### Phase 6: 反事实模拟实验（2025-12-28 ~ 2026-01-05）

- [ ] **用户建模**（User Modeling）：
  - [ ] 特征工程：构建用户画像向量
  - [ ] 模型训练：DeepFM 或 LightGCN（预测 P(click | user, item)）
  - [ ] 模型校准：确保预测CTR分布与真实数据一致

- [ ] **虚拟RCT执行**：
  - [ ] 初始化：加载5,000个核心Agents和初始Item Pool
  - [ ] 循环（30轮/天）：
    - [ ] Step 1: 根据T0/T1/T2策略生成推荐列表
    - [ ] Step 2: Agent根据User Model决定是否点击
    - [ ] Step 3: 记录Log，更新Agent历史状态
  - [ ] 蒙特卡洛：每种Treatment重复运行50次

#### Phase 7: 因果推断与分析（2026-01-06 ~ 2026-01-10）

- [ ] **因果效应估计**：
  - [ ] 计算ATE（Average Treatment Effect）
  - [ ] 回归分析：Y = α + β₁T₁ + β₂T₂ + γX + ε
  - [ ] 异质性分析：T × Elite交互项

- [ ] **结果可视化**：
  - [ ] 不同Treatment下极化指数随时间变化趋势图
  - [ ] KOL vs 普通用户的反应差异对比
  - [ ] "倒U型曲线"可视化（多样性 vs 活跃度）

#### Phase 8: 论文撰写与答辩准备（2026-01-11 ~ 2026-01-20）

- [ ] **撰写学术论文**（目标：Computational Social Science期刊）：
  - [ ] Introduction：研究问题与贡献
  - [ ] Related Work：信息茧房、算法治理、计算社会科学
  - [ ] Methodology：数据、指标、实验设计
  - [ ] Results：三大路径 + 反事实模拟
  - [ ] Discussion：理论升华、政策建议、局限性
  - [ ] Conclusion：总结与未来工作

- [ ] **期末报告**（数据科学导论课程）：
  - [ ] 按课程大纲组织结构
  - [ ] 明确标注与课程知识点的对应关系
  - [ ] 准备答辩PPT和演讲稿

---

## 📈 主要研究发现

### 1. 装饰性关注现象（Ornamental Following）

**发现**：用户的"关注数"与"实际互动数"之间存在巨大的鸿沟。

**数据证据**：
- 高关注用户（>1000话题）的活跃关注比仅为 **0.1%-1%**
- 低关注用户（<10话题）的活跃关注比为 **20%-50%**
- 两者相差 **20-50倍**

**理论解释**：
用户通过"关注"行为构建了一个"理想自我"的形象（看起来博学），但实际消费行为受限于认知带宽，只能处理少量信息。这种断裂导致了"虚假的博学"现象。

**现实意义**：
- 对于平台运营：**关注数 ≠ 活跃度**，需优化用户画像算法
- 对于内容创作者：高关注数并不意味着高触达率
- 对于用户教育：鼓励"质量关注"而非"数量关注"

---

### 2. 同质化扩张机制（Homogeneous Expansion）

**发现**：用户倾向于在同一领域内增加关注，而非跨越领域壁垒。

**数据证据**：
- 高关注组与低关注组的 Topic Span Score 分布**高度重合**（K-S检验 p > 0.05）
- 典型路径：NBA → 足球 → 詹姆斯（仍在体育领域）
- 跨领域跳跃（体育 → 哲学）极其罕见（<1%）

**理论解释**：
- **认知惯性**：用户更愿意接收与既有知识框架一致的信息
- **算法强化**：推荐系统基于历史行为预测，倾向于推荐相似内容
- **标签体系**：话题标签本身的层次结构（体育 → 篮球 → NBA）引导了同质化

**现实意义**：
- 驳斥了"互联网拓展认知边界"的乐观假设
- 揭示了"博学"的幻觉机制

---

### 3. 算法遏制效应（Algorithmic Suppression）

**发现**：用户的兴趣越发散，算法推荐的内容偏离其关注列表的程度就越严重。

**数据证据**：
- **回归结果**：KL_divergence = α + 0.342 × Topic_Span + ε
- **显著性**：p < 0.001，β系数高度显著
- **效应量**：Topic Span 每增加1个标准差，KL Divergence增加0.23个标准差

**理论解释**：
推荐算法的目标函数（通常是CTR或时长）倾向于收敛至用户最容易产生交互的垂直领域。当用户试图表现出"跨界"兴趣时，算法判定这些分散的兴趣点难以预测或转化率低，从而倾向于"强行修正"推荐流，将其拉回至更窄的热门领域。

**现实意义**：
- 算法并非"中立的连接者"，而是"保守的守门人"
- 用户的主动跨界尝试被系统性地"纠正"回舒适区
- 信息茧房的形成是算法与用户偏好"共谋"的结果

---

### 4. 认知带宽限制（Cognitive Bandwidth Constraint）

**发现**：人类的认知能力无法处理无限的信息，推荐算法实际上是在"提纯"用户的有效注意力。

**数据证据**：
- 每个用户平均每天只与 **3-5个话题** 产生深度交互
- 即使推荐系统提供了 **50-100个话题**，用户的实际选择极为有限
- 用户的新话题采纳率（首次点击的新话题）仅为 **2%-5%**

**理论解释**：
```
Effective Cognitive Bandwidth ≈ 7±2 (米勒定律)
实际消费的内容集 ⊆ {所有推荐的内容} ∩ {认知带宽内可处理的内容}
```

推荐算法的"保守性"实际上是对人类认知局限的一种**技术适应**。

**现实意义**：
- 算法治理的目标不应该是"无限拓展"，而是"优化配置"
- 需要平衡"多样性"与"可处理性"
- 认知负担是算法治理的边界

---

## 🎯 预期目标

### 短期目标（1-2周）

1. **完成高级指标计算**
   - 完成Dual-GPU加速的网络分析
   - 计算模块度、度中心性、群聚系数
   - 生成网络可视化图表

2. **完成User Modeling**
   - 训练DeepFM模型预测点击率
   - 校准模型，确保预测CTR分布与真实数据一致
   - 提取用户Embedding作为Agent的"偏好基因"

### 中期目标（3-4周）

3. **完成反事实模拟实验**
   - 搭建虚拟RCT环境
   - 运行T0/T1/T2三组实验（每组50次重复）
   - 生成模拟数据（约10GB）

4. **完成因果推断分析**
   - 计算ATE（Average Treatment Effect）
   - 进行多元回归和异质性分析
   - 验证"倒U型曲线"假设（多样性 vs 活跃度）

### 长期目标（5-8周）

5. **撰写高质量学术论文**
   - 目标期刊：Computational Social Science, Social Networks, 或 CHI
   - 论文结构符合CSS领域标准
   - 包含完整的理论框架、实证分析、反事实模拟

6. **完成期末大作业（数据科学导论课程）**
   - 按照课程大纲组织报告结构
   - 明确标注与课程知识点的对应关系
   - 准备答辩PPT，目标成绩：A+

7. **提供政策建议**
   - 为知乎等知识社区提供算法治理策略
   - 推荐"温和的公约数策略"而非"激进的多元化"
   - 建议引入"认知负担指数"作为推荐算法的约束条件

---

## 📚 参考文献

### 理论基础

1. **信息茧房理论**
   - Sunstein, C. R. (2001). *Republic.com*. Princeton University Press.
   - Pariser, E. (2011). *The Filter Bubble: What the Internet Is Hiding from You*. Penguin Press.

2. **社会网络理论**
   - Granovetter, M. S. (1973). "The Strength of Weak Ties". *American Journal of Sociology*, 78(6), 1360-1380.
   - Watts, D. J. (2002). *Six Degrees: The Science of a Connected Age*. W. W. Norton & Company.

3. **有限理性与认知负担**
   - Simon, H. A. (1955). "A Behavioral Model of Rational Choice". *The Quarterly Journal of Economics*, 69(1), 99-118.
   - Miller, G. A. (1956). "The Magical Number Seven, Plus or Minus Two". *Psychological Review*, 63(2), 81-97.

### 方法论文献

4. **因果推断**
   - Imbens, G. W., & Rubin, D. B. (2015). *Causal Inference for Statistics, Social, and Biomedical Sciences*. Cambridge University Press.
   - Hernán, M. A., & Robins, J. M. (2020). *Causal Inference: What If*. Boca Raton: Chapman & Hall/CRC.

5. **计算社会科学**
   - Lazer, D., et al. (2009). "Life in the network: the coming age of computational social science". *Science*, 323(5915), 721.
   - Gomez Rodriguez, M., et al. (2021). "Recommendation systems as a source of algorithmic bias: A pitfall for recommender systems research". *RecSys*.

6. **反事实模拟**
   - Merton, R. K. (1968). "The Matthew Effect in Science". *Science*, 159(3810), 56-63.
   - Epstein, J. M., & Axtell, R. (1996). *Growing Artificial Societies: Social Science from the Bottom Up*. MIT Press.

---

## 🤝 贡献指南

### 如何运行代码

#### 环境配置

```bash
# 创建虚拟环境
conda create -n zhihurec python=3.9
conda activate zhihurec

# 安装依赖
pip install pandas numpy matplotlib seaborn scikit-learn gensim torch torchvision
pip install jupyter notebook tqdm
```

#### 数据准备

```bash
# 下载数据集（需提前申请权限）
cd zhihurec_datascience
bash download_data.sh

# 数据会自动下载到 data/ 目录
```

#### 运行分析脚本

```bash
# 1. 数据清洗（首次运行必须）
python src/clean1.py
python src/clean2.py
python src/clean3.py
python src/clean4.py

# 2. 初始分析
python src/1_initial_analysis.py

# 3. 风格化事实验证（三大路径）
python src/3_stylized_facts.py

# 4. 高级指标计算（需要GPU）
python src/7_advanced_metrics_gpu.py

# 5. 可视化结果
python src/visualize_zhihurec.py
```

#### 后台运行（长时间任务）

```bash
# 在后台运行高级指标计算
nohup python src/7_advanced_metrics_gpu.py > logs/calc_metrics.log 2>&1 &

# 查看日志
tail -f logs/calc_metrics.log
```

---

## 📧 联系方式

- **项目维护者**：Heke
- **邮箱**：[待补充]
- **项目地址**：[GitHub链接待补充]
- **学术用途**：本研究数据仅用于学术研究，请勿用于商业用途

---

## 📄 许可证

本项目采用 **MIT License** 开源协议。

---

## 🙏 致谢

- **ZhihuRec 数据集**：感谢数据集提供者
- **PyTorch 团队**：提供强大的深度学习框架
- **Scikit-learn 团队**：提供丰富的机器学习工具
- **季程远老师**：在数据科学导论课程中的指导

---

**最后更新**：2025-12-26
**文档版本**：v2.0
**项目状态**：🚀 进行中（Phase 5/8）
