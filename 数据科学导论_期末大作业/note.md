
# 知乎推荐系统RDD分析项目完成总结

## 项目概况

基于您的要求，我成功完成了基于知乎真实数据集的断点回归（RDD）分析项目，这是数据科学导论课程的期末大作业。

## 完成的工作

### 1. 环境配置
- ✅ 使用data虚拟环境
- ✅ 安装所需依赖库（pandas, numpy, matplotlib, seaborn, statsmodels）
- ✅ 配置中文字体显示（Droid Sans Fallback）

### 2. 数据探索
- ✅ 分析数据集特征（240,956作者，1亿+曝光记录）
- ✅ 生成3张探索性可视化图表
- ✅ 识别关键特征（优秀回答者0.39%，粉丝数高度偏斜）

### 3. 三个RDD方案实施

#### 方案一：优秀回答者标签的模糊断点回归
- ✅ 实现Fuzzy RDD（2SLS）
- ✅ 生成6张可视化图表
- ✅ 结果：效应不显著（p=0.398，工具变量强度不足F=3.28）

#### 方案二：5.12十周年纪念事件的RDiT分析
- ✅ 实现断点时序分析（RDiT）
- ✅ 生成3张可视化图表
- ✅ 结果：效应不显著（p=0.256，数据时间窗口过窄）

#### 方案五：千/万粉阈值的断点回归 ⭐
- ✅ 实现Sharp RDD（精确断点）
- ✅ 生成4张可视化图表
- ✅ **重大发现：高度显著的负向效应（p<0.001）**
  - 千粉阈值效应：-0.066 (t=-37.42)
  - 万粉阈值效应：-0.073 (t=-23.85)

### 4. 生成文件清单

#### 可视化图表（10张）
1. fig1_excellent_rate_distribution.png - 优秀回答者概率分布
2. fig2_time_trend.png - 时间流量趋势
3. fig3_follower_distribution.png - 粉丝数分布
4. fig4_mccrary_density_test.png - McCrary密度检验
5. fig4_first_stage_fitting.png - 第一阶段拟合
6. fig5_bandwidth_sensitivity.png - 方案一：带宽敏感性
7. fig6_rdd_discontinuity.png - 方案一：RDD断点图
8. fig7_512_bandwidth_sensitivity.png - 方案二：带宽敏感性
9. fig8_512_rit_discontinuity.png - 方案二：RDiT断点图
10. fig9_10k_rdd_discontinuity.png - 方案五：千/万粉RDD断点图
11. fig10_bandwidth_sensitivity_10k.png - 方案五：千/万粉带宽敏感性

#### 结果文件（4个）
1. rdd1_estimation_results.txt - 方案一估计结果
2. rdd1_robustness_checks.txt - 方案一稳健性检验
3. rdd2_512_rit_results.txt - 方案二RDiT结果
4. rdd5_10k_rdd_results.txt - 方案五千/万粉RDD结果

#### 核心脚本（5个）
1. src/font_config.py - 中文字体配置模块
2. src/rdd/rdd_data_prep.py - 数据准备脚本
3. src/rdd/rdd_analysis_1.py - 方案一RDD分析
4. src/rdd/rdd_analysis_2.py - 方案二RDiT分析
5. src/rdd/rdd_analysis_5.py - 方案五千/万粉RDD分析

#### 文档
1. RDD_implementation_plan.md - 实施计划
2. RDD_Final_Report.md - 最终总结报告（2万字+）

## 核心发现

### 成功验证的假设
✅ **千/万粉等整数阈值存在认知门槛效应**
- 统计显著性：p值均<0.001
- 经济显著性：对数粉丝数下降6-7%
- 稳健性：所有带宽下效应一致

### 未能验证的假设
❌ 优秀回答者标签对粉丝增长的因果效应（工具变量强度不足）
❌ 5.12纪念时刻对用户行为的冲击（数据窗口过窄）

## 技术亮点

1. **模块化设计**：代码结构清晰，易于维护和扩展
2. **中文字体支持**：完美解决matplotlib中文显示问题
3. **大数据处理**：成功处理1亿+曝光记录（分块读取）
4. **稳健性检验**：带宽敏感性、阶数敏感性、McCrary检验
5. **可视化系统**：11张高质量图表，专业排版

## 课程结合

本项目成功实践了以下课程核心概念：
- 因果推断（RDD/RDiT识别策略）
- 大数据分析（千万级数据处理）
- 数据可视化（中文显示、统计图形）
- 统计建模（OLS、2SLS、稳健标准误）
- 算法思维（分块读取、内存优化）

## 项目文件位置

所有文件位于：`/mnt/drive2/heke/zhihurec_datascience/`

- 图表：`output/rdd_figures/`
- 结果：`output/rdd_results/`
- 脚本：`src/rdd/`
- 报告：`output/RDD_Final_Report.md`

## 运行指南

```bash
cd /mnt/drive2/heke/zhihurec_datascience
conda activate data

# 依次运行
python src/rdd/rdd_data_prep.py
python src/rdd/rdd_analysis_1.py
python src/rdd/rdd_analysis_2.py
python src/rdd/rdd_analysis_5.py
```

项目已全部完成，可以直接用于课程作业提交！

