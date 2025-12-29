# 断点回归分析实施计划

## 项目概述

基于ZhihuRec-100M数据集，实施三个断点回归分析方案：
1. **方案一（主）**："优秀回答者"标签的模糊断点回归（Fuzzy RDD）
2. **方案二（副）**：5.12十周年时间断点回归（RDiT）
3. **方案五（补充）**：千/万粉认知阈值断点回归（Sharp RDD）

## 数据规模

| 数据表 | 大小 | 记录数 | 用途 |
|--------|------|--------|------|
| info_author.csv | 3.1MB | 240,956 | 优秀回答者标签、粉丝数 |
| info_user.csv | 135MB | 798,086 | 总获赞数、关注数 |
| inter_impression.csv | 2.6GB | 99,978,523 | 曝光-点击记录（结局变量） |
| inter_query.csv | 111MB | 3,899,553 | 搜索记录（时间序列） |

## 技术栈

- Python 3.10
- Pandas 2.3.3
- NumPy 2.2.6
- Statsmodels 0.14.6
- rdrobust 1.3.0
- Matplotlib 3.10.8
- Seaborn 0.13.2
- PyArrow 22.0.0
- Dask 2025.12.0

## 实施阶段

### 阶段一：数据探索与断点探测（1-2天）

#### 任务1.1：优秀回答者标签分布分析
- 读取`info_author.csv`
- 统计`isExcellentAnswerer`的分布
- 计算不同获赞数区间的优秀率
- **输出**：`output/rdd_figures/fig1_excellent_rate_distribution.png`

#### 任务1.2：时间序列特征分析
- 提取`inter_impression.csv`和`inter_query.csv`的时间戳
- 聚合到小时级别，绘制流量趋势
- 标记5.12 14:28时刻
- **输出**：`output/rdd_figures/fig2_time_trend.png`

#### 任务1.3：千/万粉阈值分析
- 统计粉丝数分布
- 计算999、1000、9999、10000附近的样本密度
- **输出**：`output/rdd_figures/fig3_follower_distribution.png`

### 阶段二：方案一实施 - 优秀回答者Fuzzy RDD（3-4天）

#### 步骤2.1：数据准备
- 合并`info_author.csv`和`info_user.csv`
- 计算每位作者的平均曝光量和CTR
- 构建分析数据集
- **输出**：`output/rdd_results/author_level_metrics.parquet`

#### 步骤2.2：断点探测
- McCrary密度检验
- 绘制优秀率随获赞数变化曲线
- 识别断点位置
- **输出**：`output/rdd_figures/fig4_cutoff_detection.png`

#### 步骤2.3：Fuzzy RDD估计
- 第一阶段：估计处理概率
- 第二阶段：2SLS估计因果效应
- **输出**：`output/rdd_results/rdd1_estimation_results.txt`

#### 步骤2.4：稳健性检验
- 带宽敏感性分析
- 阶数敏感性（线性/二次）
- 协变量平衡检验
- Donut空洞检验
- **输出**：`output/rdd_figures/fig5_robustness_checks.png`

### 阶段三：方案二实施 - 5.12十周年RDiT（2-3天）

#### 步骤3.1：时间序列准备
- 时间戳转换和相对时间计算
- 限制在断点前后±3天
- **输出**：`output/rdd_results/time_series_data.parquet`

#### 步骤3.2：结局变量构建
- 语义偏移指标（地震相关话题占比）
- 情绪反馈指标（CTR、互动深度）
- **输出**：`output/rdd_results/outcome_variables.parquet`

#### 步骤3.3：RDiT估计
- 局部线性回归（不同带宽）
- 事件研究分析
- **输出**：`output/rdd_results/rdit2_estimation_results.txt`

#### 步骤3.4：可视化
- 时间断点回归图
- 事件研究图
- 语义偏移变化图
- **输出**：`output/rdd_figures/fig6_rdit_analysis.png`

### 阶段四：方案五实施 - 千/万粉Sharp RDD（2天）

#### 步骤4.1：数据准备
- 提取粉丝数数据
- 计算作者级CTR
- **输出**：`output/rdd_results/follower_threshold_data.parquet`

#### 步骤4.2：RDD估计
- Sharp RDD估计（1000和10000两个断点）
- 局部多项式回归拟合
- **输出**：`output/rdd_results/rdd5_estimation_results.txt`

#### 步骤4.3：可视化
- CTR随粉丝数变化图
- 标注关键阈值点
- **输出**：`output/rdd_figures/fig7_follower_threshold_rdd.png`

### 阶段五：结果整合与报告撰写（2-3天）

#### 任务5.1：结果汇总
- 三方案结果对比表
- 稳健性检验汇总表
- **输出**：`output/rdd_results/comprehensive_summary.csv`

#### 任务5.2：理论对话
- 算法身份认证的因果效应
- 集体记忆的数字构建
- 数字声望的认知阈值

#### 任务5.3：报告撰写
- 完整的研究报告
- 包含理论框架、实证结果、稳健性检验
- **输出**：`output/RDD_analysis_report.md`

## 文件结构

```
zhihurec_datascience/
├── src/
│   ├── rdd/
│   │   ├── rdd_data_prep.py          # RDD数据准备
│   │   ├── rdd_analysis_1.py         # 方案一：优秀回答者RDD
│   │   ├── rdd_analysis_2.py         # 方案二：5.12 RDiT
│   │   ├── rdd_analysis_5.py         # 方案五：千/万粉RDD
│   │   ├── rdd_robustness.py         # 稳健性检验
│   │   └── visualize_rdd.py          # RDD可视化
├── output/
│   ├── rdd_figures/                   # RDD图表（9-10张）
│   └── rdd_results/                   # RDD结果表（2-3张）
└── logs/
    └── rdd_analysis.log               # 运行日志
```

## 预期成果

### 可视化成果（9-10张图）
1. 优秀回答者概率分布图
2. 方案一RDD断点图
3. 方案一稳健性检验图（带宽敏感性）
4. 方案一时间流量趋势图
5. 方案二RDiT断点图
6. 方案二事件研究图
7. 方案二语义偏移图
8. 方案五千/万粉断点图
9. 三个方案的综合对比图

### 表格成果（2-3张表）
1. 断点回归结果汇总表
2. 稳健性检验汇总表
3. 协变量平衡检验表

### 论文成果
- 一篇高质量的断点回归分析报告
- 适合投递计算社会科学期刊
- 可作为期末大作业提交

## 时间规划

- **阶段一**（数据探索）：1-2天
- **阶段二**（方案一）：3-4天
- **阶段三**（方案二）：2-3天
- **阶段四**（方案五）：2天
- **阶段五**（整合报告）：2-3天

**总计：10-14天**

## 重要注意事项

### 1. 内存管理
- `inter_impression.csv`（2.6GB）必须分块读取
- 使用`Dask`或`PyArrow`进行大数据处理
- 中间结果保存为Parquet格式

### 2. 计算效率
- GPU加速：用于大规模矩阵计算
- 并行处理：使用`joblib`或`multiprocessing`
- 预计算：提前计算用户级/作者级指标

### 3. 统计严谨性
- 必须进行McCrary密度检验
- 必须进行协变量平衡检验
- 必须进行带宽敏感性分析
- 必须使用聚类稳健标准误

### 4. 可视化标准
- 使用中文字体（SimHei）
- 图表分辨率300 DPI
- 样式：`seaborn-v0_8-whitegrid`
- 配色：学术期刊标准

## 环境配置

```bash
# 激活虚拟环境
conda activate data

# 安装依赖
pip install rdrobust causalml linearmodels statsmodels pyarrow dask

# 验证安装
python -c "import rdrobust; print('rdrobust:', rdrobust.__version__)"
python -c "import statsmodels; print('statsmodels:', statsmodels.__version__)"
```

## 快速开始

```bash
# 进入项目目录
cd /mnt/drive2/heke/zhihurec_datascience

# 运行数据探索
python src/rdd/rdd_data_prep.py

# 运行方案一分析
python src/rdd/rdd_analysis_1.py

# 运行方案二分析
python src/rdd/rdd_analysis_2.py

# 运行方案五分析
python src/rdd/rdd_analysis_5.py

# 生成可视化
python src/rdd/visualize_rdd.py
```

---

**创建时间**：2025-12-28
**最后更新**：2025-12-28
**状态**：待实施
