#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速检查系统中可用的中文字体
无需sudo权限，直接运行即可
"""

import matplotlib.font_manager as fm
import os

print("=" * 70)
print("检查系统中可用的中文字体")
print("=" * 70)

# 获取所有可用字体
all_fonts = [f.name for f in fm.fontManager.ttflist]

# 查找可能包含中文的字体
chinese_fonts = []
for font in all_fonts:
    font_lower = font.lower()
    if any(keyword in font_lower for keyword in [
        'noto', 'wenquanyi', 'simhei', 'cjk', 
        'chinese', 'zh', 'han', 'unicode'
    ]):
        chinese_fonts.append(font)

# 去重并排序
chinese_fonts = sorted(set(chinese_fonts))

if chinese_fonts:
    print(f"\n✓ 找到 {len(chinese_fonts)} 个可能支持中文的字体:")
    print("-" * 70)
    for i, font in enumerate(chinese_fonts, 1):
        print(f"  {i:2d}. {font}")
    
    print("\n" + "=" * 70)
    print("推荐操作：")
    print("=" * 70)
    print("\n方案1：直接使用现有字体（推荐）")
    print(f"  修改 font_config.py，将字体列表的第一个改为:")
    print(f"  chinese_fonts = ['{chinese_fonts[0]}', ...]")
    
    print("\n方案2：如果字体不理想，使用英文标签")
    print("  在图表中使用英文标签，图注使用中文说明")
    
else:
    print("\n✗ 未找到中文字体")
    print("\n" + "=" * 70)
    print("推荐操作：")
    print("=" * 70)
    print("\n方案1：用户级别安装字体（推荐）")
    print("  执行以下命令（无需sudo）:")
    print("  ```bash")
    print("  mkdir -p ~/.local/share/fonts")
    print("  cd ~/.local/share/fonts")
    print("  wget -O NotoSansCJKSC-Regular.otf \\")
    print("    'https://github.com/googlefonts/noto-cjk/releases/download/Sans2.004/NotoSansCJKsc-Regular.otf'")
    print("  fc-cache -fv ~/.local/share/fonts")
    print("  ```")
    
    print("\n方案2：使用英文标签")
    print("  在图表中使用英文标签，图注使用中文说明")

print("\n" + "=" * 70)

# 检查matplotlib配置
print("\n当前matplotlib字体配置:")
print("-" * 70)
import matplotlib.pyplot as plt
print(f"  font.family: {plt.rcParams.get('font.family')}")
print(f"  font.sans-serif: {plt.rcParams.get('font.sans-serif')[:3]}...")
print(f"  axes.unicode_minus: {plt.rcParams.get('axes.unicode_minus')}")

print("\n" + "=" * 70)
print("完成！")
print("=" * 70)
print("\n详细说明请查看: 无sudo权限解决方案.md")
