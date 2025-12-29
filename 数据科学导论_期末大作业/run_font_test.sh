#!/bin/bash
# 一键测试字体并生成图表
# 无需sudo权限，使用系统现有字体

echo "========================================================================"
echo "字体测试和图表生成一键脚本"
echo "========================================================================"
echo ""

# 进入项目目录
cd /mnt/drive2/heke/data_science/数据科学导论_期末大作业

# 步骤1：检查系统字体
echo "[1/4] 检查系统字体..."
python check_chinese_font.py

echo ""
echo "========================================================================"
echo "[2/4] 创建测试脚本..."
echo "========================================================================"
echo ""

# 创建字体测试脚本
cat > test_chinese_display.py << 'PYTHONEOF'
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试现有字体是否支持中文显示
"""

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import os

print("=" * 70)
print("测试现有字体中文显示")
print("=" * 70)

# 要测试的字体列表
test_fonts = [
    'Noto Sans CJK JP',
    'Noto Serif CJK JP',
    'Noto Mono',
    'Noto Sans Mono',
    'STIXNonUnicode'
]

# 获取可用字体
available_fonts = [f.name for f in fm.fontManager.ttflist]
test_fonts = [f for f in test_fonts if f in available_fonts]

if not test_fonts:
    print("\n✗ 未找到可测试的字体")
    print("\n请使用英文标签方案")
    exit(1)

print(f"\n将测试 {len(test_fonts)} 个字体:")
for i, font in enumerate(test_fonts, 1):
    print(f"  {i}. {font}")

# 创建测试图表
print("\n" + "=" * 70)
print("创建测试图表...")
print("=" * 70)

n_fonts = len(test_fonts)
fig, axes = plt.subplots(n_fonts, 1, figsize=(10, 3*n_fonts))

# 测试文本
test_texts = [
    '整数门槛效应',
    '粉丝数',
    '效应大小',
    '显著性检验',
    '数据分析'
]

for idx, font in enumerate(test_fonts):
    ax = axes[idx] if n_fonts > 1 else axes
    
    # 设置字体
    plt.rcParams['font.sans-serif'] = [font]
    plt.rcParams['axes.unicode_minus'] = False
    
    # 生成测试数据
    x = np.linspace(0, 10, 100)
    y = np.sin(x)
    
    # 绘制
    ax.plot(x, y, linewidth=2, color='#E64B35')
    ax.set_title(f'测试字体: {font} | 整数门槛效应', fontsize=12, fontweight='bold')
    ax.set_xlabel('粉丝数', fontsize=10)
    ax.set_ylabel('效应大小', fontsize=10)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.text(5, 0.5, f'测试: {test_texts[idx % len(test_texts)]}', 
            fontsize=14, ha='center', bbox=dict(facecolor='white', alpha=0.8))

plt.tight_layout()

# 保存测试图表
output_file = 'test_chinese_fonts.png'
plt.savefig(output_file, dpi=150, bbox_inches='tight')
plt.close()

print(f"\n✓ 测试图表已保存: {output_file}")
print(f"  请检查文件，确认中文是否正常显示")
print(f"\n如果中文显示正常，建议使用: {test_fonts[0]}")

print("\n" + "=" * 70)
print("测试完成！")
print("=" * 70)
print("\n下一步:")
print(f"1. 查看测试图表: {output_file}")
print(f"2. 选择显示正常的字体（推荐: {test_fonts[0]}）")
print("3. 修改 font_config.py 使用该字体")
print("4. 生成可视化图表")
PYTHONEOF

echo "✓ 测试脚本已创建"
echo ""

# 步骤3：运行字体测试
echo "========================================================================"
echo "[3/4] 运行字体测试..."
echo "========================================================================"
echo ""

python test_chinese_display.py

# 步骤4：显示结果
echo ""
echo "========================================================================"
echo "[4/4] 测试完成！"
echo "========================================================================"
echo ""
echo "请查看 test_chinese_fonts.png 文件，确认中文显示情况"
echo ""
echo "如果中文显示正常："
echo "  1. 修改 src/visualization/font_config.py"
echo "  2. 将 chinese_fonts 列表的第一个改为 'Noto Sans CJK JP'"
echo "  3. 运行: cd src/visualization && python fig1_threshold_overview.py"
echo ""
echo "如果中文显示为方框："
echo "  请使用英文标签方案（见 字体问题最终解决方案.md）"
echo ""
echo "========================================================================"
echo "完成！"
echo "========================================================================"
