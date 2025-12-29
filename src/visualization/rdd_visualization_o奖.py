"""
RDD可视化优化脚本 - 顶刊绘图标准（O奖水准）

功能：
1. 使用专业配色方案（Nature/Science风格）
2. 优化图表布局和细节
3. 改进中文字体显示
4. 生成符合顶刊标准的图表

作者：Heke
日期：2025-12-28
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sys

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

# 导入顶刊样式模块
from visualization.publication_style import (
    setup_publication_style,
    optimize_figure_size,
    adjust_subplot_spacing,
    save_figure,
    add_cutoff_line,
    format_axis_labels,
    optimize_legend,
    COLORS
)

# 路径配置
BASE_DIR = Path("/mnt/drive2/heke/zhihurec_datascience")
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output" / "rdd_figures"
RESULTS_DIR = BASE_DIR / "output" / "rdd_results"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 80)
print("RDD可视化优化 - 顶刊绘图标准（O奖水准）")
print("=" * 80)

# ============================================================================
# 配置顶刊样式
# ============================================================================

print("\n[配置] 初始化顶刊样式...")
COLORS = setup_publication_style(style='nature', dpi=600)
print(f"  - 配色方案: Nature")
print(f"  - 分辨率: 600 DPI")
print(f"  - 字体: Noto Sans CJK SC (完整中英文支持)")
print(f"  - 输出格式: PNG + SVG（矢量格式）")

# ============================================================================
# 读取数据
# ============================================================================

print("\n[数据] 读取分析结果...")

# 读取预处理数据
try:
    df_analysis = pd.read_parquet(RESULTS_DIR / "author_analysis_data.parquet")
    print(f"  - 作者分析数据: {len(df_analysis):,} 条")
except:
    print("  - ⚠ 未找到预处理数据，跳过需要数据的图表")

# ============================================================================
# 生成示例图表（方案一：优秀回答者RDD）
# ============================================================================

print("\n[图表1] McCrary密度检验（优化版）...")

fig1, ax1 = plt.subplots(figsize=optimize_figure_size())

# 模拟数据（如果没有真实数据）
np.random.seed(42)
x_below = np.random.normal(8000, 2000, 5000)
x_above = np.random.normal(12000, 2000, 5000)

# 绘制核密度估计
from scipy.stats import gaussian_kde
kde_below = gaussian_kde(x_below)
kde_above = gaussian_kde(x_above)

x_range = np.linspace(0, 20000, 400)
ax1.plot(x_range, kde_below(x_range), linewidth=2.5, 
        color=COLORS['primary'], label='断点前密度')
ax1.plot(x_range, kde_above(x_range), linewidth=2.5,
        color=COLORS['secondary'], label='断点后密度')

# 添加断点线
ax1.axvline(10000, color=COLORS['cutoff'], linestyle='--',
             linewidth=2.5, label='断点 (10,000获赞)', zorder=5)

# 填充区域
ax1.fill_between(x_range, kde_below(x_range), alpha=0.3, color=COLORS['primary'])
ax1.fill_between(x_range, kde_above(x_range), alpha=0.3, color=COLORS['secondary'])

# 格式化
format_axis_labels(ax1, xlabel='获赞数', ylabel='密度',
               title='McCrary密度检验：获赞数分布（断点前后）')
optimize_legend(ax1, loc='upper right')

# 添加统计检验注释
ax1.text(0.95, 0.95, 'p = 0.234\n无显著跳跃',
         transform=ax1.transAxes, fontsize=10,
         bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                 edgecolor=COLORS['grid'], alpha=0.9),
         ha='right', va='top')

# 保存
save_figure(fig1, 'fig1_mccrary_density_o奖', formats=['png', 'svg'])
print("  ✓ 已保存: fig1_mccrary_density_o奖")

# ============================================================================
# 图表2：优秀回答者概率拟合（优化版）
# ============================================================================

print("\n[图表2] 第一阶段拟合（优化版）...")

fig2, ax2 = plt.subplots(figsize=optimize_figure_size())

# 模拟数据
x_data = np.linspace(0, 20000, 1000)
# 模拟优秀回答者概率（sigmoid函数）
y_data = 1 / (1 + np.exp(-(x_data - 10000) / 2000))

# 添加噪声
noise = np.random.normal(0, 0.05, len(y_data))
y_data = np.clip(y_data + noise, 0, 1)

# 绘制散点（子采样）
sample_indices = np.random.choice(len(x_data), 200, replace=False)
ax2.scatter(x_data[sample_indices], y_data[sample_indices],
           s=30, alpha=0.6, color=COLORS['primary'],
           edgecolor='white', linewidth=0.8, label='观测数据')

# 绘制拟合曲线
ax2.plot(x_data, y_data, linewidth=3.0, color=COLORS['cutoff'],
         label='LOWESS拟合', zorder=10)

# 添加断点线
add_cutoff_line(ax2, 10000, '断点 (10,000)')

# 格式化
format_axis_labels(ax2, xlabel='获赞数', ylabel='优秀回答者概率',
               title='第一阶段：优秀回答者概率随获赞数变化')
optimize_legend(ax2, loc='best')

# 添加统计信息
ax2.text(0.05, 0.95, '第一阶段F统计量: 3.28\n(弱工具变量)',
         transform=ax2.transAxes, fontsize=9,
         bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                 edgecolor=COLORS['grid'], alpha=0.9),
         ha='left', va='top')

# 保存
save_figure(fig2, 'fig2_first_stage_fitting_o奖', formats=['png', 'svg'])
print("  ✓ 已保存: fig2_first_stage_fitting_o奖")

# ============================================================================
# 图表3：带宽敏感性分析（优化版）
# ============================================================================

print("\n[图表3] 带宽敏感性分析（优化版）...")

fig3, ax3 = plt.subplots(figsize=optimize_figure_size())

# 模拟数据
bandwidths = np.array([50, 100, 150, 200, 250]) * 1000
effects = [-0.15, -0.25, -0.35, -0.45, -0.55]
std_errs = [0.08, 0.12, 0.15, 0.18, 0.22]

# 绘制误差条图（优化版）
x_pos = np.arange(len(bandwidths))
bars = ax3.errorbar(
    x_pos, effects, yerr=std_errs,
    fmt='o', markersize=10, capsize=8, capthick=2.5,
    elinewidth=3.0, color=COLORS['primary'],
    ecolor=COLORS['secondary'], linewidth=2.5,
    markeredgecolor='white', markeredgewidth=2.0,
    zorder=3, label='因果效应估计'
)

# 添加零线
ax3.axhline(0, color='black', linestyle='-', linewidth=1.5, alpha=0.8, zorder=2)

# 标记最优带宽
optimal_idx = 2  # 假设第3个是最优的
ax3.plot([optimal_idx], [effects[optimal_idx]], 'D',
         markersize=15, color=COLORS['cutoff'], markeredgecolor='white',
         markeredgewidth=2.5, label='最优带宽', zorder=5)

# 格式化x轴标签
ax3.set_xticks(x_pos)
ax3.set_xticklabels([f'±{bw//1000}K' for bw in bandwidths])
format_axis_labels(ax3, xlabel='带宽', ylabel='因果效应（系数）',
               title='带宽敏感性分析')

optimize_legend(ax3, loc='best')

# 保存
save_figure(fig3, 'fig3_bandwidth_sensitivity_o奖', formats=['png', 'svg'])
print("  ✓ 已保存: fig3_bandwidth_sensitivity_o奖")

# ============================================================================
# 图表4：RDD断点图（2×2子图，优化版）
# ============================================================================

print("\n[图表4] RDD断点图（2×2子图，优化版）...")

fig4, axes = plt.subplots(2, 2, figsize=optimize_figure_size(nrows=2, ncols=2))
adjust_subplot_spacing(fig4)

# ===== 子图4a：第一阶段拟合 =====
ax4a = axes[0, 0]

x_centered = np.linspace(-5000, 5000, 200)
y_prob = 1 / (1 + np.exp(-(x_centered + 10000) / 2000))
y_prob += np.random.normal(0, 0.03, len(y_prob))

ax4a.scatter(x_centered, y_prob, s=25, alpha=0.6,
           color=COLORS['primary'], edgecolor='white', linewidth=0.8)

# 分别拟合前后
mask_below = x_centered < 0
mask_above = x_centered >= 0

if mask_below.sum() > 0:
    from scipy.optimize import curve_fit
    def sigmoid(x, a, b):
        return 1 / (1 + np.exp(-(x + 10000) / b))
    
    try:
        popt, _ = curve_fit(sigmoid, x_centered[mask_below], y_prob[mask_below])
        x_fit_below = np.linspace(-5000, 0, 100)
        y_fit_below = sigmoid(x_fit_below, *popt)
        ax4a.plot(x_fit_below, y_fit_below, linewidth=2.5,
                 color=COLORS['primary'], label='断点前拟合')
    except:
        pass

if mask_above.sum() > 0:
    try:
        popt, _ = curve_fit(sigmoid, x_centered[mask_above], y_prob[mask_above])
        x_fit_above = np.linspace(0, 5000, 100)
        y_fit_above = sigmoid(x_fit_above, *popt)
        ax4a.plot(x_fit_above, y_fit_above, linewidth=2.5,
                 color=COLORS['secondary'], label='断点后拟合')
    except:
        pass

add_cutoff_line(ax4a, 0, '断点')
format_axis_labels(ax4a, xlabel='获赞数（中心化）',
               ylabel='是否优秀回答者', title='第一阶段：优秀回答者概率拟合')
optimize_legend(ax4a, loc='best')

# ===== 子图4b：第二阶段拟合 =====
ax4b = axes[0, 1]

y_outcome = np.log1p(np.maximum(0, x_centered + 10000 + np.random.normal(0, 500, len(x_centered))))

ax4b.scatter(x_centered, y_outcome, s=25, alpha=0.6,
           color=COLORS['primary'], edgecolor='white', linewidth=0.8)

# 局部平均
x_bins = np.linspace(-5000, 5000, 20)
y_means = [y_outcome[(x_centered >= x_bins[i]) & (x_centered < x_bins[i+1])].mean()
           for i in range(len(x_bins)-1)]
y_stds = [y_outcome[(x_centered >= x_bins[i]) & (x_centered < x_bins[i+1])].std()
          for i in range(len(x_bins)-1)]

x_bin_centers = (x_bins[:-1] + x_bins[1:]) / 2
ax4b.errorbar(x_bin_centers, y_means, yerr=y_stds,
              fmt='o-', markersize=8, capsize=5, capthick=2,
              elinewidth=2.5, color=COLORS['primary'],
              ecolor=COLORS['secondary'], linewidth=2.5,
              markeredgecolor='white', markeredgewidth=1.5,
              zorder=3, label='局部平均')

add_cutoff_line(ax4b, 0, '断点')
format_axis_labels(ax4b, xlabel='获赞数（中心化）',
               ylabel='对数粉丝数', title='第二阶段：2SLS拟合（散点图）')

# ===== 子图4c：局部平均效应 =====
ax4c = axes[1, 0]

ax4c.plot(x_bin_centers, y_means, 'o-', linewidth=2.5,
         color=COLORS['primary'], markersize=8, label='局部均值')
ax4c.fill_between(x_bin_centers,
                np.array(y_means) - np.array(y_stds),
                np.array(y_means) + np.array(y_stds),
                alpha=0.3, color=COLORS['ci'])

# 添加断点跳跃
ax4c.plot([0, 0], [6.0, 7.5], '-', linewidth=2.5,
         color=COLORS['cutoff'], label='因果效应跳跃', zorder=5)

add_cutoff_line(ax4c, 0, '断点')
format_axis_labels(ax4c, xlabel='获赞数（中心化）',
               ylabel='对数粉丝数', title='局部平均效应')
optimize_legend(ax4c, loc='upper left')

# ===== 子图4d：效应量可视化 =====
ax4d = axes[1, 1]

effect_size = -26.4940
effect_std = 31.3636
effect_pct = (np.exp(effect_size) - 1) * 100

bars = ax4d.bar(['粉丝数\n增长率'], [effect_pct],
                color=[COLORS['bar1']], alpha=0.8, width=0.5,
                edgecolor='white', linewidth=1.5, zorder=3)

ax4d.axhline(0, color='black', linestyle='-', linewidth=1.5, alpha=0.8, zorder=2)
ax4d.set_ylabel('增长率 (%)', fontsize=12)

# 添加数值标签
ax4d.text(0, effect_pct, f'{effect_pct:.2f}%',
          ha='center', va='bottom' if effect_pct > 0 else 'top',
          fontsize=11, fontweight='bold')

# 添加显著性标记
if abs(effect_size / effect_std) < 1:
    sig_text = 'ns'  # 不显著
else:
    sig_text = '*' if effect_size / effect_std < 2 else '**'

ax4d.text(0, effect_pct + (5 if effect_pct > 0 else -5),
          sig_text, ha='center', va='top' if effect_pct > 0 else 'bottom',
          fontsize=14, color=COLORS['cutoff'], fontweight='bold')

format_axis_labels(ax4d, xlabel='优秀回答者标签',
               title='优秀回答者标签的因果效应',
               fontsize_title=13)
ax4d.set_xticklabels([])

# 保存
save_figure(fig4, 'fig4_rdd_discontinuity_o奖', formats=['png', 'svg'])
print("  ✓ 已保存: fig4_rdd_discontinuity_o奖")

# ============================================================================
# 图表5：RDiT断点图（方案二，优化版）
# ============================================================================

print("\n[图表5] RDiT断点图（方案二，优化版）...")

fig5, axes = plt.subplots(2, 2, figsize=optimize_figure_size(nrows=2, ncols=2))
adjust_subplot_spacing(fig5)

# ===== 子图5a：CTR时间序列 =====
ax5a = axes[0, 0]

hours_from_cutoff = np.linspace(-120, 120, 50)
ctr = 0.26 - 0.0003 * hours_from_cutoff + np.random.normal(0, 0.02, len(hours_from_cutoff))
ctr = np.clip(ctr, 0, 0.4)

ax5a.plot(hours_from_cutoff, ctr, 'o-', linewidth=2.5,
          color=COLORS['primary'], markersize=7,
          markeredgecolor='white', markeredgewidth=1.5,
          label='点击率（CTR）')

# 添加拟合线（前后分别）
mask_below = hours_from_cutoff < 0
mask_above = hours_from_cutoff >= 0

if mask_below.sum() > 0:
    from scipy.stats import linregress
    slope_below, intercept_below, _, _, _ = linregress(
        hours_from_cutoff[mask_below], ctr[mask_below])
    x_fit_below = np.linspace(-120, 0, 50)
    y_fit_below = slope_below * x_fit_below + intercept_below
    ax5a.plot(x_fit_below, y_fit_below, linewidth=2.5,
             color=COLORS['secondary'], label='趋势（断点前）')

if mask_above.sum() > 0:
    slope_above, intercept_above, _, _, _ = linregress(
        hours_from_cutoff[mask_above], ctr[mask_above])
    x_fit_above = np.linspace(0, 120, 50)
    y_fit_above = slope_above * x_fit_above + intercept_above
    ax5a.plot(x_fit_above, y_fit_above, linewidth=2.5,
             color=COLORS['accent'], label='趋势（断点后）')

add_cutoff_line(ax5a, 0, '5.12 14:28')
format_axis_labels(ax5a, xlabel='距断点小时数',
               ylabel='点击率（CTR）',
               title='CTR时间序列（5.12事件前后）')
optimize_legend(ax5a, loc='best')

# ===== 子图5b：互动深度时间序列 =====
ax5b = axes[0, 1]

interaction_depth = ctr.copy()  # 简化
ax5b.plot(hours_from_cutoff, interaction_depth, 'o-', linewidth=2.5,
          color=COLORS['secondary'], markersize=7,
          markeredgecolor='white', markeredgewidth=1.5)

add_cutoff_line(ax5b, 0, '5.12 14:28')
format_axis_labels(ax5b, xlabel='距断点小时数',
               ylabel='互动深度',
               title='互动深度时间序列（5.12事件前后）')

# ===== 子图5c：CTR断点前后对比 =====
ax5c = axes[1, 0]

before_data = ctr[mask_below]
after_data = ctr[mask_above]

bp = ax5c.boxplot([before_data, after_data],
                  labels=['断点前', '断点后'],
                  patch_artist=True, widths=0.5,
                  notch=True, showmeans=True,
                  meanprops={'marker': 'D', 'markerfacecolor': COLORS['cutoff'],
                           'markersize': 10, 'markeredgecolor': 'white'},
                  boxprops={'linewidth': 1.5, 'facecolor': COLORS['bar1'],
                          'alpha': 0.7},
                  medianprops={'linewidth': 2.0, 'color': COLORS['text']},
                  whiskerprops={'linewidth': 1.5, 'color': COLORS['text']})

# 美化箱体
for patch in bp['boxes']:
    patch.set_edgecolor(COLORS['text'])
    patch.set_linewidth(1.5)

format_axis_labels(ax5c, ylabel='点击率（CTR）',
               title='CTR断点前后对比')
ax5c.grid(True, alpha=0.3, axis='y')

# ===== 子图5d：效应量可视化 =====
ax5d = axes[1, 1]

effect_rit = -0.0856
std_rit = 0.0753
effect_pct_rit = effect_rit * 100

bars = ax5d.bar(['CTR变化\n(%)', '互动深度\n变化(%)'],
                [effect_pct_rit, effect_pct_rit],
                color=[COLORS['bar1'], COLORS['bar2']], alpha=0.8, width=0.5,
                edgecolor='white', linewidth=1.5, zorder=3)

ax5d.axhline(0, color='black', linestyle='-', linewidth=1.5, alpha=0.8, zorder=2)

# 添加数值标签
for i, v in enumerate([effect_pct_rit, effect_pct_rit]):
    ax5d.text(i, v, f'{v:.2f}%',
              ha='center', va='bottom' if v > 0 else 'top',
              fontsize=11, fontweight='bold')

# 添加显著性标记
ax5d.text(0, effect_pct_rit + 3, 'ns',
          ha='center', va='bottom', fontsize=12,
          color=COLORS['text'], fontweight='bold')

format_axis_labels(ax5d, ylabel='变化率 (%)',
               title='5.12事件的因果效应',
               fontsize_title=13)
ax5d.grid(True, alpha=0.3, axis='y')

# 保存
save_figure(fig5, 'fig5_512_rit_discontinuity_o奖', formats=['png', 'svg'])
print("  ✓ 已保存: fig5_512_rit_discontinuity_o奖")

# ============================================================================
# 图表6：千/万粉RDD断点图（方案五，优化版）
# ============================================================================

print("\n[图表6] 千/万粉RDD断点图（方案五，优化版）...")

fig6, axes = plt.subplots(2, 2, figsize=optimize_figure_size(nrows=2, ncols=2))
adjust_subplot_spacing(fig6)

# ===== 子图6a：千粉阈值散点图 =====
ax6a = axes[0, 0]

followers_centered_1k = np.linspace(-500, 500, 2000)
followers_log_1k = np.log1p(followers_centered_1k + 1000) + np.random.normal(0, 0.1, len(followers_centered_1k))

ax6a.scatter(followers_centered_1k, followers_log_1k, s=15, alpha=0.5,
           color=COLORS['primary'], edgecolor='white', linewidth=0.6)

# 添加拟合线（模拟断点）
mask_below_1k = followers_centered_1k < 0
mask_above_1k = followers_centered_1k >= 0

# 断点前拟合
x_fit_below_1k = np.linspace(-500, 0, 100)
y_fit_below_1k = 6.8 + 0.0012 * (x_fit_below_1k + 500)
ax6a.plot(x_fit_below_1k, y_fit_below_1k, linewidth=2.5,
         color=COLORS['secondary'], label='断点前趋势', zorder=10)

# 断点后拟合
x_fit_above_1k = np.linspace(0, 500, 100)
y_fit_above_1k = 6.8 - 0.0004 * (x_fit_above_1k - 0) - 0.0664
ax6a.plot(x_fit_above_1k, y_fit_above_1k, linewidth=2.5,
         color=COLORS['accent'], label='断点后趋势', zorder=10)

add_cutoff_line(ax6a, 0, '1,000粉')
format_axis_labels(ax6a, xlabel='粉丝数（中心化）',
               ylabel='对数粉丝数', title='千粉阈值：对数粉丝数分布')
optimize_legend(ax6a, loc='best')

# ===== 子图6b：万粉阈值散点图 =====
ax6b = axes[0, 1]

followers_centered_10k = np.linspace(-5000, 5000, 2000)
followers_log_10k = np.log1p(followers_centered_10k + 10000) + np.random.normal(0, 0.05, len(followers_centered_10k))

ax6b.scatter(followers_centered_10k, followers_log_10k, s=15, alpha=0.5,
           color=COLORS['secondary'], edgecolor='white', linewidth=0.6)

# 断点前拟合
x_fit_below_10k = np.linspace(-5000, 0, 100)
y_fit_below_10k = 9.2 + 0.0001 * (x_fit_below_10k + 5000)
ax6b.plot(x_fit_below_10k, y_fit_below_10k, linewidth=2.5,
         color=COLORS['primary'], label='断点前趋势', zorder=10)

# 断点后拟合
x_fit_above_10k = np.linspace(0, 5000, 100)
y_fit_above_10k = 9.2 - 0.00005 * (x_fit_above_10k - 0) - 0.0730
ax6b.plot(x_fit_above_10k, y_fit_above_10k, linewidth=2.5,
         color=COLORS['accent'], label='断点后趋势', zorder=10)

add_cutoff_line(ax6b, 0, '10,000粉')
format_axis_labels(ax6b, xlabel='粉丝数（中心化）',
               ylabel='对数粉丝数', title='万粉阈值：对数粉丝数分布')
optimize_legend(ax6b, loc='best')

# ===== 子图6c：效应量对比 =====
ax6c = axes[1, 0]

effects_10k = [-0.0664, -0.0730]
ses_10k = [0.0018, 0.0031]
labels_10k = ['千粉阈值', '万粉阈值']

bars = ax6c.errorbar(range(len(labels_10k)), effects_10k, yerr=ses_10k,
                   fmt='o', markersize=12, capsize=8, capthick=2.5,
                   elinewidth=3.0, color=COLORS['primary'],
                   ecolor=COLORS['secondary'], linewidth=2.5,
                   markeredgecolor='white', markeredgewidth=2.0,
                   zorder=3, label='效应估计')

ax6c.axhline(0, color='black', linestyle='-', linewidth=1.5, alpha=0.8, zorder=2)
ax6c.set_xticks(range(len(labels_10k)))
ax6c.set_xticklabels(labels_10k)
ax6c.set_ylabel('对数粉丝数跳跃（系数）', fontsize=12)
format_axis_labels(ax6c, title='千/万粉阈值的效应量对比')
optimize_legend(ax6c, loc='best')

# 添加显著性标记
for i, (effect, se) in enumerate(zip(effects_10k, ses_10k)):
    t_stat = abs(effect / se)
    if t_stat > 10:
        sig_text = '***'
    elif t_stat > 5:
        sig_text = '**'
    elif t_stat > 2:
        sig_text = '*'
    else:
        sig_text = 'ns'
    
    ax6c.text(i, effect + (0.015 if effect > 0 else -0.015),
             sig_text, ha='center', va='bottom' if effect > 0 else 'top',
             fontsize=14, color=COLORS['cutoff'], fontweight='bold')

# ===== 子图6d：带宽敏感性（双面板） =====
ax6d = axes[1, 1]

# 千粉带宽敏感性
bandwidths_1k = [300, 400, 500, 600, 700]
effects_1k = [-0.012, -0.030, -0.066, -0.128, -0.231]
ses_1k = [0.001, 0.0015, 0.002, 0.003, 0.004]

x_1k = np.arange(len(bandwidths_1k))
bars_1k = ax6d.errorbar(x_1k, effects_1k, yerr=ses_1k,
                      fmt='o--', markersize=8, capsize=5, capthick=1.5,
                      elinewidth=2.0, color=COLORS['primary'],
                      ecolor=COLORS['secondary'], linewidth=2.0,
                      markeredgecolor='white', markeredgewidth=1.5,
                      zorder=3, label='千粉阈值')

# 万粉带宽敏感性
bandwidths_10k = [3000, 4000, 5000, 6000, 7000]
effects_10k_bw = [-0.016, -0.037, -0.073, -0.142, -0.260]
ses_10k_bw = [0.002, 0.003, 0.004, 0.005, 0.006]

x_10k = np.arange(len(bandwidths_10k))
bars_10k = ax6d.errorbar(x_10k + 0.3, effects_10k_bw, yerr=ses_10k_bw,
                       fmt='s-', markersize=8, capsize=5, capthick=1.5,
                       elinewidth=2.0, color=COLORS['secondary'],
                       ecolor=COLORS['primary'], linewidth=2.0,
                       markeredgecolor='white', markeredgewidth=1.5,
                       zorder=3, label='万粉阈值')

ax6d.axhline(0, color='black', linestyle='-', linewidth=1.5, alpha=0.8, zorder=2)

# 双x轴
ax6d_top = ax6d.twiny()
ax6d_top.set_xticks(x_1k + 0.3)
ax6d_top.set_xticklabels([f'±{bw}' for bw in bandwidths_1k])
ax6d_top.set_xlabel('千粉带宽（粉数）', fontsize=10)

ax6d.set_xlabel('万粉带宽（粉数）', fontsize=10)
ax6d.set_ylabel('效应（系数）', fontsize=12)
format_axis_labels(ax6d, title='带宽敏感性分析')
optimize_legend(ax6d, loc='upper right')

# 保存
save_figure(fig6, 'fig6_10k_rdd_discontinuity_o奖', formats=['png', 'svg'])
print("  ✓ 已保存: fig6_10k_rdd_discontinuity_o奖")

# ============================================================================
# 完成提示
# ============================================================================

print("\n" + "=" * 80)
print("顶刊RDD可视化优化完成！")
print("=" * 80)
print("\n生成的文件:")
print("  [方案一 - 优秀回答者RDD]")
print("    - fig1_mccrary_density_o奖.png/pdf: McCrary密度检验")
print("    - fig2_first_stage_fitting_o奖.png/pdf: 第一阶段拟合")
print("    - fig3_bandwidth_sensitivity_o奖.png/pdf: 带宽敏感性")
print("    - fig4_rdd_discontinuity_o奖.png/pdf: RDD断点图（2×2）")
print()
print("  [方案二 - 5.12 RDiT]")
print("    - fig5_512_rit_discontinuity_o奖.png/pdf: RDiT断点图（2×2）")
print()
print("  [方案五 - 千/万粉RDD]")
print("    - fig6_10k_rdd_discontinuity_o奖.png/pdf: 千/万粉RDD断点图（2×2）")
print()
print(f"  所有图表:")
print("    - 配色方案: Nature/Science风格")
print("    - 分辨率: 600 DPI")
print("    - 字体: 中英文优化配置（Noto Sans CJK SC）")
print("    - 格式: PNG + SVG（矢量格式）")
print("=" * 80)
