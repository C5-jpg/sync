#!/usr/bin/env python3
"""
SVG字体诊断脚本

检查matplotlib字体配置和SVG文件中的字体问题
"""

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from pathlib import Path
import re

print("=" * 80)
print("SVG字体诊断工具")
print("=" * 80)

# ============================================================================
# 1. 检查系统字体
# ============================================================================

print("\n[1] 检查系统可用的中文字体...")
available_fonts = set([f.name for f in fm.fontManager.ttflist])

chinese_fonts = []
for font in sorted(available_fonts):
    if any(keyword in font.lower() for keyword in 
           ['noto', 'cjk', 'han', 'simhei', 'yahei', 'pingfang', 'wenquanyi']):
        chinese_fonts.append(font)

print(f"  找到 {len(chinese_fonts)} 个中文字体:")
for font in chinese_fonts[:20]:
    print(f"    - {font}")

# 检查Noto字体
noto_fonts = [f for f in available_fonts if 'noto' in f.lower()]
print(f"\n  Noto字体列表 ({len(noto_fonts)} 个):")
for font in noto_fonts[:15]:
    print(f"    - {font}")

# ============================================================================
# 2. 测试字体渲染
# ============================================================================

print("\n[2] 测试中文渲染...")

test_fonts = [
    'Noto Sans CJK SC',
    'Noto Sans CJK',
    'Source Han Sans SC',
    'SimHei',
    'DejaVu Sans'
]

for font_name in test_fonts:
    try:
        font = fm.FontProperties(family=font_name)
        if font.get_name():
            print(f"  [OK] {font_name}: 可用")
        else:
            print(f"  [FAIL] {font_name}: 字体名无法识别")
    except Exception as e:
        print(f"  [ERROR] {font_name}: {e}")

# ============================================================================
# 3. 检查现有SVG文件
# ============================================================================

print("\n[3] 检查现有SVG文件的字体配置...")

svg_dir = Path("output/rdd_figures")
if svg_dir.exists():
    svg_files = list(svg_dir.glob("*.svg"))
    
    for svg_file in svg_files[:3]:  # 检查前3个文件
        print(f"\n  文件: {svg_file.name}")
        
        with open(svg_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取font-family
        font_pattern = r'font-family\s*[:=]\s*[\'"]([^\'"]*)[\'"]'
        font_matches = re.findall(font_pattern, content)
        
        if font_matches:
            unique_fonts = set(font_matches)
            print(f"    字体: {', '.join(list(unique_fonts))[:5]}")
        
        # 检查文本标签数量
        text_count = content.count('<text')
        path_count = content.count('<path d="M')
        print(f"    <text>标签: {text_count}, <path>标签: {path_count}")
        
        # 提取一些中文文本
        chinese_pattern = r'>[\u4e00-\u9fff]+)<'
        chinese_texts = re.findall(chinese_pattern, content)
        if chinese_texts:
            print(f"    中文示例: {chinese_texts[0] if len(chinese_texts) > 0 else '无'}")
else:
    print("  [WARN] SVG目录不存在")

# ============================================================================
# 4. 建议解决方案
# ============================================================================

print("\n[4] 建议解决方案...")

print("""
  方案A：使用PDF格式（最可靠）
  ----------------------------------------
  PDF格式对中文支持更好，不会有字体问题
  
  修改 save_figure 函数：
    def save_figure(fig, filename, formats=['png', 'pdf']):
        for fmt in formats:
            output_path = Path(f"output/rdd_figures/{filename}.{fmt}")
            fig.savefig(
                output_path,
                dpi=600,
                bbox_inches='tight',
                facecolor='white',
                edgecolor='none',
            )
            print(f"  [SAVE] {output_path.name}")

  方案B：强制SVG使用文本字体
  ----------------------------------------
  
  修改 setup_publication_style 函数，添加：
    plt.rcParams['svg.fonttype'] = 'none'  # 强制使用文本，不转为路径
    plt.rcParams['text.usetex'] = False  # 不使用LaTeX
    plt.rcParams['path.simplify'] = False  # 不简化路径
  
  方案C：手动修复SVG文件
  ----------------------------------------
  使用Python脚本替换SVG中的字体：
  
    import re
    from pathlib import Path
    
    def fix_svg_font(svg_file, new_font="Noto Sans CJK SC"):
        with open(svg_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 替换所有字体声明
        content = re.sub(
            r"font-family:\s*[\"\'][^\"\']*[\"\']",
            "font-family: 'Noto Sans CJK SC'",
            content
        )
        
        with open(svg_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"  [FIX] {svg_file.name}")
    
    # 批量修复
    output_dir = Path("output/rdd_figures")
    for svg_file in output_dir.glob("*.svg"):
        fix_svg_font(svg_file)
""")

# ============================================================================
# 5. 生成测试图表
# ============================================================================

print("\n[5] 生成测试图表...")

# 清理matplotlib缓存
import matplotlib
matplotlib.rcParams['svg.fonttype'] = 'none'
matplotlib.rcParams['text.usetex'] = False

# 尝试使用Noto Sans CJK SC
try:
    fig, ax = plt.subplots(figsize=(8, 6))
    
    # 设置字体
    plt.rcParams['font.family'] = ['Noto Sans CJK SC']
    
    ax.plot([1, 2, 3], [1, 2, 3], label='测试曲线')
    ax.set_xlabel('X轴', fontsize=12)
    ax.set_ylabel('Y轴', fontsize=12)
    ax.set_title('测试图表：中文显示', fontsize=14, fontweight='bold')
    ax.legend()
    
    # 保存为SVG
    output_path = Path("output/test_chinese_svg.svg")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    fig.savefig(
        output_path,
        dpi=600,
        bbox_inches='tight',
        facecolor='white',
        edgecolor='none',
        format='svg'
    )
    plt.close(fig)
    
    # 检查生成的SVG
    with open(output_path, 'r', encoding='utf-8') as f:
        svg_content = f.read()
    
    # 提取字体
    font_match = re.search(r'font-family=["\']([^"\']*)["\']', svg_content)
    if font_match:
        actual_font = font_match.group(1)
        print(f"  [TEST] 测试SVG已生成: {output_path.name}")
        print(f"  [FONT] 实际字体: {actual_font}")
        
        if 'Noto' in actual_font or 'CJK' in actual_font:
            print(f"  [SUCCESS] 字体配置成功！")
        else:
            print(f"  [FAIL] 字体配置失败，使用的是: {actual_font}")
    else:
        print(f"  [WARN] 无法检测字体")
    
    print(f"\n  [VIEW] 请打开文件检查中文显示:")
    print(f"  {output_path.absolute()}")
    
except Exception as e:
    print(f"  [ERROR] 生成测试图表失败: {e}")
    import traceback
    traceback.print_exc()

# ============================================================================
# 总结
# ============================================================================

print("\n" + "=" * 80)
print("诊断完成")
print("=" * 80)
print("""
  推荐行动：
  -----------
  1. 运行此诊断脚本了解系统字体状态
  2. 如果方案A-C都无法解决，使用PDF格式
  3. PDF格式对论文投稿也更好
  4. 生成图表后，在浏览器中打开验证
""")
