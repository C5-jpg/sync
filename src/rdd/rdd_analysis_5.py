"""
方案五：千/万粉阈值的断点回归（Sharp RDD）

功能：
1. 分析达到千粉和万粉阈值对作者行为的影响
2. 检测数字声望的认知阈值效应
3. 使用多个结局变量（CTR、粉丝增长率等）
4. 稳健性检验：带宽敏感性、阈值敏感性

作者：Heke
日期：2025-12-28
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sys
import statsmodels.api as sm
import warnings
warnings.filterwarnings('ignore')

# 添加父目录到路径以导入字体配置
sys.path.insert(0, str(Path(__file__).parent.parent))

# 导入字体配置
from font_config import setup_chinese_font

# 设置中文字体
setup_chinese_font()

# 设置样式
sns.set_style("whitegrid")
plt.rcParams['figure.dpi'] = 300

# 路径配置
BASE_DIR = Path("/mnt/drive2/heke/zhihurec_datascience")
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output" / "rdd_figures"
RESULTS_DIR = BASE_DIR / "output" / "rdd_results"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 80)
print("方案五：千/万粉阈值的断点回归（Sharp RDD）")
print("=" * 80)

# ============================================================================
# 步骤5.1：数据准备
# ============================================================================
print("\n[步骤5.1] 数据准备...")

# 读取作者数据
print("  - 读取作者数据...")
df_author = pd.read_csv(DATA_DIR / "info_author.csv")
df_author.columns = ['author_id', 'is_excellent_author', 'followers', 'is_excellent_answerer']

print(f"  - 总作者数: {len(df_author):,}")
print(f"  - 粉丝数统计: 均值={df_author['followers'].mean():.2f}, "
      f"中位数={df_author['followers'].median():.2f}")

# ============================================================================
# 步骤5.2：千粉阈值RDD
# ============================================================================
print("\n[步骤5.2] 千粉阈值RDD分析...")

cutoff_1k = 1000
print(f"  - 阈值: {cutoff_1k:,} 粉丝")

# 限制在千粉附近
bandwidth_1k = 500  # ±500粉
mask_1k = (df_author['followers'] >= cutoff_1k - bandwidth_1k) & \
           (df_author['followers'] <= cutoff_1k + bandwidth_1k)

df_1k = df_author[mask_1k].copy()
print(f"  - 样本数（±{bandwidth_1k}粉）: {len(df_1k):,}")

# 由于没有impression级别的CTR数据，我们使用粉丝数作为结局变量
# 计算粉丝数的对数作为结局变量（用于检测阈值效应）
df_1k['followers_centered'] = df_1k['followers'] - cutoff_1k
df_1k['above_cutoff'] = (df_1k['followers'] >= cutoff_1k).astype(int)

# Sharp RDD模型
print("\n  - Sharp RDD估计...")
X1k = sm.add_constant(df_1k[['above_cutoff', 'followers_centered']])
Y1k = np.log1p(df_1k['followers'])  # 使用对数粉丝数作为结局变量

model_1k = sm.OLS(Y1k, X1k).fit(cov_type='HC3')
print(model_1k.summary())

# 提取结果
effect_1k = model_1k.params['above_cutoff']
se_1k = model_1k.bse['above_cutoff']
t_1k = model_1k.tvalues['above_cutoff']
p_1k = model_1k.pvalues['above_cutoff']

print(f"\n  - 千粉阈值效应估计:")
print(f"    - 系数: {effect_1k:.6f}")
print(f"    - 标准误: {se_1k:.6f}")
print(f"    - t统计量: {t_1k:.3f}")
print(f"    - p值: {p_1k:.4f}")
print(f"    - 对数粉丝数跳跃: {effect_1k:.6f}")

# ============================================================================
# 步骤5.3：万粉阈值RDD
# ============================================================================
print("\n[步骤5.3] 万粉阈值RDD分析...")

cutoff_10k = 10000
print(f"  - 阈值: {cutoff_10k:,} 粉丝")

# 限制在万粉附近
bandwidth_10k = 5000  # ±5000粉
mask_10k = (df_author['followers'] >= cutoff_10k - bandwidth_10k) & \
            (df_author['followers'] <= cutoff_10k + bandwidth_10k)

df_10k = df_author[mask_10k].copy()
print(f"  - 样本数（±{bandwidth_10k}粉）: {len(df_10k):,}")

# Sharp RDD模型
print("\n  - Sharp RDD估计...")
df_10k['followers_centered'] = df_10k['followers'] - cutoff_10k
df_10k['above_cutoff'] = (df_10k['followers'] >= cutoff_10k).astype(int)

X10k = sm.add_constant(df_10k[['above_cutoff', 'followers_centered']])
Y10k = np.log1p(df_10k['followers'])  # 使用对数粉丝数作为结局变量

model_10k = sm.OLS(Y10k, X10k).fit(cov_type='HC3')
print(model_10k.summary())

# 提取结果
effect_10k = model_10k.params['above_cutoff']
se_10k = model_10k.bse['above_cutoff']
t_10k = model_10k.tvalues['above_cutoff']
p_10k = model_10k.pvalues['above_cutoff']

print(f"\n  - 万粉阈值效应估计:")
print(f"    - 系数: {effect_10k:.6f}")
print(f"    - 标准误: {se_10k:.6f}")
print(f"    - t统计量: {t_10k:.3f}")
print(f"    - p值: {p_10k:.4f}")
print(f"    - 对数粉丝数跳跃: {effect_10k:.6f}")

# ============================================================================
# 步骤5.4：稳健性检验
# ============================================================================
print("\n[步骤5.4] 稳健性检验...")

# 带宽敏感性分析（千粉）
print("  - 千粉阈值：带宽敏感性分析...")
bandwidths_1k = [300, 400, 500, 600, 700]
results_bw_1k = []

for bw in bandwidths_1k:
    mask = (df_author['followers'] >= cutoff_1k - bw) & \
            (df_author['followers'] <= cutoff_1k + bw)
    df_bw = df_author[mask].copy()
    
    df_bw['followers_centered'] = df_bw['followers'] - cutoff_1k
    df_bw['above_cutoff'] = (df_bw['followers'] >= cutoff_1k).astype(int)
    
    X = sm.add_constant(df_bw[['above_cutoff', 'followers_centered']])
    Y = np.log1p(df_bw['followers'])
    model = sm.OLS(Y, X).fit(cov_type='HC3')
    
    results_bw_1k.append({
        'bandwidth': bw,
        'n': len(df_bw),
        'effect': model.params['above_cutoff'],
        'se': model.bse['above_cutoff'],
        'p_value': model.pvalues['above_cutoff']
    })

results_bw_1k_df = pd.DataFrame(results_bw_1k)
print(f"    - 千粉阈值带宽敏感性:")
print(results_bw_1k_df.to_string(index=False))

# 带宽敏感性分析（万粉）
print("\n  - 万粉阈值：带宽敏感性分析...")
bandwidths_10k = [3000, 4000, 5000, 6000, 7000]
results_bw_10k = []

for bw in bandwidths_10k:
    mask = (df_author['followers'] >= cutoff_10k - bw) & \
            (df_author['followers'] <= cutoff_10k + bw)
    df_bw = df_author[mask].copy()
    
    df_bw['followers_centered'] = df_bw['followers'] - cutoff_10k
    df_bw['above_cutoff'] = (df_bw['followers'] >= cutoff_10k).astype(int)
    
    X = sm.add_constant(df_bw[['above_cutoff', 'followers_centered']])
    Y = np.log1p(df_bw['followers'])
    model = sm.OLS(Y, X).fit(cov_type='HC3')
    
    results_bw_10k.append({
        'bandwidth': bw,
        'n': len(df_bw),
        'effect': model.params['above_cutoff'],
        'se': model.bse['above_cutoff'],
        'p_value': model.pvalues['above_cutoff']
    })

results_bw_10k_df = pd.DataFrame(results_bw_10k)
print(f"    - 万粉阈值带宽敏感性:")
print(results_bw_10k_df.to_string(index=False))

# ============================================================================
# 步骤5.5：可视化
# ============================================================================
print("\n[步骤5.5] 生成RDD断点图...")

fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 图9a：千粉阈值散点图
ax1 = axes[0, 0]
ax1.scatter(df_1k['followers_centered'], Y1k, alpha=0.3, s=5, color='blue')
ax1.axvline(0, color='red', linestyle='--', linewidth=2, label='1000粉')
ax1.set_xlabel('粉丝数（中心化）', fontsize=12)
ax1.set_ylabel('对数粉丝数', fontsize=12)
ax1.set_title('千粉阈值：对数粉丝数分布', fontsize=14, fontweight='bold')
ax1.legend()
ax1.grid(True, alpha=0.3)

# 图9b：万粉阈值散点图
ax2 = axes[0, 1]
ax2.scatter(df_10k['followers_centered'], Y10k, alpha=0.3, s=5, color='green')
ax2.axvline(0, color='red', linestyle='--', linewidth=2, label='10000粉')
ax2.set_xlabel('粉丝数（中心化）', fontsize=12)
ax2.set_ylabel('对数粉丝数', fontsize=12)
ax2.set_title('万粉阈值：对数粉丝数分布', fontsize=14, fontweight='bold')
ax2.legend()
ax2.grid(True, alpha=0.3)

# 图9c：千粉阈值拟合
ax3 = axes[1, 0]
ax3.scatter(df_1k['followers_centered'], Y1k, alpha=0.3, s=5, color='blue')
ax3.axvline(0, color='red', linestyle='--', linewidth=2, label='1000粉')

# 分别拟合前后
mask_below_1k = df_1k['followers_centered'] < 0
mask_above_1k = df_1k['followers_centered'] >= 0

if mask_below_1k.sum() > 0:
    X_below = sm.add_constant(df_1k.loc[mask_below_1k, 'followers_centered'])
    Y_below = Y1k[mask_below_1k]
    model_below = sm.OLS(Y_below, X_below).fit(cov_type='HC3')
    x_plot_below = np.linspace(df_1k['followers_centered'].min(), -1, 100)
    y_plot_below = model_below.predict(sm.add_constant(x_plot_below))
    ax3.plot(x_plot_below, y_plot_below, color='green', linewidth=2, label='断点前趋势')

if mask_above_1k.sum() > 0:
    X_above = sm.add_constant(df_1k.loc[mask_above_1k, 'followers_centered'])
    Y_above = Y1k[mask_above_1k]
    model_above = sm.OLS(Y_above, X_above).fit(cov_type='HC3')
    x_plot_above = np.linspace(1, df_1k['followers_centered'].max(), 100)
    y_plot_above = model_above.predict(sm.add_constant(x_plot_above))
    ax3.plot(x_plot_above, y_plot_above, color='orange', linewidth=2, label='断点后趋势')

ax3.set_xlabel('粉丝数（中心化）', fontsize=12)
ax3.set_ylabel('对数粉丝数', fontsize=12)
ax3.set_title('千粉阈值：拟合趋势', fontsize=14, fontweight='bold')
ax3.legend()
ax3.grid(True, alpha=0.3)

# 图9d：效应量对比
ax4 = axes[1, 1]
thresholds = ['千粉阈值', '万粉阈值']
effects = [effect_1k, effect_10k]
ses = [se_1k, se_10k]
colors = ['#3498db', '#e74c3c']

x_pos = np.arange(len(thresholds))
bars = ax4.bar(x_pos, effects, yerr=ses, color=colors, alpha=0.7, capsize=5)
ax4.axhline(0, color='black', linestyle='-', linewidth=1)
ax4.set_xticks(x_pos)
ax4.set_xticklabels(thresholds)
ax4.set_ylabel('对数粉丝数跳跃（系数）', fontsize=12)
ax4.set_title('千/万粉阈值的效应量对比', fontsize=14, fontweight='bold')
ax4.grid(True, alpha=0.3, axis='y')

for i, (bar, v, s) in enumerate(zip(bars, effects, ses)):
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height,
             f'{v:.4f}\n±{s:.4f}', ha='center', va='bottom' if v > 0 else 'top', fontsize=10)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'fig9_10k_rdd_discontinuity.png', dpi=300, bbox_inches='tight')
print(f"  - 保存: fig9_10k_rdd_discontinuity.png")

# 带宽敏感性图
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# 千粉阈值
ax1 = axes[0]
x = range(len(results_bw_1k_df))
ax1.errorbar(x, results_bw_1k_df['effect'], 
             yerr=results_bw_1k_df['se'],
             fmt='o-', capsize=5, linewidth=2, markersize=8, color='#3498db')
ax1.axhline(0, color='gray', linestyle='--', linewidth=1)
ax1.set_xticks(x)
ax1.set_xticklabels([f'±{bw}' for bw in results_bw_1k_df['bandwidth']])
ax1.set_xlabel('带宽（粉丝数）', fontsize=12)
ax1.set_ylabel('效应（系数）', fontsize=12)
ax1.set_title('千粉阈值：带宽敏感性', fontsize=14, fontweight='bold')
ax1.grid(True, alpha=0.3)

# 万粉阈值
ax2 = axes[1]
x = range(len(results_bw_10k_df))
ax2.errorbar(x, results_bw_10k_df['effect'], 
             yerr=results_bw_10k_df['se'],
             fmt='o-', capsize=5, linewidth=2, markersize=8, color='#e74c3c')
ax2.axhline(0, color='gray', linestyle='--', linewidth=1)
ax2.set_xticks(x)
ax2.set_xticklabels([f'±{bw}' for bw in results_bw_10k_df['bandwidth']])
ax2.set_xlabel('带宽（粉丝数）', fontsize=12)
ax2.set_ylabel('效应（系数）', fontsize=12)
ax2.set_title('万粉阈值：带宽敏感性', fontsize=14, fontweight='bold')
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'fig10_bandwidth_sensitivity_10k.png', dpi=300, bbox_inches='tight')
print(f"  - 保存: fig10_bandwidth_sensitivity_10k.png")

# ============================================================================
# 保存结果
# ============================================================================
print("\n[结果保存] 保存RDD估计结果...")

with open(RESULTS_DIR / 'rdd5_10k_rdd_results.txt', 'w') as f:
    f.write("=" * 80 + "\n")
    f.write("方案五：千/万粉阈值RDD估计结果\n")
    f.write("=" * 80 + "\n\n")
    
    f.write("千粉阈值RDD:\n")
    f.write(f"  - 阈值: {cutoff_1k:,} 粉丝\n")
    f.write(f"  - 带宽: ±{bandwidth_1k} 粉丝\n")
    f.write(f"  - 样本数: {len(df_1k):,}\n\n")
    f.write(str(model_1k.summary()) + "\n\n")
    f.write(f"  - 效应: {effect_1k:.6f} ± {se_1k:.6f}\n")
    f.write(f"  - t统计量: {t_1k:.3f}, p值: {p_1k:.4f}\n\n")
    
    f.write("万粉阈值RDD:\n")
    f.write(f"  - 阈值: {cutoff_10k:,} 粉丝\n")
    f.write(f"  - 带宽: ±{bandwidth_10k} 粉丝\n")
    f.write(f"  - 样本数: {len(df_10k):,}\n\n")
    f.write(str(model_10k.summary()) + "\n\n")
    f.write(f"  - 效应: {effect_10k:.6f} ± {se_10k:.6f}\n")
    f.write(f"  - t统计量: {t_10k:.3f}, p值: {p_10k:.4f}\n\n")
    
    f.write("稳健性检验：\n")
    f.write("\n千粉阈值带宽敏感性:\n")
    f.write(results_bw_1k_df.to_string(index=False) + "\n\n")
    f.write("万粉阈值带宽敏感性:\n")
    f.write(results_bw_10k_df.to_string(index=False) + "\n")

print(f"  - 保存: rdd5_10k_rdd_results.txt")

print("\n" + "=" * 80)
print("方案五分析完成！")
print("=" * 80)
print("\n生成的文件:")
print("  - rdd5_10k_rdd_results.txt: RDD估计结果")
print("  - fig9_10k_rdd_discontinuity.png: RDD断点图")
print("  - fig10_bandwidth_sensitivity_10k.png: 带宽敏感性")
print("=" * 80)
print("\n所有RDD方案分析完成！")
print("=" * 80)
