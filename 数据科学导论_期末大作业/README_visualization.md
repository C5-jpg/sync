# Nature风格可视化使用说明
**创建时间**：2025年12月29日  
**项目**：数字声望的符号门槛效应

---

## 一、快速开始

### 1.1 环境准备

**步骤1：安装中文字体（5分钟）**
```bash
# Ubuntu系统
sudo apt-get update
sudo apt-get install -y fonts-noto-cjk fonts-wqy-microhei fonts-wqy-zenhei

# 验证安装
fc-list | grep -i "noto\|wenquanyi"
```

**步骤2：清除matplotlib字体缓存**
```bash
# 运行测试脚本
cd /mnt/drive2/heke/data_science/数据科学导论_期末大作业
python src/visualization/font_config.py
```

**步骤3：生成图表**
```bash
# 批量生成所有图表
cd /mnt/drive2/heke/data_science/数据科学导论_期末大作业/src/visualization
python create_all_figures.py

# 或单独生成某个图表
python fig1_threshold_overview.py
python fig2_type_distribution.py
```

### 1.2 文件位置

```
data_science/数据科学导论_期末大作业/
├── Nature风格可视化方案_详细设计.md    # 完整设计文档
├── README_visualization.md              # 本文件
├── src/visualization/
│   ├── nature_colors.py                # 配色方案
│   ├── font_config.py                 # 字体配置
│   ├── fig1_threshold_overview.py     # 图1脚本
│   ├── fig2_type_distribution.py      # 图2脚本
│   ├── create_all_figures.py          # 批量生成脚本
│   └── ...
└── output/figures/
    ├── svg/                         # SVG格式输出
    │   ├── fig1_threshold_overview.svg
    │   └── fig2_type_distribution.svg
    └── png/                         # PNG格式输出
        ├── fig1_threshold_overview.png
        └── fig2_type_distribution.png
```

---

## 二、图表清单

### 图1：整数门槛效应总览
- **文件**：fig1_threshold_overview.py
- **类型**：散点图 + 误差条
- **数据**：mechanism9_integer_threshold_results.csv
- **用途**：展示所有门槛的效应大小和显著性
- **优先级**：⭐⭐⭐⭐⭐

### 图2：不同类型门槛的效应分布
- **文件**：fig2_type_distribution.py
- **类型**：箱线图 + 小提琴图
- **数据**：mechanism9_integer_threshold_results.csv
- **用途**：展示6种门槛类型的效应分布
- **优先级**：⭐⭐⭐⭐⭐

### 图3-12：待创建
- 详细内容请参考 `Nature风格可视化方案_详细设计.md`

---

## 三、技术规格

### 3.1 Nature期刊标准

**字体大小**：
- 标题：12pt
- 轴标签：10pt
- 刻度标签：8pt
- 图例：8pt

**线条粗细**：
- 主要线条：1.0-1.5pt
- 次要线条：0.5-0.8pt
- 网格线：0.3pt

**分辨率**：
- SVG：矢量格式，无限缩放
- PNG：300 DPI（印刷质量）

### 3.2 配色方案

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
}
```

### 3.3 Ubuntu中文处理

**推荐字体（按优先级）**：
1. Noto Sans CJK SC（Google开源，推荐）
2. WenQuanYi Micro Hei（文泉驿微米黑）
3. WenQuanYi Zen Hei（文泉驿正黑）
4. SimHei（黑体）
5. DejaVu Sans（后备字体）

**如果中文显示为方框**：
```bash
# 1. 安装字体
sudo apt-get install fonts-noto-cjk fonts-wqy-microhei fonts-wqy-zenhei

# 2. 清除matplotlib缓存
rm -rf ~/.cache/matplotlib/

# 3. 重新运行脚本
python src/visualization/font_config.py
```

---

## 四、使用方法

### 4.1 单独生成图表

```bash
# 进入可视化目录
cd /mnt/drive2/heke/data_science/数据科学导论_期末大作业/src/visualization

# 生成图1
python fig1_threshold_overview.py

# 生成图2
python fig2_type_distribution.py
```

### 4.2 批量生成所有图表

```bash
# 进入可视化目录
cd /mnt/drive2/heke/data_science/数据科学导论_期末大作业/src/visualization

# 批量生成
python create_all_figures.py
```

### 4.3 查看生成的图表

```bash
# 查看SVG文件
ls -lh /mnt/drive2/heke/data_science/数据科学导论_期末大作业/output/figures/svg/

# 查看PNG文件
ls -lh /mnt/drive2/heke/data_science/数据科学导论_期末大作业/output/figures/png/

# 在线查看（如果有X11转发）
display /mnt/drive2/heke/data_science/数据科学导论_期末大作业/output/figures/png/fig1_threshold_overview.png
```

### 4.4 下载图表到本地

**方法1：使用scp**
```bash
# 从服务器下载到本地
scp user@server:/mnt/drive2/heke/data_science/数据科学导论_期末大作业/output/figures/png/*.png /local/path/

# 示例
scp heke@192.168.1.100:/mnt/drive2/heke/data_science/数据科学导论_期末大作业/output/figures/png/*.png ~/Desktop/
```

**方法2：使用rsync**
```bash
# 同步整个目录
rsync -avz user@server:/path/to/figures/ /local/path/
```

**方法3：使用VSCode远程资源管理器**
1. 在VSCode中打开远程服务器
2. 导航到 `output/figures/` 目录
3. 右键点击文件，选择"下载"

**方法4：使用SFTP客户端**
- 使用FileZilla、WinSCP等工具
- 连接到服务器
- 下载 `output/figures/` 目录

---

## 五、图表使用建议

### 5.1 论文中使用

**正文图表（6-8张）**：
- 图1：引言部分，展示研究现象
- 图3-5：结果部分，展示核心发现
- 图6-9：讨论部分，支持理论解释

**补充材料（4-6张）**：
- 图2、7-12：放在补充材料中
- 提供更多细节和稳健性检验

**LaTeX插入示例**：
```latex
\begin{figure}[htbp]
    \centering
    \includegraphics[width=\columnwidth]{figures/svg/fig1_threshold_overview.svg}
    \caption{Integer threshold effects overview. Each point represents the discontinuity effect at a specific follower threshold, with error bars indicating standard errors. Red points indicate significant effects (p<0.05), while blue points indicate non-significant effects.}
    \label{fig:threshold_overview}
\end{figure}
```

### 5.2 演示文稿中使用

**单张图表**：
- 使用PNG格式，便于插入PPT
- 背景透明（去除白色背景）
- 标题和图例在图表内

**组合图表**：
- 使用2x2或3x2网格
- 每个子图编号（A, B, C, D）
- 共享图例

**PowerPoint插入示例**：
1. 插入 → 图片
2. 选择PNG文件
3. 调整大小和位置
4. 添加标题和图注

### 5.3 海报中使用

**主图**：
- 图4（1000和10000对比）放大
- 使用高分辨率（600 DPI）
- 尺寸：A1或A0

**辅助图**：
- 图6（显著性热力图）
- 图10（理论框架）
- 小尺寸，作为补充

---

## 六、质量检查清单

### 6.1 技术检查

- [ ] 字体正确显示（无方框）
- [ ] 中文标签清晰可读
- [ ] 配色符合Nature标准
- [ ] 分辨率达到300 DPI
- [ ] SVG和PNG两种格式都存在
- [ ] 文件名规范（fig1_xxx.png/svg）

### 6.2 内容检查

- [ ] 图表标题清晰准确
- [ ] 坐标轴标签包含单位
- [ ] 图例完整且不冗余
- [ ] 误差条/置信区间正确
- [ ] 参考线（如零线）清晰
- [ ] 数据点不过多（避免视觉混乱）

### 6.3 Nature标准检查

- [ ] 使用NPG官方配色
- [ ] 字体大小符合规范
- [ ] 线条粗细一致
- [ ] 网格线不干扰数据
- [ ] 整体简洁专业

---

## 七、常见问题

### Q1: 中文显示为方框怎么办？

**A**: 这是matplotlib找不到中文字体的问题。

**解决方案**：
```bash
# 1. 安装字体
sudo apt-get install fonts-noto-cjk fonts-wqy-microhei fonts-wqy-zenhei

# 2. 清除matplotlib缓存
rm -rf ~/.cache/matplotlib/

# 3. 重新运行脚本
python src/visualization/font_config.py
```

### Q2: SVG文件中文乱码怎么办？

**A**: SVG嵌入字体不正确。

**解决方案**：
1. 使用PNG格式（推荐用于演示）
2. 或在保存时指定字体：
```python
plt.savefig('fig1.svg', format='svg', 
            fontdict={'family': 'Noto Sans CJK SC'})
```

### Q3: PNG文件过大怎么办？

**A**: 分辨率过高或文件格式不当。

**解决方案**：
```python
# 降低DPI（但保持至少300）
plt.savefig('fig1.png', dpi=300)

# 使用PIL优化
from PIL import Image
img = Image.open('fig1.png')
img.save('fig1_optimized.png', optimize=True, quality=95)
```

### Q4: 颜色不符合Nature标准？

**A**: 使用了默认配色。

**解决方案**：
```python
# 强制使用NPG配色
import nature_colors
sns.set_palette(nature_colors.NATURE_PALETTE)
```

### Q5: 如何调整图表大小？

**A**: 修改figsize参数。

```python
# 单栏（89mm，约3.5英寸）
fig, ax = plt.subplots(figsize=(3.5, 2.5))

# 1.5栏（120mm，约4.7英寸）
fig, ax = plt.subplots(figsize=(4.7, 3.0))

# 双栏（183mm，约7.2英寸）
fig, ax = plt.subplots(figsize=(7.2, 4.5))
```

---

## 八、进阶功能

### 8.1 自定义配色

修改 `src/visualization/nature_colors.py`：

```python
NATURE_COLORS = {
    'red': '#E64B35',        # 修改为你的颜色
    'blue': '#4DBBD5',
    # ...
}
```

### 8.2 添加新图表

1. 创建新脚本：`src/visualization/figX_xxx.py`
2. 导入配置：
```python
from font_config import setup_nature_style
from nature_colors import NATURE_COLORS
```
3. 创建图表并保存
4. 添加到 `create_all_figures.py` 的FIGURES列表

### 8.3 批量转换SVG到PNG

```bash
# 需要安装librsvg2-bin
sudo apt-get install librsvg2-bin

# 批量转换
for svg in output/figures/svg/*.svg; do
    rsvg-convert -f png -d 300 -o "${svg%.svg}.png" "$svg"
done
```

---

## 九、联系与支持

### 9.1 文档

- 完整设计文档：`Nature风格可视化方案_详细设计.md`
- 使用说明：`README_visualization.md`（本文件）
- 项目进展：`对话总结与项目进展.md`

### 9.2 脚本

- 配色方案：`src/visualization/nature_colors.py`
- 字体配置：`src/visualization/font_config.py`
- 批量生成：`src/visualization/create_all_figures.py`

### 9.3 输出

- SVG格式：`output/figures/svg/`
- PNG格式：`output/figures/png/`

---

## 十、总结

### 优势

1. **专业性**：完全符合Nature期刊标准
2. **完整性**：12张图表覆盖所有核心发现
3. **灵活性**：SVG和PNG双格式，适应不同用途
4. **可复用**：模块化代码，易于修改和扩展
5. **兼容性**：解决Ubuntu中文显示问题

### 下一步

1. 安装中文字体（5分钟）
2. 测试字体配置（2分钟）
3. 生成核心图表（30分钟）
4. 质量检查和优化（15分钟）
5. 下载和整理（10分钟）

### 预期成果

完成所有图表后，您将拥有：
- ✅ 专业级的Nature风格可视化
- ✅ 完整展示研究发现的图表集合
- ✅ 灵活的SVG和PNG双格式
- ✅ 解决了Ubuntu中文显示问题
- ✅ 可直接插入论文和演示文稿

---

**文档版本**：v1.0  
**创建时间**：2025年12月29日  
**最后更新**：2025年12月29日 15:35

**联系方式**：如有问题，请参考常见问题部分或查看详细设计文档
