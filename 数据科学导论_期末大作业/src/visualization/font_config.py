#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
字体配置文件 - 简化可靠版
解决Ubuntu环境下中文显示问题
适用于Nature风格可视化
"""

import matplotlib.pyplot as plt
from matplotlib import rcParams
import matplotlib.font_manager as fm
import warnings
warnings.filterwarnings('ignore')

def setup_nature_fonts():
    """
    设置Nature期刊字体 - 优先使用中文字体
    简化版：直接设置字体，不依赖缓存清理
    """
    
    # 字体大小（Nature标准）
    rcParams['font.size'] = 9
    rcParams['axes.labelsize'] = 10
    rcParams['axes.titlesize'] = 12
    rcParams['xtick.labelsize'] = 8
    rcParams['ytick.labelsize'] = 8
    rcParams['legend.fontsize'] = 8
    rcParams['figure.titlesize'] = 12
    rcParams['axes.titleweight'] = 'bold'
    
    # 获取所有可用字体
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    
    # 尝试加载中文字体（按优先级）
    chinese_fonts = [
        'Noto Sans CJK SC',      # Google开源字体（推荐，简体中文）
        'Noto Sans CJK TC',      # 繁体中文
        'Noto Sans CJK JP',      # 日文
        'Noto Sans CJK HK',      # 香港繁体
        'WenQuanYi Micro Hei',    # 文泉驿微米黑
        'WenQuanYi Zen Hei',       # 文泉驿正黑
        'SimHei',                    # 黑体
        'DejaVu Sans'               # 后备字体（无中文）
    ]
    
    font_found = False
    for font in chinese_fonts:
        # 检查字体是否可用（不区分大小写）
        font_available = any(font.lower() in f.lower() for f in available_fonts)
        
        if font_available:
            # 设置字体
            rcParams['font.sans-serif'] = [font] + rcParams['font.sans-serif']
            rcParams['font.family'] = 'sans-serif'
            
            print(f"✓ 使用字体: {font}")
            font_found = True
            break
    
    if not font_found:
        print("⚠ 警告: 未找到可用的中文字体")
        print(f"  检测到的CJK字体: {[f for f in available_fonts if 'CJK' in f or 'Noto' in f]}")
        print("  使用默认字体（可能无法显示中文）")
        rcParams['font.family'] = 'sans-serif'
    
    return font_found

def setup_nature_style():
    """
    设置Nature期刊整体风格
    包括线条、颜色、网格等
    """
    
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
    rcParams['savefig.transparent'] = False
    
    # 颜色
    rcParams['axes.edgecolor'] = 'black'
    rcParams['axes.facecolor'] = 'white'
    rcParams['grid.color'] = '#CCCCCC'
    rcParams['figure.facecolor'] = 'white'
    
    # 负号处理
    rcParams['axes.unicode_minus'] = False
    
    # 设置字体
    setup_nature_fonts()

def test_chinese_font():
    """
    测试中文字体是否正常工作
    """
    import tempfile
    import os
    
    # 设置字体
    setup_nature_style()
    
    fig, ax = plt.subplots(figsize=(8, 5))
    
    # 测试各种中文文本
    ax.set_title('测试中文：整数门槛效应总览', fontsize=14, fontweight='bold')
    ax.set_xlabel('粉丝数门槛（Followers，对数坐标）', fontsize=12)
    ax.set_ylabel('RDD效应大小 (Delta Log Followers)', fontsize=12)
    
    # 添加一些测试文本
    ax.text(0.5, 0.5, '中文显示测试\n符号门槛效应\n流量分配扭曲', 
            ha='center', va='center', fontsize=12, 
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    # 保存到临时文件
    temp_file = tempfile.mktemp(suffix='.png')
    plt.savefig(temp_file, dpi=150, bbox_inches='tight')
    plt.close()
    
    # 检查文件大小
    file_size = os.path.getsize(temp_file)
    print(f"\n测试文件大小: {file_size} bytes")
    
    if file_size > 20000:  # 如果文件足够大，说明字体正常
        print("✓ 中文字体测试通过")
        print(f"  临时测试文件: {temp_file}")
        return True
    else:
        print("✗ 中文字体测试失败（文件太小）")
        os.remove(temp_file)
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("Nature字体配置测试（简化可靠版）")
    print("=" * 60)
    
    # 显示可用中文字体
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    chinese_font_names = sorted(list(set([
        f for f in available_fonts 
        if any(name in f.lower() for name in ['noto', 'wenquanyi', 'simhei', 'cjk'])
    ])))
    
    print(f"\n共找到 {len(chinese_font_names)} 个中文字体:")
    for font in chinese_font_names[:10]:  # 只显示前10个
        print(f"  - {font}")
    if len(chinese_font_names) > 10:
        print(f"  ... 还有 {len(chinese_font_names)-10} 个字体")
    
    # 测试配置
    print("\n测试Nature风格配置...")
    setup_nature_style()
    
    # 测试中文显示
    print("\n测试中文字体显示...")
    test_chinese_font()
    
    print("\n" + "=" * 60)
