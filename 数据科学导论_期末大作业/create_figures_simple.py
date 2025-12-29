#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Nature风格图表生成脚本
为"数字声望的符号门槛效应"研究创建高质量可视化图表
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys

# Add src/visualization to path
sys.path.insert(0, 'src/visualization')

# Import configuration
from font_config import setup_nature_style
from nature_colors import NATURE_COLORS, NATURE_PALETTE

def create_fig1():
    """
    图1：整数门槛效应总览图
    
    展示30个不同粉丝数门槛的RDD效应大小和显著性
    
    Y轴：效应大小（Delta Log Followers）
    X轴：粉丝数门槛（对数坐标）
    """
    
    print("=" * 70)
    print("图1：整数门槛效应总览")
    print("=" * 70)
    print("说明：展示30个不同粉丝数门槛处的RDD效应")
    print("      红色圆点：显著效应(p<0.05)的整数门槛")
    print("      蓝色圆点：不显著效应(p>=0.05)的整数门槛")
    print("      灰色方点：随机非整数门槛（对照组）")
    print("=" * 70)
    
    # Set Nature style
    setup_nature_style()
    
    # Read data
    print("\n读取数据...")
    df = pd.read_csv('output/mechanism9_integer_threshold_results.csv')
    print(f"  加载了{len(df)}个门槛的RDD分析结果")
    
    # Process data
    df['effect'] = df['coefficient']  # RDD效应系数
    df['significant'] = df['p_value'] < 0.05  # 显著性判断
    df['se'] = df['coefficient'].abs() / df['t_stat'].abs()  # 标准误
    
    # Deduplicate
    df_unique = df.drop_duplicates(subset=['threshold'], keep='first').copy()
    df_unique = df_unique.sort_values('threshold')
    
    # Create figure
    print("\n生成图表...")
    fig, ax = plt.subplots(figsize=(10, 5.5))
    
    # Determine colors and markers
    colors = []
    markers = []
    for idx, row in df_unique.iterrows():
        if row['significant']:
            colors.append(NATURE_COLORS['red'])  # 显著：红色
        else:
            colors.append(NATURE_COLORS['blue'])  # 不显著：蓝色
        
        if row['type'] in ['thousand_integer', 'hundred_integer']:
            markers.append('o')  # 整数门槛：圆点
        else:
            markers.append('s')  # 随机门槛：方点
    
    # Plot scatter + error bars
    for idx, row in df_unique.iterrows():
        ax.errorbar(row['threshold'], row['effect'], 
                   yerr=row['se'],
                   fmt=markers[idx], 
                   color=colors[idx],
                   markersize=10,
                   capsize=5,
                   capthick=1.5,
                   linewidth=1.8,
                   alpha=0.85,
                   label=f"{row['threshold']}" if idx == 0 else "")
    
    # Add zero reference line
    ax.axhline(0, color='black', linestyle='--', linewidth=1.2, alpha=0.7,
               label='零参考线 (无效应)')
    
    # Add reference lines for integer thresholds
    integer_thresholds = [500, 1000, 10000]
    for th in integer_thresholds:
        ax.axvline(th, color=NATURE_COLORS['gray'], linestyle=':', 
                  linewidth=0.8, alpha=0.6)
    
    # Set axes labels and title
    ax.set_xlabel('粉丝数门槛（Followers，对数坐标）', fontsize=12, fontweight='bold')
    ax.set_ylabel('RDD效应大小 (Delta Log Followers)', fontsize=12, fontweight='bold')
    ax.set_title('整数门槛效应总览：符号化数字扭曲流量分配', 
                 fontsize=14, fontweight='bold', pad=15)
    
    # Log X axis
    ax.set_xscale('log')
    
    # Format X axis labels
    ax.set_xticks([500, 1000, 5000, 10000, 50000, 100000, 500000, 1000000])
    ax.set_xticklabels(['0.5K', '1K', '5K', '10K', '50K', '100K', '500K', '1M'])
    
    # Add grid
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.4)
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Add legend
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor=NATURE_COLORS['red'],
                markersize=10, label='整数门槛（显著 p<0.05）'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor=NATURE_COLORS['blue'],
                markersize=10, label='整数门槛（不显著 p>=0.05）'),
        Line2D([0], [0], marker='s', color='w', markerfacecolor=NATURE_COLORS['gray'],
                markersize=10, label='随机非整数门槛（对照）'),
        Line2D([0], [0], color='black', linestyle='--', linewidth=1.2,
                label='零参考线（无效应）')
    ]
    ax.legend(handles=legend_elements, loc='upper right', 
             frameon=True, fancybox=True, framealpha=0.95, 
             fontsize=10, title='图例', title_fontsize=11)
    
    # Add annotation box
    textstr = '核心发现：\n• 整数门槛(1K, 10K)效应显著为负\n• 随机门槛效应接近零\n• 符号化数字扭曲流量分配'
    props = dict(boxstyle='round', facecolor='wheat', alpha=0.5)
    ax.text(0.02, 0.98, textstr, transform=ax.transAxes, fontsize=9,
            verticalalignment='top', bbox=props)
    
    plt.tight_layout()
    
    # Create output directories
    os.makedirs('output/figures/svg', exist_ok=True)
    os.makedirs('output/figures/png', exist_ok=True)
    
    # Save
    print("\n保存图表...")
    plt.savefig('output/figures/svg/fig1_threshold_overview.svg', 
                format='svg', dpi=300, bbox_inches='tight')
    plt.savefig('output/figures/png/fig1_threshold_overview.png', 
                format='png', dpi=300, bbox_inches='tight')
    print("  ✓ SVG: output/figures/svg/fig1_threshold_overview.svg")
    print("  ✓ PNG: output/figures/png/fig1_threshold_overview.png")
    
    plt.close()
    
    # Print statistics
    print("\n统计摘要：")
    print(f"  门槛总数: {len(df_unique)}")
    print(f"  显著效应: {df_unique['significant'].sum()} ({df_unique['significant'].sum()/len(df_unique)*100:.1f}%)")
    print(f"  不显著: {(~df_unique['significant']).sum()} ({(~df_unique['significant']).sum()/len(df_unique)*100:.1f}%)")
    print(f"  平均效应: {df_unique['effect'].mean():.4f}")
    print(f"  最大效应: {df_unique['effect'].abs().max():.4f} (门槛={df_unique.loc[df_unique['effect'].abs().idxmax(), 'threshold']})")
    
    print("\n图1生成完成！")


def create_fig2a():
    """
    图2a：不同类型门槛的箱线图
    
    使用箱线图展示三种类型门槛的RDD效应分布
    """
    
    print("\n" + "=" * 70)
    print("图2a：不同类型门槛的效应分布（箱线图）")
    print("=" * 70)
    print("说明：使用箱线图比较三种门槛类型的RDD效应分布")
    print("      箱体：四分位数范围（IQR）")
    print("      中线：中位数")
    print("      胡须：1.5倍IQR范围")
    print("=" * 70)
    
    # Set Nature style
    setup_nature_style()
    
    # Read data
    print("\n读取数据...")
    df = pd.read_csv('output/mechanism9_integer_threshold_results.csv')
    print(f"  加载了{len(df)}个门槛的RDD分析结果")
    
    # Process data
    df['effect'] = df['coefficient']
    
    # Create figure
    print("\n生成图表...")
    fig, ax = plt.subplots(figsize=(8, 5.5))
    
    # Type order and labels
    type_order = ['thousand_integer', 'hundred_integer', 'random_non_integer']
    type_labels = ['千整数门槛\n(如1K, 10K)', '百整数门槛\n(如50K, 100K)', '随机非整数\n(对照)']
    type_colors = [NATURE_COLORS['blue'], NATURE_COLORS['green'], NATURE_COLORS['gray']]
    type_colors_light = ['#ADD8E6', '#90EE90', '#D3D3D3']  # Light colors for box fill
    
    # Create boxplot
    boxplot = sns.boxplot(data=df, x='type', y='effect', 
                         order=type_order,
                         palette=type_colors_light,
                         width=0.6,
                         ax=ax,
                         linewidth=1.5,
                         showmeans=True,
                         meanprops={"marker":"D", "markerfacecolor":"red", "markeredgecolor":"red", "markersize":8})
    
    # Add individual points with jitter
    for i, t in enumerate(type_order):
        type_data = df[df['type'] == t]
        x_jitter = np.random.normal(i, 0.08, size=len(type_data))
        ax.scatter(x_jitter, type_data['effect'], 
                  color=type_colors[i], alpha=0.6, s=30, 
                  edgecolor='black', linewidth=0.5)
    
    # Set axes
    ax.set_xlabel('门槛类型', fontsize=12, fontweight='bold')
    ax.set_ylabel('RDD效应大小 (Delta Log Followers)', fontsize=12, fontweight='bold')
    ax.set_title('不同类型门槛的效应分布（箱线图）', 
                 fontsize=14, fontweight='bold', pad=15)
    ax.set_xticklabels(type_labels, fontsize=11)
    ax.axhline(0, color='black', linestyle='--', linewidth=1.2, alpha=0.7,
               label='零参考线（无效应）')
    
    # Add grid
    ax.grid(True, alpha=0.3, axis='y', linestyle='--', linewidth=0.4)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_axisbelow(True)
    
    # Add legend
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], color='black', linestyle='--', linewidth=1.2,
                label='零参考线（无效应）'),
        Line2D([0], [0], marker='D', color='w', markerfacecolor='red',
                markersize=8, label='均值'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='gray',
                markersize=8, label='单个门槛')
    ]
    ax.legend(handles=legend_elements, loc='lower left', 
             frameon=True, fancybox=True, framealpha=0.95, 
             fontsize=10, title='图例', title_fontsize=11)
    
    plt.tight_layout()
    
    # Save
    print("\n保存图表...")
    plt.savefig('output/figures/svg/fig2a_boxplot.svg', 
                format='svg', dpi=300, bbox_inches='tight')
    plt.savefig('output/figures/png/fig2a_boxplot.png', 
                format='png', dpi=300, bbox_inches='tight')
    print("  ✓ SVG: output/figures/svg/fig2a_boxplot.svg")
    print("  ✓ PNG: output/figures/png/fig2a_boxplot.png")
    
    plt.close()
    
    # Print statistics
    print("\n统计摘要：")
    for t, label in zip(type_order, type_labels):
        type_data = df[df['type'] == t]
        print(f"  {label}")
        print(f"    样本数: {len(type_data)}")
        print(f"    均值: {type_data['effect'].mean():.4f}")
        print(f"    中位数: {type_data['effect'].median():.4f}")
        print(f"    标准差: {type_data['effect'].std():.4f}")
        print(f"    四分位数范围: [{type_data['effect'].quantile(0.25):.4f}, "
              f"{type_data['effect'].quantile(0.75):.4f}]")
    
    print("\n图2a生成完成！")


def create_fig2b():
    """
    图2b：不同类型门槛的小提琴图
    
    使用小提琴图展示三种类型门槛的RDD效应分布形状
    """
    
    print("\n" + "=" * 70)
    print("图2b：不同类型门槛的效应分布（小提琴图）")
    print("=" * 70)
    print("说明：使用小提琴图展示效应分布的形状和密度")
    print("      宽度：数据密度")
    print("      内部箱线：四分位数范围")
    print("=" * 70)
    
    # Set Nature style
    setup_nature_style()
    
    # Read data
    print("\n读取数据...")
    df = pd.read_csv('output/mechanism9_integer_threshold_results.csv')
    print(f"  加载了{len(df)}个门槛的RDD分析结果")
    
    # Process data
    df['effect'] = df['coefficient']
    
    # Create figure
    print("\n生成图表...")
    fig, ax = plt.subplots(figsize=(8, 5.5))
    
    # Type order and labels
    type_order = ['thousand_integer', 'hundred_integer', 'random_non_integer']
    type_labels = ['千整数门槛\n(如1K, 10K)', '百整数门槛\n(如50K, 100K)', '随机非整数\n(对照)']
    type_colors = [NATURE_COLORS['blue'], NATURE_COLORS['green'], NATURE_COLORS['gray']]
    
    # Create violin plot
    violinplot = sns.violinplot(data=df, x='type', y='effect',
                                order=type_order,
                                palette=type_colors,
                                width=0.8,
                                cut=0,
                                inner='box',
                                linewidth=1.5,
                                ax=ax)
    
    # Set axes
    ax.set_xlabel('门槛类型', fontsize=12, fontweight='bold')
    ax.set_ylabel('RDD效应大小 (Delta Log Followers)', fontsize=12, fontweight='bold')
    ax.set_title('不同类型门槛的效应分布（小提琴图）', 
                 fontsize=14, fontweight='bold', pad=15)
    ax.set_xticklabels(type_labels, fontsize=11)
    ax.axhline(0, color='black', linestyle='--', linewidth=1.2, alpha=0.7,
               label='零参考线（无效应）')
    
    # Add grid
    ax.grid(True, alpha=0.3, axis='y', linestyle='--', linewidth=0.4)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_axisbelow(True)
    
    # Add annotation
    textstr = '小提琴宽度代表数据密度\n宽度越宽，数据越集中'
    props = dict(boxstyle='round', facecolor='lightblue', alpha=0.5)
    ax.text(0.98, 0.02, textstr, transform=ax.transAxes, fontsize=9,
            verticalalignment='bottom', horizontalalignment='right', bbox=props)
    
    # Add legend
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], color='black', linestyle='--', linewidth=1.2,
                label='零参考线（无效应）')
    ]
    ax.legend(handles=legend_elements, loc='upper left', 
             frameon=True, fancybox=True, framealpha=0.95, 
             fontsize=10, title='图例', title_fontsize=11)
    
    plt.tight_layout()
    
    # Save
    print("\n保存图表...")
    plt.savefig('output/figures/svg/fig2b_violinplot.svg', 
                format='svg', dpi=300, bbox_inches='tight')
    plt.savefig('output/figures/png/fig2b_violinplot.png', 
                format='png', dpi=300, bbox_inches='tight')
    print("  ✓ SVG: output/figures/svg/fig2b_violinplot.svg")
    print("  ✓ PNG: output/figures/png/fig2b_violinplot.png")
    
    plt.close()
    
    # Print statistics
    print("\n统计摘要：")
    for t, label in zip(type_order, type_labels):
        type_data = df[df['type'] == t]
        print(f"  {label}")
        print(f"    样本数: {len(type_data)}")
        print(f"    均值: {type_data['effect'].mean():.4f}")
        print(f"    中位数: {type_data['effect'].median():.4f}")
        print(f"    标准差: {type_data['effect'].std():.4f}")
    
    print("\n图2b生成完成！")


if __name__ == '__main__':
    try:
        create_fig1()
        create_fig2a()
        create_fig2b()
        print("\n" + "=" * 70)
        print("所有图表生成完成！")
        print("=" * 70)
        print("\n生成的图表：")
        print("  1. fig1_threshold_overview.svg/png - 整数门槛效应总览")
        print("  2. fig2a_boxplot.svg/png - 不同类型门槛的箱线图")
        print("  3. fig2b_violinplot.svg/png - 不同类型门槛的小提琴图")
        print("\n文件位置：")
        print("  SVG格式（矢量图，适合论文）: output/figures/svg/")
        print("  PNG格式（位图，适合演示）: output/figures/png/")
        print("=" * 70)
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
