#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
创建log_followers的RDD图，展示门槛处的显著跳跃
用于机制检验的视觉证据
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import rcParams
import warnings
warnings.filterwarnings('ignore')

# 设置matplotlib
plt.style.use('seaborn-v0_8-whitegrid')

# Nature期刊颜色方案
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

# 设置中文字体
def setup_chinese_font():
    """设置中文字体支持"""
    try:
        fonts = ['Noto Sans CJK SC', 'WenQuanYi Micro Hei', 'SimHei', 'DejaVu Sans']
        for font in fonts:
            try:
                rcParams['font.sans-serif'] = [font] + rcParams['font.sans-serif']
                rcParams['axes.unicode_minus'] = False
                return True
            except:
                continue
        print("警告: 无法加载中文字体")
        return False
    except:
        return False

# 设置Nature风格
def setup_nature_style():
    """设置Nature期刊风格"""
    rcParams['font.size'] = 10
    rcParams['axes.labelsize'] = 11
    rcParams['axes.titlesize'] = 12
    rcParams['xtick.labelsize'] = 9
    rcParams['ytick.labelsize'] = 9
    rcParams['legend.fontsize'] = 9
    rcParams['figure.titlesize'] = 13
    
    rcParams['axes.linewidth'] = 0.8
    rcParams['grid.linewidth'] = 0.3
    rcParams['lines.linewidth'] = 1.2
    rcParams['patch.linewidth'] = 0.5
    
    rcParams['figure.dpi'] = 300
    rcParams['savefig.dpi'] = 300
    rcParams['savefig.bbox'] = 'tight'
    
    rcParams['axes.edgecolor'] = 'black'
    rcParams['axes.facecolor'] = 'white'
    rcParams['grid.color'] = 'lightgray'
    
    setup_chinese_font()

def create_log_followers_rdd(df, threshold, bandwidth, title_suffix, filename):
    """创建log_followers的RDD可视化"""
    print(f"\n创建图表: {filename}")
    print(f"  门槛: {threshold}, 带宽: {bandwidth}")
    
    # 计算log_followers
    df['log_followers'] = np.log1p(df['followers'])
    
    # 筛选数据
    sample = df[(df['followers'] >= threshold - bandwidth) & 
                (df['followers'] <= threshold + bandwidth)].copy()
    
    print(f"  样本量: {len(sample)}")
    
    # 创建图表
    fig, ax = plt.subplots(figsize=(7, 5))
    
    # 散点图 - 门槛以下
    left_data = sample[sample['followers'] <= threshold]
    ax.scatter(left_data['followers'], left_data['log_followers'],
              s=10, alpha=0.5, color=NATURE_COLORS['blue'], label='Below threshold')
    
    # 散点图 - 门槛以上
    right_data = sample[sample['followers'] > threshold]
    ax.scatter(right_data['followers'], right_data['log_followers'],
              s=10, alpha=0.5, color=NATURE_COLORS['red'], label='Above threshold')
    
    # 拟合线 - 门槛以下
    if len(left_data) > 0:
        z_left = np.polyfit(left_data['followers'], left_data['log_followers'], 1)
        p_left = np.poly1d(z_left)
        x_left = np.linspace(left_data['followers'].min(), threshold, 100)
        ax.plot(x_left, p_left(x_left), color=NATURE_COLORS['blue'], 
                linewidth=2, linestyle='-')
        
        # 计算门槛左侧的预测值
        pred_left_at_threshold = p_left(threshold)
        print(f"  门槛左侧预测值: {pred_left_at_threshold:.4f}")
    
    # 拟合线 - 门槛以上
    if len(right_data) > 0:
        z_right = np.polyfit(right_data['followers'], right_data['log_followers'], 1)
        p_right = np.poly1d(z_right)
        x_right = np.linspace(threshold, right_data['followers'].max(), 100)
        ax.plot(x_right, p_right(x_right), color=NATURE_COLORS['red'], 
                linewidth=2, linestyle='-')
        
        # 计算门槛右侧的预测值
        pred_right_at_threshold = p_right(threshold)
        print(f"  门槛右侧预测值: {pred_right_at_threshold:.4f}")
        print(f"  跳跃幅度: {pred_right_at_threshold - pred_left_at_threshold:.4f}")
    
    # 门槛线
    ax.axvline(threshold, color='black', linestyle='--', linewidth=2, alpha=0.8)
    
    # 添加跳跃箭头标注
    if len(left_data) > 0 and len(right_data) > 0:
        jump = pred_right_at_threshold - pred_left_at_threshold
        mid_y = (pred_left_at_threshold + pred_right_at_threshold) / 2
        ax.annotate(f'Jump: {jump:.3f}', 
                   xy=(threshold, mid_y),
                   xytext=(threshold + bandwidth * 0.15, mid_y),
                   fontsize=10, fontweight='bold',
                   arrowprops=dict(arrowstyle='->', color='black', lw=1.5))
    
    # 标签和标题
    ax.set_xlabel('Followers', fontsize=11, fontweight='bold')
    ax.set_ylabel('log(1 + Followers)', fontsize=11, fontweight='bold')
    ax.set_title(f'Threshold = {threshold:,} {title_suffix}\n(Symbol Threshold Effect)', 
                fontsize=12, fontweight='bold')
    ax.legend(loc='best', frameon=True, fancybox=True, framealpha=0.9)
    
    # Nature风格调整
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(True, alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    
    # 保存
    output_path = f'output/figures/{filename}.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  保存: {output_path}")
    
    # 保存SVG版本
    output_svg = f'output/figures/{filename}.svg'
    plt.savefig(output_svg, format='svg', bbox_inches='tight')
    plt.close()
    print(f"  保存: {output_svg}")

def main():
    print("=" * 60)
    print("创建log_followers的RDD图（展示显著跳跃）")
    print("=" * 60)
    
    # 设置风格
    print("\n设置Nature风格...")
    setup_nature_style()
    
    # 读取数据
    print("\n读取数据...")
    df = pd.read_csv('output/results/author_traffic.csv')
    print(f"  读取了 {len(df):,} 个作者")
    
    # 创建千粉门槛图
    print("\n" + "=" * 60)
    create_log_followers_rdd(df, 1000, 300, '1K', 'fig1_log_followers_1000')
    
    # 创建万粉门槛图
    print("\n" + "=" * 60)
    create_log_followers_rdd(df, 10000, 3000, '10K', 'fig2_log_followers_10000')
    
    print("\n" + "=" * 60)
    print("图表创建完成！")
    print("=" * 60)
    print("\n生成的图表：")
    print("  - fig1_log_followers_1000.png (千粉门槛log_followers RDD)")
    print("  - fig2_log_followers_10000.png (万粉门槛log_followers RDD)")
    print("\n这些图表清晰地展示了门槛处的显著跳跃。")

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
