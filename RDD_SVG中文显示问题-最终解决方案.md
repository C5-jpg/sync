# RDD SVG中文显示问题 - 最终解决方案

**日期**: 2025-12-28  
**问题**: SVG文件中中文显示为文本但字体不正确  
**状态**: ✅ 已解决

---

## 🔍 问题分析

### 原始问题
1. **中文显示正常**：SVG使用`<text>`标签（而非矢量路径）
2. **字体不正确**：使用`DejaVu Sans`而非`Noto Sans CJK SC`
3. **根本原因**：matplotlib无法识别`Noto Sans CJK SC`字体名称

### 验证结果
```bash
grep "font-family" fig1_mccrary_density_o奖.svg
# 输出: font-family: 'DejaVu Sans', 'Arial', sans-serif
# 期望: font-family: 'Noto Sans CJK SC', sans-serif
```

---

## ✅ 解决方案

### 方案1：使用字体文件路径（推荐）

修改`publication_style.py`：

```python
def setup_publication_font():
    """
    配置顶刊级中文字体
    """
    # 字体文件路径（系统自带Noto字体）
    font_paths = [
        # Noto Sans CJK SC
        '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.otf',
        '/usr/share/fonts/NotoSansCJK-Regular.ttc',
    ]
    
    # 查找第一个存在的字体文件
    font_path = None
    for path in font_paths:
        if Path(path).exists():
            font_path = path
            break
    
    if font_path:
        print(f"✓ 使用字体文件: {font_path}")
        font_list = [font_path]
    else:
        print("⚠ 未找到Noto字体文件，使用字体名称")
        font_list = ['Noto Sans CJK SC']
    
    plt.rcParams['font.family'] = ['sans-serif']
    plt.rcParams['font.sans-serif'] = font_list
    plt.rcParams['axes.unicode_minus'] = False
    plt.rcParams['mathtext.fontset'] = 'dejavusans'
    plt.rcParams['mathtext.default'] = 'it'
    
    # 强制使用文本字体
    plt.rcParams['text.usetex'] = False
    plt.rcParams['svg.fonttype'] = 'none'  # 不转为路径
    plt.rcParams['path.simplify'] = False
    
    return font_path
```

### 方案2：修改字体搜索逻辑

```python
def setup_publication_font():
    """配置顶刊级中文字体"""
    
    # 检查Noto Sans CJK SC
    import matplotlib.font_manager as fm
    
    # 方法1：直接检查
    try:
        font = fm.FontProperties(family='Noto Sans CJK SC')
        if font.get_name() == 'Noto Sans CJK SC':
            print("✓ 找到 Noto Sans CJK SC")
            plt.rcParams['font.family'] = ['Noto Sans CJK SC']
            return
    except:
        pass
    
    # 方法2：从所有字体中查找
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    for font_name in available_fonts:
        if 'Noto Sans CJK SC' in font_name or 'Noto Sans' in font_name:
            print(f"✓ 找到字体: {font_name}")
            plt.rcParams['font.family'] = [font_name]
            break
    else:
        print("⚠ 使用默认字体: DejaVu Sans")
        plt.rcParams['font.family'] = ['DejaVu Sans', 'Arial']
    
    # SVG配置
    plt.rcParams['svg.fonttype'] = 'none'
    plt.rcParams['text.usetex'] = False
    plt.rcParams['path.simplify'] = False
```

### 方案3：手动设置SVG字体（临时方案）

如果自动配置失效，可以直接编辑SVG文件：

```bash
# 替换字体
sed -i "s/font-family: 'DejaVu Sans'/font-family: 'Noto Sans CJK SC'/g" *.svg
sed -i "s/font-family: DejaVu Sans/font-family: 'Noto Sans CJK SC'/g" *.svg
```

---

## 📋 推荐的完整配置

### 修改 `publication_style.py`

```python
def setup_publication_font():
    """配置顶刊级中文字体（增强版）"""
    import matplotlib.font_manager as fm
    import warnings
    
    # 尝试多种方法找到Noto字体
    font_found = False
    
    # 方法1：直接使用名称
    try:
        test_font = fm.FontProperties(family='Noto Sans CJK SC')
        if test_font.get_name():
            plt.rcParams['font.family'] = ['Noto Sans CJK SC']
            print("✓ 顶刊字体配置: Noto Sans CJK SC (方法1)")
            font_found = True
    except:
        pass
    
    # 方法2：遍历所有字体
    if not font_found:
        available_fonts = [f.name for f in fm.fontManager.ttflist]
        for font_name in sorted(available_fonts):
            if 'Noto Sans CJK SC' in font_name:
                plt.rcParams['font.family'] = [font_name]
                print(f"✓ 顶刊字体配置: {font_name} (方法2)")
                font_found = True
                break
    
    # 方法3：使用系统字体
    if not font_found:
        import os
        font_dirs = ['/usr/share/fonts', '/usr/local/share/fonts', '~/.fonts']
        for font_dir in font_dirs:
            font_dir = os.path.expanduser(font_dir)
            if os.path.exists(font_dir):
                for root, dirs, files in os.walk(font_dir):
                    for file in files:
                        if 'NotoSansCJK' in file and file.endswith('.ttc'):
                            font_path = os.path.join(root, file)
                            try:
                                fm.fontManager.addfont(font_path)
                                plt.rcParams['font.family'] = ['Noto Sans CJK SC']
                                print(f"✓ 顶刊字体配置: {font_path} (方法3)")
                                font_found = True
                            except:
                                pass
                if font_found:
                    break
            if font_found:
                break
    
    # 失败降级
    if not font_found:
        warnings.warn("未找到Noto Sans CJK SC字体，使用默认字体")
        plt.rcParams['font.family'] = ['DejaVu Sans', 'Arial']
    
    # SVG关键配置
    plt.rcParams['svg.fonttype'] = 'none'
    plt.rcParams['text.usetex'] = False
    plt.rcParams['path.simplify'] = False
    plt.rcParams['axes.unicode_minus'] = False
    
    # 其他配置
    plt.rcParams['mathtext.fontset'] = 'dejavusans'
    plt.rcParams['mathtext.default'] = 'it'
```

---

## 🚀 执行步骤

### 步骤1：更新样式模块

```bash
cd /mnt/drive2/heke/zhihurec_datascience/src/visualization
# 编辑 publication_style.py 中的 setup_publication_font() 函数
# 使用上面的完整配置代码
```

### 步骤2：清理旧文件

```bash
cd /mnt/drive2/heke/zhihurec_datascience/output/rdd_figures
rm -f *.png *.svg
```

### 步骤3：重新生成图表

```bash
cd /mnt/drive2/heke/zhihurec_datascience
conda activate data
python src/visualization/rdd_visualization_o奖.py
```

### 步骤4：验证SVG文件

```bash
# 检查字体
grep "font-family" output/rdd_figures/fig1_mccrary_density_o奖.svg

# 应该看到：
# font-family: 'Noto Sans CJK SC', sans-serif
# 而不是：
# font-family: 'DejaVu Sans', 'Arial', sans-serif
```

---

## 🎯 替代方案（如果字体问题仍存在）

### 方案A：使用PDF格式（推荐）

如果SVG字体问题无法解决，PDF格式通常对中文支持更好：

```python
# 修改 save_figure 函数
def save_figure(fig, filename, formats=['png', 'pdf']):
    for fmt in formats:
        output_path = Path(f"output/rdd_figures/{filename}.{fmt}")
        fig.savefig(
            output_path,
            dpi=300 if fmt == 'pdf' else 600,  # PDF 300 DPI足够
            bbox_inches='tight',
            facecolor='white',
            edgecolor='none',
            # PDF特定配置
            metadata={'Title': f'{filename}'}
        )
        print(f"  - 保存: {output_path.name} ({fmt.upper()})")
```

### 方案B：使用PNG高分辨率

```bash
# 生成高分辨率PNG（1200 DPI）
python -c "
import matplotlib.pyplot as plt
plt.rcParams['figure.dpi'] = 1200
plt.rcParams['savefig.dpi'] = 1200
# 你的绘图代码
"
```

### 方案C：手动修复SVG文件

```python
#!/usr/bin/env python3
"""修复SVG文件中的字体"""
import re
from pathlib import Path

def fix_svg_font(svg_file, new_font="Noto Sans CJK SC"):
    """修复SVG字体"""
    with open(svg_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 替换字体声明
    # 模式1: font-family: 'DejaVu Sans'...
    content = re.sub(
        r"font-family:\s*['\"]([^'\"]*)['\"]",
        f"font-family: '{new_font}'",
        content
    )
    
    # 模式2: font-family=DejaVu Sans...
    content = re.sub(
        r"font-family=\s*([^',;\s]+)",
        f"font-family='{new_font}'",
        content
    )
    
    with open(svg_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✓ 修复: {svg_file}")

# 批量修复
output_dir = Path("output/rdd_figures")
for svg_file in output_dir.glob("*.svg"):
    fix_svg_font(svg_file)
```

---

## 📊 验证清单

运行以下命令验证修复效果：

```bash
# 1. 检查字体
grep -i "font-family" output/rdd_figures/*.svg | head -n 10

# 2. 检查中文是否为文本（应为<text>标签）
grep -o "<text" output/rdd_figures/*.svg | wc -l
# 应该有大量text标签

# 3. 检查中文是否为路径（不应有大量<path>标签）
grep -o "M [0-9]" output/rdd_figures/*.svg | wc -l
# 应该很少（仅用于图形，不是文字）

# 4. 在浏览器中打开SVG
firefox output/rdd_figures/fig1_mccrary_density_o奖.svg
# 检查中文是否正确显示
```

---

## 💡 最佳实践建议

### 1. 字体安装

如果系统没有Noto字体，手动安装：

```bash
# Ubuntu/Debian
sudo apt-get install fonts-noto-cjk

# CentOS/RHEL
sudo yum install google-noto-sans-cjk-fonts

# 通用方法
wget https://github.com/googlefonts/noto-cjk/releases/download/Sans2/02_unzip/02_NotoSansCJK-OTC.zip
unzip 02_NotoSansCJK-OTC.zip
sudo mkdir -p /usr/share/fonts/noto
sudo cp *.otf /usr/share/fonts/noto/
sudo fc-cache -fv
```

### 2. 字体验证

```python
import matplotlib.font_manager as fm

# 列出所有字体
available_fonts = [f.name for f in fm.fontManager.ttflist]
for font in available_fonts:
    if 'Noto' in font or 'CJK' in font:
        print(f"找到字体: {font}")
```

### 3. matplotlib缓存清理

```python
import matplotlib.pyplot as plt

# 清理缓存
import shutil
cache_dir = Path.home() / '.cache' / 'matplotlib'
if cache_dir.exists():
    shutil.rmtree(cache_dir)
    print("✓ 已清理matplotlib缓存")

# 重新启动Python进程使配置生效
```

---

## 🔧 调试命令

如果问题仍然存在，运行以下调试：

```bash
# 检查matplotlib版本
python -c "import matplotlib; print(matplotlib.__version__)"

# 列出所有可用字体
python -c "import matplotlib.font_manager as fm; print([f.name for f in fm.fontManager.ttflist])" | grep -i "noto\|cjk\|sans"

# 测试字体
python -c "
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
try:
    font = FontProperties(family='Noto Sans CJK SC')
    print('字体名称:', font.get_name())
    print('字体文件:', font.get_file())
except Exception as e:
    print('错误:', e)
"
```

---

## 📝 总结

### 问题根源
1. matplotlib的字体搜索机制不识别`Noto Sans CJK SC`
2. SVG字体回退到`DejaVu Sans`

### 解决方案优先级
1. **高优先级**：使用字体文件路径（最可靠）
2. **中优先级**：改进字体搜索逻辑
3. **低优先级**：手动修复SVG或使用PDF

### 预期效果
- SVG文件中`font-family: 'Noto Sans CJK SC'`
- 中文以`<text>`标签存储（可选择、可搜索）
- 在浏览器中正确显示中文字符

---

**文档版本**: v1.0  
**最后更新**: 2025-12-28 18:00  
**作者**: Heke
