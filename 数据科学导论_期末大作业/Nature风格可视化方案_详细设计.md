# Nature风格可视化方案 - 详细设计文档
**创建时间**：2025年12月29日  
**目的**：为整数锚定效应研究提供专业的Nature风格可视化方案

---

## 一、总体设计理念

### 1.1 Nature期刊可视化标准

**核心原则**：
- ✅ 简洁清晰，一目了然
- ✅ 配色科学，使用Scientific配色方案
- ✅ 字体统一，英文使用Arial/Helvetica
- ✅ 线条分明，避免视觉混乱
- ✅ 标题和图例放在图内，便于单图使用

**技术规格**：
- 分辨率：300 DPI（印刷质量）
- 图片格式：SVG（矢量）+ PNG（位图）
- 字体大小：
  - 标题：12-14pt
  - 轴标签：10-11pt
  - 刻度标签：8-9pt
  - 图例：8-9pt
- 线条粗细：
  - 主要线条：1.0-1.5pt
  - 次要线条：0.5-0.8pt
  - 网格线：0.3pt

### 1.2 配色方案

使用Nature Publishing Group (NPG)官方配色：

```python
NATURE_COLORS = {
    'red': '#E64B35',        # 主要强调色1
    'blue': '#4DBBD5',       # 主要强调色2
    'green': '#00A087',      # 主要强调色3
    'purple': '#3C5488',     # 次要强调色1
    'orange': '#F39B7F',     # 次要强调色2
    'yellow': '#8491B4',     # 次要强调色3
    'pink': '#91D1C2',       # 辅助色
    'gray': '#7E6148',       # 中性色
    'dark_gray': '#666666',   # 次要元素
    'light_gray': '#CCCCCC'    # 网格线
}
```

### 1.3 Ubuntu中文处理方案

**方案A：使用系统中文字体（推荐）**
```python
# 尝试以下字体（按优先级）
fonts = [
    'Noto Sans CJK SC',      # Google开源字体
    'WenQuanYi Micro Hei',   # 文泉驿微米黑
    'WenQuanYi Zen Hei',      # 文泉驿正黑
    'SimHei',                 # 黑体
    'DejaVu Sans'              # 后备字体
]
```

**方案B：使用英文标签+中文图注（备选）**
- 图表内使用英文标签（避免字体问题）
- 图注（caption）使用中文说明

**方案C：使用PathText（SVG专用）**
- 将中文文本转换为SVG路径
- 完全避免字体依赖

---

## 二、可视化清单（12张图表）

### 图1：整数门槛效应总览（Overview of Integer Threshold Effects）

**类型**：散点图 + 误差条  
**数据**：mechanism9_integer_threshold_results.csv  
**优先级**：⭐⭐⭐⭐⭐（核心图表）

**内容**：
- X轴：门槛值（对数尺度）
- Y轴：效应大小（effect）
- 误差条：标准误（SE）
- 颜色编码：显著性（红色显著，蓝色不显著）
- 形状编码：门槛类型（不同形状）

**Nature风格要素**：
- 使用对数X轴展示大范围门槛（500-200000）
- 显著性用颜色区分（p<0.05红色，p>=0.05蓝色）
- 添加零参考线（黑色虚线）
- 简洁的网格线（仅Y轴）

**尺寸**：单栏（89mm）或1.5栏（120mm）

---

### 图2：不同类型门槛的效应分布（Distribution of Effects by Threshold Type）

**类型**：箱线图 + 小提琴图组合  
**数据**：mechanism9_integer_threshold_results.csv  
**优先级**：⭐⭐⭐⭐⭐（核心图表）

**内容**：
- X轴：6种门槛类型（symbolic_integer, decimal_integer, hundred_integer, thousand_integer, ten_thousand_integer, random_non_integer）
- Y轴：效应大小（effect）
- 箱线图：显示中位数、四分位数、离群值
- 小提琴图：显示密度分布

**Nature风格要素**：
- 每种类型使用不同颜色（NPG配色）
- 半透明填充，便于叠加
- 简洁的X轴标签（首字母缩写）
- 仅Y轴网格线

**尺寸**：单栏（89mm）

---

### 图3：500门槛详细RDD（Detailed RDD at 500 Threshold）

**类型**：散点图 + 局部回归 + 置信区间  
**数据**：output/results/author_traffic.parquet  
**优先级**：⭐⭐⭐⭐⭐（最大效应）

**内容**：
- X轴：粉丝数（400-600）
- Y轴：log_followers
- 散点：门槛附近的作者数据（半透明）
- 拟合线：门槛上下分别线性拟合（不同颜色）
- 95%置信区间：阴影区域
- 门槛线：黑色虚线标记500

**Nature风格要素**：
- 门槛左侧蓝色，右侧红色
- 半透明散点（alpha=0.3）避免重叠
- 清晰的断点标记
- 简洁的标题和图例

**尺寸**：单栏（89mm）

---

### 图4：1000和10000门槛对比（Comparison of 1K and 10K Thresholds）

**类型**：双RDD图（并排）  
**数据**：output/results/author_traffic.parquet  
**优先级**：⭐⭐⭐⭐（关键发现）

**内容**：
- 左子图：1000门槛RDD
- 右子图：10000门槛RDD
- 每个子图包含：散点、拟合线、置信区间、门槛线

**Nature风格要素**：
- 使用相同Y轴刻度，便于对比
- 子图标题（A/B）用粗体
- 共享X轴标签和Y轴标签
- 统一的配色方案

**尺寸**：1.5栏（120mm）或双栏（183mm）

---

### 图5：CTR vs Log Followers机制对比（CTR vs Log Followers Comparison）

**类型**：双Y轴图或散点矩阵  
**数据**：mechanism8_placebo_results.csv  
**优先级**：⭐⭐⭐⭐（机制区分）

**内容**：
- X轴：门槛值
- 左Y轴：log_followers的效应（蓝色）
- 右Y轴：CTR的效应（橙色）
- 误差条：标准误
- 显著性标记：星号（*** p<0.001, ** p<0.01, * p<0.05）

**Nature风格要素**：
- 双Y轴用不同颜色
- 显著性标记在柱状图上方
- 零参考线
- 清晰的图例区分两个变量

**尺寸**：1.5栏（120mm）

---

### 图6：显著性热力图（Significance Heatmap）

**类型**：热力图  
**数据**：mechanism9_integer_threshold_results.csv  
**优先级**：⭐⭐⭐⭐（模式识别）

**内容**：
- Y轴：6种门槛类型
- X轴：显著性级别（p<0.001, 0.001-0.01, 0.01-0.05, >0.05）
- 颜色：深蓝到浅蓝（表示显著性强度）

**Nature风格要素**：
- 使用连续色阶
- 数值标注在格子内
- 简洁的坐标轴标签
- 无网格线

**尺寸**：单栏（89mm）

---

### 图7：带宽敏感性分析（Bandwidth Sensitivity Analysis）

**类型**：线图 + 阴影  
**数据**：需要生成（重新运行RDD，不同带宽）  
**优先级**：⭐⭐⭐（稳健性）

**内容**：
- X轴：带宽（100-500，步长50）
- Y轴：效应大小
- 主线：效应随带宽变化
- 阴影：95%置信区间
- 多条线：不同门槛（500, 1000, 10000）

**Nature风格要素**：
- 不同门槛用不同颜色
- 半透明阴影区域
- 零参考线
- 简洁的图例

**尺寸**：单栏（89mm）

---

### 图8：样本密度分布（Sample Density Distribution）

**类型**：密度图 + 直方图  
**数据**：output/results/author_traffic.parquet  
**优先级**：⭐⭐⭐（McCrary检验）

**内容**：
- X轴：粉丝数（对数尺度）
- Y轴：密度
- 主图：密度曲线（平滑）
- 底部：直方图（实际分布）
- 垂直线：标记关键门槛（500, 1000, 10000）

**Nature风格要素**：
- 密度曲线使用平滑线
- 直方图半透明填充
- 门槛线用虚线
- 对数X轴展示大范围

**尺寸**：单栏（89mm）

---

### 图9：效应衰减曲线（Effect Decay Curve）

**类型**：平滑曲线图  
**数据**：mechanism9_integer_threshold_results.csv  
**优先级**：⭐⭐⭐（趋势分析）

**内容**：
- X轴：门槛值（对数尺度）
- Y轴：效应大小的绝对值
- 主曲线：局部多项式回归平滑
- 阴影：95%置信区间
- 点：原始数据点（半透明）

**Nature风格要素**：
- 平滑曲线（LOESS或splines）
- 半透明阴影
- 散点作为参考
- 对数X轴

**尺寸**：单栏（89mm）

---

### 图10：理论框架流程图（Theoretical Framework Flowchart）

**类型**：流程图/概念图  
**数据**：理论框架文本  
**优先级**：⭐⭐⭐⭐（研究故事）

**内容**：
- 矩形框：主要概念（粉丝数、整数边界、心理锚点、认知框架改变、行为不连续、数字阶层固化）
- 箭头：因果关系
- 颜色：不同层级（灰色-蓝色-红色）

**Nature风格要素**：
- 简洁的矩形框
- 清晰的箭头
- 层级用颜色区分
- 中文标题，英文图注

**尺寸**：单栏（89mm）或1.5栏（120mm）

---

### 图11：随机非整数门槛分析（Random Non-Integer Thresholds）

**类型**：森林图（Forest Plot）  
**数据**：mechanism9_integer_threshold_results.csv（筛选random_non_integer）  
**优先级**：⭐⭐⭐（安慰剂检验）

**内容**：
- Y轴：5个随机非整数门槛（1234, 5678, 11234, 25678, 51234）
- X轴：效应大小
- 方块：点估计
- 横线：95%置信区间
- 颜色：显著性（红/蓝）

**Nature风格要素**：
- 森林图标准格式
- 零参考线
- 显著性用颜色
- 简洁的Y轴标签

**尺寸**：单栏（89mm）

---

### 图12：综合结果矩阵（Summary Results Matrix）

**类型**：表格图（Table Plot）  
**数据**：综合所有结果  
**优先级**：⭐⭐⭐⭐（论文总览）

**内容**：
- 行：主要门槛（500, 1000, 10000）
- 列：不同指标（effect, t-stat, p-value, significance, type）
- 颜色编码：显著性、效应大小

**Nature风格要素**：
- 表格格式清晰
- 数值格式统一（保留3-4位小数）
- 显著性用星号标记
- 颜色高亮关键结果

**尺寸**：单栏（89mm）

---

## 三、文件组织结构

### 3.1 目录结构

```
data_science/数据科学导论_期末大作业/
├── src/
│   └── visualization/
│       ├── font_config.py              # 字体配置（已存在）
│       ├── nature_colors.py             # Nature配色方案
│       ├── fig1_threshold_overview.py  # 图1：整数门槛效应总览
│       ├── fig2_type_distribution.py   # 图2：不同类型门槛的效应分布
│       ├── fig3_500_rdd.py           # 图3：500门槛详细RDD
│       ├── fig4_comparison.py          # 图4：1000和10000门槛对比
│       ├── fig5_ctr_vs_logfollowers.py # 图5：CTR vs Log Followers
│       ├── fig6_significance_heatmap.py# 图6：显著性热力图
│       ├── fig7_bandwidth_sensitivity.py# 图7：带宽敏感性
│       ├── fig8_density_distribution.py # 图8：样本密度分布
│       ├── fig9_effect_decay.py        # 图9：效应衰减曲线
│       ├── fig10_theoretical_framework.py# 图10：理论框架流程图
│       ├── fig11_random_thresholds.py # 图11：随机非整数门槛分析
│       ├── fig12_summary_matrix.py    # 图12：综合结果矩阵
│       └── create_all_figures.py     # 批量生成所有图表
│
├── output/
│   └── figures/
│       ├── svg/                     # SVG格式输出
│       │   ├── fig1_threshold_overview.svg
│       │   ├── fig2_type_distribution.svg
│       │   └── ...
│       └── png/                     # PNG格式输出
│           ├── fig1_threshold_overview.png
│           ├── fig2_type_distribution.png
│           └── ...
│
└── README_visualization.md           # 可视化使用说明
```

### 3.2 配置文件

**font_config.py（字体配置）**：
```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
字体配置文件
解决Ubuntu环境下中文显示问题
"""

import matplotlib.pyplot as plt
from matplotlib import rcParams
import matplotlib.font_manager as fm

def setup_nature_fonts():
    """设置Nature期刊字体"""
    
    # 字体大小
    rcParams['font.size'] = 9
    rcParams['axes.labelsize'] = 10
    rcParams['axes.titlesize'] = 12
    rcParams['xtick.labelsize'] = 8
    rcParams['ytick.labelsize'] = 8
    rcParams['legend.fontsize'] = 8
    rcParams['figure.titlesize'] = 12
    
    # 尝试加载中文字体
    chinese_fonts = [
        'Noto Sans CJK SC',
        'WenQuanYi Micro Hei',
        'WenQuanYi Zen Hei',
        'SimHei',
        'DejaVu Sans'
    ]
    
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    
    for font in chinese_fonts:
        if font in available_fonts:
            rcParams['font.sans-serif'] = [font] + rcParams['font.sans-serif']
            print(f"使用字体: {font}")
            return True
    
    print("警告: 未找到中文字体，使用默认字体")
    return False

def setup_nature_style():
    """设置Nature期刊风格"""
    
    # 线条粗细
    rcParams['axes.linewidth'] = 0.8
    rcParams['grid.linewidth'] = 0.3
    rcParams['lines.linewidth'] = 1.0
    rcParams['patch.linewidth'] = 0.5
    
    # 图形参数
    rcParams['figure.dpi'] = 300
    rcParams['savefig.dpi'] = 300
    rcParams['savefig.bbox'] = 'tight'
    rcParams['savefig.pad_inches'] = 0.05
    
    # 颜色
    rcParams['axes.edgecolor'] = 'black'
    rcParams['axes.facecolor'] = 'white'
    rcParams['grid.color'] = '#CCCCCC'
    
    # 设置字体
    setup_nature_fonts()
```

**nature_colors.py（配色方案）**：
```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Nature Publishing Group官方配色方案
"""

NATURE_COLORS = {
    'red': '#E64B35',
    'blue': '#4DBBD5',
    'green': '#00A087',
    'purple': '#3C5488',
    'orange': '#F39B7F',
    'yellow': '#8491B4',
    'pink': '#91D1C2',
    'gray': '#7E6148',
    'dark_gray': '#666666',
    'light_gray': '#CCCCCC'
}

# 按优先级排序的配色列表（用于多组数据）
NATURE_PALETTE = [
    NATURE_COLORS['red'],
    NATURE_COLORS['blue'],
    NATURE_COLORS['green'],
    NATURE_COLORS['purple'],
    NATURE_COLORS['orange'],
    NATURE_COLORS['yellow'],
    NATURE_COLORS['pink']
]
```

---

## 四、技术实现方案

### 4.1 Ubuntu环境配置

**步骤1：安装中文字体**
```bash
# Ubuntu系统
sudo apt-get update
sudo apt-get install -y fonts-noto-cjk fonts-wqy-microhei fonts-wqy-zenhei

# 验证字体安装
fc-list | grep -i "noto\|wenquanyi"
```

**步骤2：配置matplotlib字体缓存**
```python
# 清除matplotlib缓存
import matplotlib as mpl
mpl.font_manager._rebuild()
```

**步骤3：测试字体**
```python
import matplotlib.pyplot as plt
plt.figure()
plt.title('测试中文：整数门槛效应')
plt.savefig('test_chinese_font.png')
```

### 4.2 SVG和PNG双格式输出

**方法A：分别保存（推荐）**
```python
import matplotlib.pyplot as plt

# 创建图表
fig, ax = plt.subplots()

# 保存SVG（矢量，用于论文插图）
fig.savefig('output/figures/svg/fig1.svg', format='svg', dpi=300, bbox_inches='tight')

# 保存PNG（位图，用于演示文稿）
fig.savefig('output/figures/png/fig1.png', format='png', dpi=300, bbox_inches='tight')

plt.close()
```

**方法B：批量转换**
```python
# 使用命令行工具转换SVG到PNG
# 需要安装：sudo apt-get install librsvg2-bin
rsvg-convert -f png -d 300 -o fig1.png fig1.svg
```

### 4.3 Seaborn集成

**基础设置**：
```python
import seaborn as sns
import matplotlib.pyplot as plt

# 设置seaborn风格
sns.set_style("whitegrid", {
    'axes.edgecolor': 'black',
    'axes.linewidth': 0.8,
    'grid.color': '#CCCCCC',
    'grid.linewidth': 0.3
})

# 设置调色板
sns.set_palette(NATURE_PALETTE)
```

**常用图表类型**：
```python
# 散点图
sns.scatterplot(data=df, x='x', y='y', hue='type', 
               style='significant', palette=NATURE_PALETTE)

# 箱线图
sns.boxplot(data=df, x='type', y='effect', 
           palette=NATURE_PALETTE)

# 热力图
sns.heatmap(data_matrix, cmap='RdBu_r', center=0, 
           annot=True, fmt='.3f', cbar_kws={'label': 'Effect'})

# 小提琴图
sns.violinplot(data=df, x='type', y='effect', 
               palette=NATURE_PALETTE)
```

---

## 五、执行计划

### 5.1 第一阶段：核心图表（今天）

优先级：⭐⭐⭐⭐⭐

**图1-图6**（6张）：
- [x] 图1：整数门槛效应总览
- [ ] 图2：不同类型门槛的效应分布
- [ ] 图3：500门槛详细RDD
- [ ] 图4：1000和10000门槛对比
- [ ] 图5：CTR vs Log Followers
- [ ] 图6：显著性热力图

**预计时间**：2-3小时

### 5.2 第二阶段：补充图表（明天）

优先级：⭐⭐⭐

**图7-图9**（3张）：
- [ ] 图7：带宽敏感性分析
- [ ] 图8：样本密度分布
- [ ] 图9：效应衰减曲线

**预计时间**：1-2小时

### 5.3 第三阶段：理论图表（后天）

优先级：⭐⭐⭐⭐

**图10-图12**（3张）：
- [ ] 图10：理论框架流程图
- [ ] 图11：随机非整数门槛分析
- [ ] 图12：综合结果矩阵

**预计时间**：1-2小时

---

## 六、使用指南

### 6.1 单独生成图表

```bash
# 进入项目目录
cd /mnt/drive2/heke/data_science/数据科学导论_期末大作业

# 生成图1
python src/visualization/fig1_threshold_overview.py

# 生成图2
python src/visualization/fig2_type_distribution.py
```

### 6.2 批量生成所有图表

```bash
# 生成所有图表
python src/visualization/create_all_figures.py
```

### 6.3 检查输出

```bash
# 查看SVG文件
ls -lh output/figures/svg/

# 查看PNG文件
ls -lh output/figures/png/

# 在线查看（如果有X11转发）
display output/figures/png/fig1.png
```

### 6.4 下载图表到本地

```bash
# 方法1：scp
scp user@server:/path/to/figures/*.png /local/path/

# 方法2：rsync
rsync -avz user@server:/path/to/figures/ /local/path/

# 方法3：使用VSCode远程资源管理器
# 直接拖拽下载
```

---

## 七、质量检查清单

### 7.1 技术检查

- [ ] 字体正确显示（无方框）
- [ ] 中文标签清晰可读
- [ ] 配色符合Nature标准
- [ ] 分辨率达到300 DPI
- [ ] SVG和PNG两种格式都存在
- [ ] 文件名规范（fig1_xxx.png/svg）

### 7.2 内容检查

- [ ] 图表标题清晰准确
- [ ] 坐标轴标签包含单位
- [ ] 图例完整且不冗余
- [ ] 误差条/置信区间正确
- [ ] 参考线（如零线）清晰
- [ ] 数据点不过多（避免视觉混乱）

### 7.3 Nature标准检查

- [ ] 使用NPG官方配色
- [ ] 字体大小符合规范
- [ ] 线条粗细一致
- [ ] 网格线不干扰数据
- [ ] 整体简洁专业

---

## 八、常见问题解决

### 8.1 中文显示为方框

**原因**：matplotlib找不到中文字体

**解决方案**：
```python
# 方法1：安装系统字体
sudo apt-get install fonts-noto-cjk

# 方法2：清除matplotlib缓存
rm -rf ~/.cache/matplotlib/
python -c "import matplotlib; matplotlib.font_manager._rebuild()"

# 方法3：强制指定字体
plt.rcParams['font.family'] = ['Noto Sans CJK SC']
```

### 8.2 SVG文件中文乱码

**原因**：SVG嵌入字体不正确

**解决方案**：
```python
# 保存时指定字体
plt.savefig('fig1.svg', format='svg', 
            fontdict={'family': 'Noto Sans CJK SC'})

# 或转换为PathText
from matplotlib.text import TextPath
# 将中文文本转换为路径
```

### 8.3 PNG文件过大

**原因**：分辨率过高或文件格式不当

**解决方案**：
```python
# 降低DPI（但保持至少300）
plt.savefig('fig1.png', dpi=300)

# 使用optimize
from PIL import Image
img = Image.open('fig1.png')
img.save('fig1_optimized.png', optimize=True, quality=95)
```

### 8.4 颜色不符合Nature标准

**原因**：使用了默认配色

**解决方案**：
```python
# 强制使用NPG配色
import nature_colors
sns.set_palette(nature_colors.NATURE_PALETTE)

# 或手动指定颜色
ax.plot(x, y, color=nature_colors.NATURE_COLORS['red'])
```

---

## 九、图表使用建议

### 9.1 论文中使用

**正文图表**：
- 图1：引言部分，展示研究现象
- 图3-5：结果部分，展示核心发现
- 图6-9：讨论部分，支持理论解释

**补充材料**：
- 图2、7-12：放在补充材料中
- 提供更多细节和稳健性检验

### 9.2 演示文稿中使用

**单张图表**：
- 使用PNG格式，便于插入PPT
- 背景透明（去除白色背景）
- 标题和图例在图表内

**组合图表**：
- 使用2x2或3x2网格
- 每个子图编号（A, B, C, D）
- 共享图例

### 9.3 海报中使用

**主图**：
- 图4（1000和10000对比）放大
- 使用高分辨率（600 DPI）

**辅助图**：
- 图6（显著性热力图）
- 图10（理论框架）

---

## 十、总结

### 10.1 可视化方案优势

1. **专业性**：完全符合Nature期刊标准
2. **完整性**：12张图表覆盖所有核心发现
3. **灵活性**：SVG和PNG双格式，适应不同用途
4. **可复用**：模块化代码，易于修改和扩展
5. **兼容性**：解决Ubuntu中文显示问题

### 10.2 下一步行动

1. **安装字体**（5分钟）
   ```bash
   sudo apt-get install fonts-noto-cjk fonts-wqy-microhei fonts-wqy-zenhei
   ```

2. **创建配置文件**（10分钟）
   - font_config.py
   - nature_colors.py

3. **生成核心图表**（2-3小时）
   - 图1-6

4. **质量检查**（30分钟）
   - 技术检查
   - 内容检查
   - Nature标准检查

5. **下载和整理**（30分钟）
   - 下载SVG和PNG
   - 整理到文件夹
   - 准备插入论文

### 10.3 预期成果

完成所有12张图表后，您将拥有：
- ✅ 专业级的Nature风格可视化
- ✅ 完整展示研究发现的图表集合
- ✅ 灵活的SVG和PNG双格式
- ✅ 解决了Ubuntu中文显示问题
- ✅ 可直接插入论文和演示文稿

---

**文档版本**：v1.0  
**创建时间**：2025年12月29日  
**最后更新**：2025年12月29日 15:30

**联系方式**：如有问题，请参考常见问题解决部分或联系开发者
