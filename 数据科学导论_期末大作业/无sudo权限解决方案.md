# 无sudo权限环境下中文字体安装指南
**问题**：heke is not in the sudoers file. This incident will be reported.  
**解决方案**：在用户级别安装字体，无需sudo权限

---

## 一、问题分析

### 1.1 错误原因

```
heke is not in the sudoers file. This incident will be reported.
```

这个错误表示：
- 用户`heke`没有sudo权限
- 无法使用`sudo apt-get install`安装系统级别的字体包
- 这是服务器权限限制，常见于共享服务器或受限环境

### 1.2 可行的解决方案

我们有以下几种解决方案（按推荐程度排序）：

**方案A：用户级别安装字体（推荐）** ✅
- 优点：不需要sudo权限，完全可行
- 缺点：需要手动下载字体文件
- 适用：所有用户

**方案B：使用现有字体** ⭐⭐⭐
- 优点：无需安装任何东西
- 缺点：可能没有中文字体
- 适用：系统已有中文字体

**方案C：英文标签+中文图注（备选）** ⭐⭐⭐
- 优点：完全避免字体问题
- 缺点：图表内使用英文
- 适用：所有用户

**方案D：使用SVG PathText（高级）** ⭐⭐
- 优点：完全避免字体依赖
- 缺点：实现复杂
- 适用：高级用户

---

## 二、方案A：用户级别安装字体（推荐）

### 2.1 前提检查

首先检查系统是否已有中文字体：

```bash
# 检查可用的中文字体
fc-list | grep -i "noto\|wenquanyi\|cjk\|chinese"

# 检查matplotlib可用的字体
python -c "import matplotlib.font_manager as fm; fonts = [f.name for f in fm.fontManager.ttflist]; print('\\n'.join(sorted(set(fonts))))" | grep -i "noto\|wenquanyi\|cjk"
```

如果系统已有中文字体，请跳到"3.2 配置matplotlib使用字体"部分。

### 2.2 下载字体文件（无需sudo）

**步骤1：创建用户字体目录**

```bash
# 创建用户级别的字体目录
mkdir -p ~/.local/share/fonts

# 创建matplotlib字体缓存目录（可选）
mkdir -p ~/.local/share/fonts/matplotlib
```

**步骤2：下载Google Noto Sans CJK字体**

```bash
# 进入字体目录
cd ~/.local/share/fonts

# 下载Noto Sans CJK SC（简体中文，推荐）
wget -O NotoSansCJKSC-Regular.otf "https://github.com/googlefonts/noto-cjk/releases/download/Sans2.004/NotoSansCJKsc-Regular.otf"
wget -O NotoSansCJKSC-Bold.otf "https://github.com/googlefonts/noto-cjk/releases/download/Sans2.004/NotoSansCJKsc-Bold.otf"

# 或者下载完整的Noto CJK字体包（包含所有CJK语言）
wget https://github.com/googlefonts/noto-cjk/releases/download/Sans2.004/NotoSansCJKsc-hinted.zip
unzip NotoSansCJKsc-hinted.zip -d NotoSansCJKsc/
```

**步骤3：下载WenQuanYi字体（备选）**

```bash
# 下载文泉驿微米黑
wget -O wqy-microhei.ttc "https://github.com/lolo/WenQuanYi-Fonts/raw/master/wqy-microhei/wqy-microhei.ttc"

# 下载文泉驿正黑
wget -O wqy-zenhei.ttf "https://github.com/lolo/WenQuanYi-Fonts/raw/master/wqy-zenhei/wqy-zenhei.ttf"
```

### 2.3 配置系统识别用户字体

**步骤1：刷新字体缓存（无需sudo）**

```bash
# 刷新用户级别的字体缓存
fc-cache -fv ~/.local/share/fonts

# 验证字体是否安装成功
fc-list | grep -i "noto\|wenquanyi"
```

**步骤2：配置matplotlib使用新字体**

编辑 `~/.matplotlib/matplotlibrc` 文件：

```bash
# 创建matplotlib配置目录
mkdir -p ~/.matplotlib

# 创建或编辑配置文件
cat > ~/.matplotlib/matplotlibrc << 'EOF'
# 字体配置
font.family: sans-serif
font.sans-serif: Noto Sans CJK SC, WenQuanYi Micro Hei, WenQuanYi Zen Hei, SimHei, DejaVu Sans

# 负号处理（避免显示问题）
axes.unicode_minus: False

# 图形参数
figure.dpi: 300
savefig.dpi: 300
savefig.bbox: tight
savefig.pad_inches: 0.05
EOF
```

### 2.4 测试字体配置

创建测试脚本 `test_font.py`：

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试中文字体是否正常工作"""

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np

# 检查可用字体
print("=" * 60)
print("检查可用的中文字体...")
print("=" * 60)

available_fonts = [f.name for f in fm.fontManager.ttflist]
chinese_fonts = [f for f in available_fonts if any(
    name in f.lower() for name in ['noto', 'wenquanyi', 'simhei', 'cjk']
)]

if chinese_fonts:
    print("\n✓ 找到以下中文字体:")
    for font in set(chinese_fonts):
        print(f"  - {font}")
else:
    print("\n✗ 未找到中文字体")
    print("\n提示：请使用方案B或方案C")

# 测试绘图
print("\n" + "=" * 60)
print("测试中文字体显示...")
print("=" * 60)

fig, ax = plt.subplots(figsize=(6, 4))

# 尝试设置中文字体
if chinese_fonts:
    plt.rcParams['font.sans-serif'] = [chinese_fonts[0]] + plt.rcParams['font.sans-serif']

ax.set_title('测试中文：整数门槛效应', fontsize=14, fontweight='bold')
ax.set_xlabel('粉丝数（Followers）', fontsize=12)
ax.set_ylabel('效应大小（Effect）', fontsize=12)

# 生成测试数据
x = np.linspace(0, 10, 100)
y = np.sin(x)
ax.plot(x, y, label='中文测试曲线')
ax.legend()

plt.tight_layout()
plt.savefig('test_font_output.png', dpi=150)
print("\n✓ 测试图表已保存到: test_font_output.png")
print("  请检查文件是否正常显示中文")

plt.close()
```

运行测试：

```bash
cd /mnt/drive2/heke/data_science/数据科学导论_期末大作业
python test_font.py
```

---

## 三、方案B：使用现有字体

### 3.1 检查现有字体

```bash
# 查看所有可用字体
python -c "import matplotlib.font_manager as fm; fonts = [f.name for f in fm.fontManager.ttflist]; print('\n'.join(sorted(set(fonts))))"

# 查找可能包含中文的字体
python -c "import matplotlib.font_manager as fm; fonts = [f.name for f in fm.fontManager.ttflist]; print('\n'.join(sorted([f for f in fonts if 'unicode' in f.lower() or 'cjk' in f.lower() or 'asian' in f.lower() or 'zh' in f.lower()])))"
```

### 3.2 配置matplotlib使用字体

如果系统有可用字体，修改 `font_config.py` 中的字体顺序：

```python
# 修改 src/visualization/font_config.py

# 尝试加载中文字体（按优先级）
chinese_fonts = [
    'Noto Sans CJK SC',      # Google开源字体
    'WenQuanYi Micro Hei',    # 文泉驿微米黑
    'WenQuanYi Zen Hei',       # 文泉驿正黑
    'SimHei',                    # 黑体
    'DejaVu Sans',              # 后备字体
    # 添加系统可能有的其他字体
    'Liberation Sans',
    'FreeSans',
    'Ubuntu'
]

# 或者直接指定系统已有的字体
# chinese_fonts = ['你找到的字体名称']
```

---

## 四、方案C：英文标签+中文图注（备选）

### 4.1 方案说明

如果无法安装中文字体，可以：
- 图表内部使用英文标签（避免字体问题）
- 图注（caption）使用中文说明
- 这样既能保证图表质量，又不影响阅读

### 4.2 修改图表标签

修改 `fig1_threshold_overview.py` 等：

```python
# 原来的中文标签
ax.set_xlabel('门槛（Followers）', fontsize=10)
ax.set_ylabel('效应大小（Effect）', fontsize=10)
ax.set_title('整数门槛效应总览', fontsize=12)

# 改为英文标签
ax.set_xlabel('Threshold (Followers)', fontsize=10)
ax.set_ylabel('Effect Size (ΔLog Followers)', fontsize=10)
ax.set_title('Integer Threshold Effects Overview', fontsize=12)
```

### 4.3 在论文中添加中文图注

```latex
\begin{figure}[htbp]
    \centering
    \includegraphics[width=\columnwidth]{figures/svg/fig1_threshold_overview.svg}
    \caption{整数门槛效应总览。每个点表示特定粉丝数门槛处的断点效应，误差条表示标准误。红色表示显著效应（p<0.05），蓝色表示不显著效应。}
    \label{fig:threshold_overview}
\end{figure}
```

---

## 五、方案D：SVG PathText（高级）

### 5.1 方案说明

将中文文本转换为SVG路径，完全避免字体依赖。

### 5.2 实现方法

```python
from svglib.svglib import svg2rlg
from reportlab.graphics import renderPM

# 创建SVG时，将文本转换为路径
def text_to_path(text, x, y, font_size=12):
    """将文本转换为SVG路径"""
    # 使用cairo或其他库将文本转换为路径
    # 这里需要具体实现
    pass

# 在保存SVG时，替换文本为路径
plt.savefig('figure.svg', format='svg')
# 然后使用工具将SVG中的文本转换为路径
```

**注意**：这个方案比较复杂，需要额外的依赖库，不建议初学者使用。

---

## 六、推荐执行步骤

### 步骤1：检查现有字体（2分钟）

```bash
# 运行检查脚本
cd /mnt/drive2/heke/data_science/数据科学导论_期末大作业
python -c "import matplotlib.font_manager as fm; fonts = [f.name for f in fm.fontManager.ttflist]; chinese = [f for f in fonts if any(name in f.lower() for name in ['noto', 'wenquanyi', 'simhei', 'cjk', 'unicode'])]; print('\\n'.join(sorted(set(chinese))) if chinese else '未找到中文字体')"
```

**如果找到中文字体**：使用方案B，配置matplotlib使用现有字体

**如果未找到中文字体**：继续步骤2

### 步骤2：用户级别安装字体（5分钟）

```bash
# 创建字体目录
mkdir -p ~/.local/share/fonts
cd ~/.local/share/fonts

# 下载Noto Sans CJK SC（推荐）
wget -O NotoSansCJKSC-Regular.otf "https://github.com/googlefonts/noto-cjk/releases/download/Sans2.004/NotoSansCJKsc-Regular.otf"
wget -O NotoSansCJKSC-Bold.otf "https://github.com/googlefonts/noto-cjk/releases/download/Sans2.004/NotoSansCJKsc-Bold.otf"

# 刷新字体缓存
fc-cache -fv ~/.local/share/fonts

# 配置matplotlib
mkdir -p ~/.matplotlib
cat > ~/.matplotlib/matplotlibrc << 'EOF'
font.family: sans-serif
font.sans-serif: Noto Sans CJK SC, DejaVu Sans
axes.unicode_minus: False
figure.dpi: 300
savefig.dpi: 300
EOF
```

### 步骤3：测试字体（2分钟）

```bash
# 回到项目目录
cd /mnt/drive2/heke/data_science/数据科学导论_期末大作业

# 创建并运行测试脚本
cat > test_font.py << 'EOF'
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = ['Noto Sans CJK SC', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

fig, ax = plt.subplots(figsize=(6, 4))
ax.set_title('测试中文：整数门槛效应', fontsize=14)
ax.set_xlabel('粉丝数', fontsize=12)
ax.set_ylabel('效应大小', fontsize=12)
plt.savefig('test_font_output.png', dpi=150)
print('✓ 测试完成，请查看 test_font_output.png')
plt.close()
EOF

python test_font.py
```

### 步骤4：生成图表（10分钟）

```bash
# 进入可视化目录
cd /mnt/drive2/heke/data_science/数据科学导论_期末大作业/src/visualization

# 生成图1
python fig1_threshold_overview.py

# 生成图2
python fig2_type_distribution.py
```

---

## 七、故障排除

### 问题1：字体下载失败

**解决方案**：
```bash
# 使用镜像源下载
wget -O NotoSansCJKSC-Regular.otf "https://ghproxy.com/https://github.com/googlefonts/noto-cjk/releases/download/Sans2.004/NotoSansCJKsc-Regular.otf"

# 或使用curl
curl -L -o NotoSansCJKSC-Regular.otf "https://github.com/googlefonts/noto-cjk/releases/download/Sans2.004/NotoSansCJKsc-Regular.otf"
```

### 问题2：fc-cache命令不存在

**解决方案**：如果系统没有fc-cache，可以跳过这个步骤，matplotlib会自动扫描字体目录。

### 问题3：matplotlib仍然找不到字体

**解决方案**：
```python
# 在脚本中手动添加字体路径
import matplotlib.font_manager as fm
fm.fontManager.addfont('/home/heke/.local/share/fonts/NotoSansCJKSC-Regular.otf')

# 或者使用绝对路径
plt.rcParams['font.sans-serif'] = ['/home/heke/.local/share/fonts/NotoSansCJKSC-Regular.otf']
```

### 问题4：中文显示为方框

**最终方案**：使用方案C（英文标签+中文图注）

---

## 八、总结

### 推荐方案

**优先级1**：方案B（使用现有字体）
- 如果系统已有中文字体，直接使用
- 最简单，无需任何操作

**优先级2**：方案A（用户级别安装字体）
- 下载Noto Sans CJK SC字体
- 配置matplotlib
- 5分钟完成

**优先级3**：方案C（英文标签+中文图注）
- 图表内使用英文
- 图注使用中文
- 完全避免字体问题

### 执行建议

1. 先执行步骤1，检查现有字体（2分钟）
2. 如果有中文字体，使用方案B
3. 如果没有，执行步骤2，安装字体（5分钟）
4. 执行步骤3，测试字体（2分钟）
5. 执行步骤4，生成图表（10分钟）

**总计时间**：约20分钟

---

**文档版本**：v1.0  
**创建时间**：2025年12月29日  
**适用环境**：无sudo权限的Ubuntu/Linux系统
