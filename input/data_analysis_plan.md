# 知乎推荐数据集 (ZhihuRec) 高级分析计划

## 1. 项目结构与配置
- **代码存储**：`./src` (使用相对路径，便于迁移)
- **数据路径**：`./data`
- **输出路径**：`./figures` (高清图表输出)
- **可视化标准**：
    - 风格：顶刊级别 (Publication-Ready)，清晰、优雅。
    - 字体：解决中文显示问题，确保标签清晰。
    - 工具：Matplotlib, Seaborn (配合 SciencePlots 风格如果可用)。

## 2. 数据预处理策略
鉴于数据已基本清洗，重点在于格式转换和验证。
- **时间戳转换**：
    - `info_user.csv`: `register_time` -> datetime
    - `inter_impression.csv`: `impression_time` -> datetime
    - `info_answer.csv`: `create_time` -> datetime
    - `info_question.csv`: `create_time` -> datetime
- **数据验证**：检查转换后的时间跨度是否合理。

## 3. 初始关键指标分布分析 (EDA Phase 1)
目标：生成美赛 O 奖水平的精美图表。

### 3.1 流量与活跃度概览 (Temporal Analysis)
- **图表 1：全时段流量趋势图**
    - 内容：基于曝光 (`impression`) 的每小时/每日流量变化。
    - 形式：平滑折线图 (Line Plot) 或面积图 (Area Chart)。
    - 亮点：标注高峰时段，使用渐变色填充。

### 3.2 用户行为特征 (User Behavior)
- **图表 2：用户活跃度长尾分布 (Long-tail Distribution)**
    - 内容：用户曝光量 (Impressions) 和点击量 (Clicks) 的分布。
    - 形式：双对数坐标下的直方图或核密度估计 (KDE)。
    - 意义：展示大部分用户是沉默的，还是活跃的。

### 3.3 内容热度分布 (Content Popularity)
- **图表 3：回答热度指标相关性热力图**
    - 内容：点赞、收藏、评论、感谢数之间的相关性。
    - 形式：带注释的相关系数矩阵热力图 (Heatmap)。
    - 风格：冷暖色调对比，去除冗余的上三角。

- **图表 4：回答生命周期分布**
    - 内容：回答创建时间与获得曝光的时间差分布。
    - 形式：箱线图 (Boxplot) 或小提琴图 (Violin Plot)。

## 4. 后续高级分析 (待定)
- 用户分群 (Clustering)
- 点击率预测 (CTR Prediction)
