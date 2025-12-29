#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
步骤6：创建Nature风格图表
使用高质量字体和专业配色方案
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from matplotlib import rcParams
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# 设置matplotlib使用SVG格式
matplotlib.use('Agg')

# 设置Nature风格
plt.style.use('seaborn-v0_8-whitegrid')

# Nature期刊常用的颜色方案
NATURE_COLORS = {
    'red': '#E64B35',
    'blue': '#4DBBD5',
    'green': '#00A087',
    'purple': '#3C5488',
    'orange': '#F39B7F',
    'yellow': '#8491B4',
    'pink': '#91D1C2',
    'gray': '#7E6148'
}

# 尝试设置中文字体
def setup_chinese_font():
    """设置中文字体支持"""
    try:
        # 尝试使用系统字体
        fonts = ['Noto Sans CJK SC', 'WenQuanYi Micro Hei', 'SimHei', 'DejaVu Sans']
        for font in fonts:
            try:
                rcParams['font.sans-serif'] = [font] + rcParams['font.sans-serif']
                rcParams['axes.unicode_minus'] = False
                # 测试字体是否可用
                fig, ax = plt.subplots()
                ax.set_title('测试中文')
                plt.close(fig)
                print(f"使用字体: {font}")
                return True
            except:
                continue
        print("警告: 无法加载中文字体，使用默认字体")
        return False
    except Exception as e:
        print(f"字体设置错误: {e}")
        return False

# 设置Nature字体和参数
def setup_nature_style():
    """设置Nature期刊风格"""
    # 字体大小
    rcParams['font.size'] = 9
    rcParams['axes.labelsize'] = 10
    rcParams['axes.titlesize'] = 11
    rcParams['xtick.labelsize'] = 8
    rcParams['ytick.labelsize'] = 8
    rcParams['legend.fontsize'] = 8
    rcParams['figure.titlesize'] = 12
    
    # 线条粗细
    rcParams['axes.linewidth'] = 0.8
    rcParams['grid.linewidth'] = 0.3
    rcParams['lines.linewidth'] = 1.0
    rcParams['patch.linewidth'] = 0.5
    
    # 图形参数
    rcParams['figure.dpi'] = 300
    rcParams['savefig.dpi'] = 300
    rcParams['savefig.format'] = 'png'
    rcParams['savefig.bbox'] = 'tight'
    rcParams['savefig.pad_inches'] = 0.05
    
    # 颜色
    rcParams['axes.edgecolor'] = 'black'
    rcParams['axes.facecolor'] = 'white'
    rcParams['grid.color'] = 'lightgray'
    
    # 中文字符处理
    setup_chinese_font()

# 创建RDD可视化
def create_rdd_visualization(df, threshold, bandwidth, title_suffix, filename):
    """创建RDD可视化图表"""
    print(f"创建图表: {filename}")
    
    # 筛选数据
    sample = df[(df['followers'] >= threshold - bandwidth) & 
                (df['followers'] <= threshold + bandwidth)].copy()
    
    # 创建图表
    fig, ax = plt.subplots(figsize=(6, 4.5))
    
    # 散点图
    ax.scatter(sample[sample['followers'] <= threshold]['followers'], 
              sample[sample['followers'] <= threshold]['CTR'],
              s=8, alpha=0.4, color=NATURE_COLORS['blue'], label='Below threshold')
    ax.scatter(sample[sample['followers'] > threshold]['followers'], 
              sample[sample['followers'] > threshold]['CTR'],
              s=8, alpha=0.4, color=NATURE_COLORS['red'], label='Above threshold')
    
    # 拟合线
    left_data = sample[sample['followers'] <= threshold]
    right_data = sample[sample['followers'] > threshold]
    
    if len(left_data) > 0:
        z_left = np.polyfit(left_data['followers'], left_data['CTR'], 1)
        p_left = np.poly1d(z_left)
        x_left = np.linspace(left_data['followers'].min(), threshold, 50)
        ax.plot(x_left, p_left(x_left), color=NATURE_COLORS['blue'], linewidth=2)
    
    if len(right_data) > 0:
        z_right = np.polyfit(right_data['followers'], right_data['CTR'], 1)
        p_right = np.poly1d(z_right)
        x_right = np.linspace(threshold, right_data['followers'].max(), 50)
        ax.plot(x_right, p_right(x_right), color=NATURE_COLORS['red'], linewidth=2)
    
    # 门槛线
    ax.axvline(threshold, color='black', linestyle='--', linewidth=1.5, alpha=0.7)
    
    # 标签和标题
    ax.set_xlabel('Followers', fontsize=10)
    ax.set_ylabel('CTR', fontsize=10)
    ax.set_title(f'Threshold = {threshold} {title_suffix}', fontsize=11)
    ax.legend(loc='best', frameon=True, fancybox=True, framealpha=0.9)
    
    # Nature风格调整
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(True, alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    plt.savefig(f'output/figures/{filename}.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  保存: output/figures/{filename}.png")

# 创建机制2的多阈值图表
def create_mechanism2_figures(results_file):
    """创建机制2分析图表"""
    print("\n创建机制2图表...")
    
    df = pd.read_csv(results_file)
    
    # 图1: 断点效应趋势
    fig, ax = plt.subplots(figsize=(6, 4))
    
    ax.errorbar(df['threshold'], df['discontinuity'], yerr=df['discontinuity_se'], 
                fmt='o-', capsize=5, capthick=1, linewidth=1.5,
                color=NATURE_COLORS['blue'], markersize=6)
    ax.axhline(0, color='black', linestyle='--', linewidth=1, alpha=0.7)
    
    ax.set_xlabel('Threshold', fontsize=10)
    ax.set_ylabel('Discontinuity Effect (ΔCTR)', fontsize=10)
    ax.set_title('Discontinuity Effect Trend', fontsize=11)
    ax.set_xscale('log')
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    plt.tight_layout()
    plt.savefig('output/figures/fig4_discontinuity_trend.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("  保存: fig4_discontinuity_trend.png")
    
    # 图2: 显著性边界
    fig, ax = plt.subplots(figsize=(6, 4))
    
    colors = [NATURE_COLORS['red'] if p < 0.05 else NATURE_COLORS['blue'] 
              for p in df['discontinuity_p']]
    ax.bar(range(len(df)), df['discontinuity'], yerr=df['discontinuity_se'], 
           color=colors, alpha=0.7, capsize=5, error_kw={'linewidth': 1})
    ax.axhline(0, color='black', linestyle='--', linewidth=1)
    
    ax.set_xticks(range(len(df)))
    ax.set_xticklabels([f'{int(t/1000)}K' if t >= 1000 else str(t) for t in df['threshold']], 
                      rotation=45, ha='right')
    ax.set_xlabel('Threshold', fontsize=10)
    ax.set_ylabel('Effect (ΔCTR)', fontsize=10)
    ax.set_title('Significance Boundary', fontsize=11)
    ax.grid(True, alpha=0.3, axis='y', linestyle='--')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    plt.tight_layout()
    plt.savefig('output/figures/fig4_significance_boundary.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("  保存: fig4_significance_boundary.png")

# 创建机制3图表
def create_mechanism3_figures():
    """创建机制3分析图表"""
    print("\n创建机制3图表...")
    
    df = pd.read_csv('output/mechanism3_activity_heterogeneity.csv')
    
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    
    # 子图1: 千粉门槛的活跃度异质性
    ax1 = axes[0]
    df_1k = df[df['threshold'] == 1000].sort_values('group')
    x_pos = np.arange(len(df_1k))
    
    ax1.bar(x_pos, df_1k['effect'], yerr=df_1k['se'], 
            color=NATURE_COLORS['blue'], alpha=0.7, capsize=5, error_kw={'linewidth': 1})
    ax1.axhline(0, color='black', linestyle='--', linewidth=1)
    
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(['Low', 'Mid-Low', 'Mid-High', 'High'], rotation=45, ha='right')
    ax1.set_xlabel('Activity Group', fontsize=9)
    ax1.set_ylabel('Effect (ΔCTR)', fontsize=9)
    ax1.set_title('1K Threshold', fontsize=10)
    ax1.grid(True, alpha=0.3, axis='y', linestyle='--')
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    
    # 子图2: 各活跃度组的平均粉丝数
    ax2 = axes[1]
    group_means = {
        'Low': 8598,
        'Mid-Low': 7408,
        'Mid-High': 5744,
        'High': 3244
    }
    
    ax2.bar(range(len(group_means)), group_means.values(), 
            color=NATURE_COLORS['green'], alpha=0.7)
    ax2.set_xticks(range(len(group_means)))
    ax2.set_xticklabels(group_means.keys())
    ax2.set_xlabel('Activity Group', fontsize=9)
    ax2.set_ylabel('Mean Followers', fontsize=9)
    ax2.set_title('Followers by Activity', fontsize=10)
    ax2.grid(True, alpha=0.3, axis='y', linestyle='--')
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    
    plt.tight_layout()
    plt.savefig('output/figures/fig5_activity_heterogeneity.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("  保存: fig5_activity_heterogeneity.png")

# 创建稳健性检验图表
def create_robustness_figures():
    """创建稳健性检验图表"""
    print("\n创建稳健性检验图表...")
    
    df = pd.read_csv('output/robustness_results.csv')
    df_1k = df[(df['threshold'] == 1000) & (df['test_type'] == 'bandwidth_sensitivity')]
    df_10k = df[(df['threshold'] == 10000) & (df['test_type'] == 'bandwidth_sensitivity')]
    
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    
    # 千粉门槛
    ax1 = axes[0]
    ax1.plot(df_1k['bandwidth'], df_1k['effect'], 'o-', 
             color=NATURE_COLORS['blue'], linewidth=1.5, markersize=6, label='Effect')
    ax1.fill_between(df_1k['bandwidth'], 
                    df_1k['effect'] - df_1k['se'],
                    df_1k['effect'] + df_1k['se'],
                    color=NATURE_COLORS['blue'], alpha=0.2)
    ax1.axhline(0, color='black', linestyle='--', linewidth=1)
    ax1.set_xlabel('Bandwidth', fontsize=9)
    ax1.set_ylabel('Effect (ΔCTR)', fontsize=9)
    ax1.set_title('1K Threshold', fontsize=10)
    ax1.grid(True, alpha=0.3, linestyle='--')
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    
    # 万粉门槛
    ax2 = axes[1]
    ax2.plot(df_10k['bandwidth'], df_10k['effect'], 'o-', 
             color=NATURE_COLORS['red'], linewidth=1.5, markersize=6, label='Effect')
    ax2.fill_between(df_10k['bandwidth'], 
                    df_10k['effect'] - df_10k['se'],
                    df_10k['effect'] + df_10k['se'],
                    color=NATURE_COLORS['red'], alpha=0.2)
    ax2.axhline(0, color='black', linestyle='--', linewidth=1)
    ax2.set_xlabel('Bandwidth', fontsize=9)
    ax2.set_ylabel('Effect (ΔCTR)', fontsize=9)
    ax2.set_title('10K Threshold', fontsize=10)
    ax2.grid(True, alpha=0.3, linestyle='--')
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    
    plt.tight_layout()
    plt.savefig('output/figures/fig6_bandwidth_sensitivity.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("  保存: fig6_bandwidth_sensitivity.png")

# 创建综合图表
def create_summary_figure():
    """创建综合结果图"""
    print("\n创建综合结果图...")
    
    fig, axes = plt.subplots(2, 2, figsize=(10, 8))
    
    # 读取数据
    df = pd.read_parquet('output/results/author_traffic.parquet')
    
    # 1. 千粉门槛RDD
    ax1 = axes[0, 0]
    sample_1k = df[(df['followers'] >= 700) & (df['followers'] <= 1300)].copy()
    ax1.scatter(sample_1k[sample_1k['followers'] <= 1000]['followers'], 
               sample_1k[sample_1k['followers'] <= 1000]['CTR'],
               s=5, alpha=0.3, color=NATURE_COLORS['blue'])
    ax1.scatter(sample_1k[sample_1k['followers'] > 1000]['followers'], 
               sample_1k[sample_1k['followers'] > 1000]['CTR'],
               s=5, alpha=0.3, color=NATURE_COLORS['red'])
    ax1.axvline(1000, color='black', linestyle='--', linewidth=1, alpha=0.7)
    ax1.set_xlabel('Followers', fontsize=8)
    ax1.set_ylabel('CTR', fontsize=8)
    ax1.set_title('A. 1K Threshold', fontsize=9)
    ax1.grid(True, alpha=0.3, linestyle='--')
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    
    # 2. 万粉门槛RDD
    ax2 = axes[0, 1]
    sample_10k = df[(df['followers'] >= 7000) & (df['followers'] <= 13000)].copy()
    ax2.scatter(sample_10k[sample_10k['followers'] <= 10000]['followers'], 
               sample_10k[sample_10k['followers'] <= 10000]['CTR'],
               s=5, alpha=0.3, color=NATURE_COLORS['blue'])
    ax2.scatter(sample_10k[sample_10k['followers'] > 10000]['followers'], 
               sample_10k[sample_10k['followers'] > 10000]['CTR'],
               s=5, alpha=0.3, color=NATURE_COLORS['red'])
    ax2.axvline(10000, color='black', linestyle='--', linewidth=1, alpha=0.7)
    ax2.set_xlabel('Followers', fontsize=8)
    ax2.set_ylabel('CTR', fontsize=8)
    ax2.set_title('B. 10K Threshold', fontsize=9)
    ax2.grid(True, alpha=0.3, linestyle='--')
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    
    # 3. 多阈值效应
    ax3 = axes[1, 0]
    mech2_data = pd.read_csv('output/mechanism2_results.csv')
    ax3.errorbar(mech2_data['threshold'], mech2_data['discontinuity'], yerr=mech2_data['discontinuity_se'],
                fmt='o-', capsize=4, capthick=1, linewidth=1, 
                color=NATURE_COLORS['green'], markersize=5)
    ax3.axhline(0, color='black', linestyle='--', linewidth=1)
    ax3.set_xlabel('Threshold', fontsize=8)
    ax3.set_ylabel('ΔCTR', fontsize=8)
    ax3.set_title('C. Multi-threshold Effects', fontsize=9)
    ax3.set_xscale('log')
    ax3.grid(True, alpha=0.3, linestyle='--')
    ax3.spines['top'].set_visible(False)
    ax3.spines['right'].set_visible(False)
    
    # 4. 带宽敏感性
    ax4 = axes[1, 1]
    robust_data = pd.read_csv('output/robustness_results.csv')
    bw_1k = robust_data[(robust_data['threshold'] == 1000) & 
                       (robust_data['test_type'] == 'bandwidth_sensitivity')]
    ax4.plot(bw_1k['bandwidth'], bw_1k['effect'], 'o-', 
             color=NATURE_COLORS['purple'], linewidth=1, markersize=5)
    ax4.fill_between(bw_1k['bandwidth'], 
                    bw_1k['effect'] - bw_1k['se'],
                    bw_1k['effect'] + bw_1k['se'],
                    color=NATURE_COLORS['purple'], alpha=0.2)
    ax4.axhline(0, color='black', linestyle='--', linewidth=1)
    ax4.set_xlabel('Bandwidth', fontsize=8)
    ax4.set_ylabel('ΔCTR', fontsize=8)
    ax4.set_title('D. Bandwidth Sensitivity', fontsize=9)
    ax4.grid(True, alpha=0.3, linestyle='--')
    ax4.spines['top'].set_visible(False)
    ax4.spines['right'].set_visible(False)
    
    plt.tight_layout()
    plt.savefig('output/figures/fig0_summary.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("  保存: fig0_summary.png")

def main():
    print("=" * 60)
    print("步骤6：创建Nature风格图表")
    print("=" * 60)
    
    # 设置Nature风格
    print("\n设置Nature风格...")
    setup_nature_style()
    
    # 读取数据
    print("\n读取数据...")
    df = pd.read_parquet('output/results/author_traffic.parquet')
    print(f"  读取了 {len(df)} 个作者")
    
    # 创建图表
    print("\n创建RDD可视化...")
    create_rdd_visualization(df, 1000, 300, '', 'fig1_1000_threshold')
    create_rdd_visualization(df, 10000, 3000, '', 'fig2_10000_threshold')
    
    create_mechanism2_figures('output/mechanism2_results.csv')
    create_mechanism3_figures()
    create_robustness_figures()
    create_summary_figure()
    
    print("\n" + "=" * 60)
    print("图表创建完成！")
    print("=" * 60)
    print("\n生成的图表：")
    print("  - fig0_summary.png (综合结果图)")
    print("  - fig1_1000_threshold.png (千粉门槛RDD)")
    print("  - fig2_10000_threshold.png (万粉门槛RDD)")
    print("  - fig4_discontinuity_trend.png (断点效应趋势)")
    print("  - fig4_significance_boundary.png (显著性边界)")
    print("  - fig5_activity_heterogeneity.png (活跃度异质性)")
    print("  - fig6_bandwidth_sensitivity.png (带宽敏感性)")
    print("\n所有图表已保存到 output/figures/ 目录")

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
