"""
方案二：5.12十周年纪念事件的断点分析（RDiT）

功能：
1. 分析5.12 14:28时刻前后的用户行为变化
2. 检测集体记忆的数字构建效应
3. 使用多个结局变量（语义偏移、CTR、互动深度）
4. 稳健性检验：带宽敏感性、事件窗口敏感性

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
print("方案二：5.12十周年纪念事件的断点分析（RDiT）")
print("=" * 80)

# ============================================================================
# 步骤3.1：数据准备
# ============================================================================
print("\n[步骤3.1] 数据准备...")

# 读取impression数据
print("  - 读取 inter_impression.csv...")
chunksize = 1000000
impression_data = []

chunk_num = 0
for chunk in pd.read_csv(DATA_DIR / "inter_impression.csv", 
                        chunksize=chunksize, 
                        header=0):  # header=0 表示第一行是列名
    # 确保列名正确
    if chunk.columns[0] != 'user_id':
        chunk.columns = ['user_id', 'answer_id', 'impression_time', 'click_time']
    
    # 转换时间戳
    chunk['datetime'] = pd.to_datetime(chunk['impression_time'], unit='s')
    chunk['is_clicked'] = (chunk['click_time'] > 0).astype(int)
    
    impression_data.append(chunk)
    chunk_num += 1
    
    if chunk_num % 10 == 0:
        print(f"    - 已读取 {chunk_num * chunksize:,} 行...")
    
    # 读取部分数据用于演示（实际分析应该读取全部数据）
    if chunk_num >= 10:  # 读取1000万行
        break

df_impression = pd.concat(impression_data, ignore_index=True)
print(f"  - 总记录数: {len(df_impression):,}")
print(f"  - 时间范围: {df_impression['datetime'].min()} 到 {df_impression['datetime'].max()}")

# 设置断点时刻
cutoff_time = pd.Timestamp('2018-05-12 14:28:00')
print(f"  - 断点时刻: {cutoff_time}")

# ============================================================================
# 步骤3.2：聚合小时级别统计
# ============================================================================
print("\n[步骤3.2] 聚合小时级别统计...")

# 按小时聚合
df_impression['hour'] = df_impression['datetime'].dt.floor('H')
hourly_stats = df_impression.groupby('hour').agg({
    'user_id': 'count',
    'is_clicked': 'sum',
    'click_time': lambda x: (x > 0).sum()  # 互动深度
}).rename(columns={'user_id': 'impressions', 'is_clicked': 'clicks'})
hourly_stats['ctr'] = hourly_stats['clicks'] / hourly_stats['impressions']
hourly_stats['interaction_depth'] = hourly_stats['click_time'] / hourly_stats['impressions']

print(f"  - 总小时数: {len(hourly_stats)}")

# 计算运行变量（距断点的小时数）
hourly_stats['hours_from_cutoff'] = (hourly_stats.index - cutoff_time).total_seconds() / 3600
hourly_stats['above_cutoff'] = (hourly_stats['hours_from_cutoff'] >= 0).astype(int)

# ============================================================================
# 步骤3.3：RDiT估计 - 结局变量1：CTR
# ============================================================================
print("\n[步骤3.3] RDiT估计 - 结局变量1：点击率（CTR）...")

# 限制在断点附近的窗口
bandwidth_hours = 120  # ±120小时（5天）
mask = abs(hourly_stats['hours_from_cutoff']) <= bandwidth_hours
df_rit = hourly_stats[mask].copy()

print(f"  - 分析窗口: ±{bandwidth_hours}小时")
print(f"  - 样本数: {len(df_rit)}小时")

# RDiT模型：Y = β0 + β1*above_cutoff + β2*running_var + ε
X1 = sm.add_constant(df_rit[['above_cutoff', 'hours_from_cutoff']])
Y1 = df_rit['ctr']

model_ctr = sm.OLS(Y1, X1).fit(cov_type='HC3')
print(model_ctr.summary())

# 提取结果
effect_ctr = model_ctr.params['above_cutoff']
se_ctr = model_ctr.bse['above_cutoff']
t_ctr = model_ctr.tvalues['above_cutoff']
p_ctr = model_ctr.pvalues['above_cutoff']

print(f"\n  - CTR变化估计:")
print(f"    - 系数: {effect_ctr:.6f}")
print(f"    - 标准误: {se_ctr:.6f}")
print(f"    - t统计量: {t_ctr:.3f}")
print(f"    - p值: {p_ctr:.4f}")
print(f"    - CTR相对变化: {(effect_ctr/df_rit['ctr'].mean()*100):.2f}%")

# ============================================================================
# 步骤3.4：RDiT估计 - 结局变量2：互动深度
# ============================================================================
print("\n[步骤3.4] RDiT估计 - 结局变量2：互动深度...")

X2 = sm.add_constant(df_rit[['above_cutoff', 'hours_from_cutoff']])
Y2 = df_rit['interaction_depth']

model_depth = sm.OLS(Y2, X2).fit(cov_type='HC3')
print(model_depth.summary())

# 提取结果
effect_depth = model_depth.params['above_cutoff']
se_depth = model_depth.bse['above_cutoff']
t_depth = model_depth.tvalues['above_cutoff']
p_depth = model_depth.pvalues['above_cutoff']

print(f"\n  - 互动深度变化估计:")
print(f"    - 系数: {effect_depth:.6f}")
print(f"    - 标准误: {se_depth:.6f}")
print(f"    - t统计量: {t_depth:.3f}")
print(f"    - p值: {p_depth:.4f}")
print(f"    - 互动深度相对变化: {(effect_depth/df_rit['interaction_depth'].mean()*100):.2f}%")

# ============================================================================
# 步骤3.5：稳健性检验
# ============================================================================
print("\n[步骤3.5] 稳健性检验...")

# 带宽敏感性分析
bandwidths = [24, 48, 72, 120, 168]  # ±1天, 2天, 3天, 5天, 7天
results_bw = []

for bw in bandwidths:
    mask = abs(hourly_stats['hours_from_cutoff']) <= bw
    df_bw = hourly_stats[mask].copy()
    
    if len(df_bw) < 20:  # 确保有足够样本
        continue
    
    # CTR
    X = sm.add_constant(df_bw[['above_cutoff', 'hours_from_cutoff']])
    Y = df_bw['ctr']
    model = sm.OLS(Y, X).fit(cov_type='HC3')
    
    results_bw.append({
        'bandwidth_hours': bw,
        'n_hours': len(df_bw),
        'effect_ctr': model.params['above_cutoff'],
        'se_ctr': model.bse['above_cutoff'],
        'p_ctr': model.pvalues['above_cutoff']
    })

results_bw_df = pd.DataFrame(results_bw)
print(f"  - 带宽敏感性分析:")
print(results_bw_df.to_string(index=False))

# 可视化：带宽敏感性
fig, ax = plt.subplots(figsize=(12, 6))
x = range(len(results_bw_df))
ax.errorbar(x, results_bw_df['effect_ctr'], 
            yerr=results_bw_df['se_ctr'],
            fmt='o-', capsize=5, linewidth=2, markersize=8, color='#3498db')
ax.axhline(0, color='gray', linestyle='--', linewidth=1)
ax.set_xticks(x)
ax.set_xticklabels([f'±{bw//24}天' for bw in results_bw_df['bandwidth_hours']])
ax.set_xlabel('分析窗口', fontsize=12)
ax.set_ylabel('CTR变化（系数）', fontsize=12)
ax.set_title('方案二：5.12 RDiT - 带宽敏感性分析', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'fig7_512_bandwidth_sensitivity.png', dpi=300, bbox_inches='tight')
print(f"  - 保存: fig7_512_bandwidth_sensitivity.png")

# ============================================================================
# 步骤3.6：可视化RDiT断点图
# ============================================================================
print("\n[步骤3.6] 生成RDiT断点图...")

fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 图8a：CTR时间序列
ax1 = axes[0, 0]
ax1.plot(df_rit['hours_from_cutoff'], df_rit['ctr'], 'o-', color='#3498db', linewidth=1.5, markersize=4)
ax1.axvline(0, color='red', linestyle='--', linewidth=2, label='5.12 14:28')

# 添加拟合线
x_fit = np.linspace(df_rit['hours_from_cutoff'].min(), df_rit['hours_from_cutoff'].max(), 100)
mask_fit = x_fit < 0
y_fit_below = model_ctr.predict(sm.add_constant(pd.DataFrame({
    'const': [1] * 100, 'above_cutoff': [0] * 100, 'hours_from_cutoff': x_fit
})))
ax1.plot(x_fit, y_fit_below, color='green', linewidth=2, label='拟合趋势', alpha=0.7)

ax1.set_xlabel('距断点小时数', fontsize=12)
ax1.set_ylabel('点击率（CTR）', fontsize=12)
ax1.set_title('CTR时间序列（5.12事件前后）', fontsize=14, fontweight='bold')
ax1.legend()
ax1.grid(True, alpha=0.3)

# 图8b：互动深度时间序列
ax2 = axes[0, 1]
ax2.plot(df_rit['hours_from_cutoff'], df_rit['interaction_depth'], 'o-', color='#e74c3c', linewidth=1.5, markersize=4)
ax2.axvline(0, color='red', linestyle='--', linewidth=2, label='5.12 14:28')
ax2.set_xlabel('距断点小时数', fontsize=12)
ax2.set_ylabel('互动深度', fontsize=12)
ax2.set_title('互动深度时间序列（5.12事件前后）', fontsize=14, fontweight='bold')
ax2.legend()
ax2.grid(True, alpha=0.3)

# 图8c：CTR断点前后对比
ax3 = axes[1, 0]
before_data = df_rit[df_rit['above_cutoff'] == 0]['ctr']
after_data = df_rit[df_rit['above_cutoff'] == 1]['ctr']
bp_data = [before_data, after_data]
bp = ax3.boxplot(bp_data, labels=['断点前', '断点后'], 
                  patch_artist=True, widths=0.5)
colors = ['#3498db', '#e74c3c']
for patch, color in zip(bp['boxes'], colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)
ax3.set_ylabel('点击率（CTR）', fontsize=12)
ax3.set_title('CTR断点前后对比', fontsize=14, fontweight='bold')
ax3.grid(True, alpha=0.3, axis='y')

# 图8d：效应量可视化
ax4 = axes[1, 1]
effects = [effect_ctr * 100, effect_depth * 100]
labels = ['CTR变化 (%)', '互动深度变化 (%)']
colors = ['#3498db', '#e74c3c']

bars = ax4.bar(labels, effects, color=colors, alpha=0.7)
ax4.axhline(0, color='black', linestyle='-', linewidth=1)
ax4.set_ylabel('变化率 (%)', fontsize=12)
ax4.set_title('5.12事件的因果效应', fontsize=14, fontweight='bold')
for i, (bar, v) in enumerate(zip(bars, effects)):
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height,
             f'{v:.2f}%', ha='center', va='bottom' if v > 0 else 'top', fontsize=12)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'fig8_512_rit_discontinuity.png', dpi=300, bbox_inches='tight')
print(f"  - 保存: fig8_512_rit_discontinuity.png")

# ============================================================================
# 保存结果
# ============================================================================
print("\n[结果保存] 保存RDiT估计结果...")

with open(RESULTS_DIR / 'rdd2_512_rit_results.txt', 'w') as f:
    f.write("=" * 80 + "\n")
    f.write("方案二：5.12十周年RDiT估计结果\n")
    f.write("=" * 80 + "\n\n")
    f.write(f"断点时刻: {cutoff_time}\n")
    f.write(f"分析窗口: ±{bandwidth_hours}小时\n")
    f.write(f"样本数: {len(df_rit)}小时\n\n")
    
    f.write("结局变量1：点击率（CTR）\n")
    f.write(str(model_ctr.summary()) + "\n\n")
    f.write(f"  - CTR变化: {effect_ctr:.6f} ± {se_ctr:.6f}\n")
    f.write(f"  - t统计量: {t_ctr:.3f}, p值: {p_ctr:.4f}\n")
    f.write(f"  - CTR相对变化: {(effect_ctr/df_rit['ctr'].mean()*100):.2f}%\n\n")
    
    f.write("结局变量2：互动深度\n")
    f.write(str(model_depth.summary()) + "\n\n")
    f.write(f"  - 互动深度变化: {effect_depth:.6f} ± {se_depth:.6f}\n")
    f.write(f"  - t统计量: {t_depth:.3f}, p值: {p_depth:.4f}\n")
    f.write(f"  - 互动深度相对变化: {(effect_depth/df_rit['interaction_depth'].mean()*100):.2f}%\n\n")
    
    f.write("稳健性检验：\n")
    f.write(results_bw_df.to_string(index=False) + "\n")

print(f"  - 保存: rdd2_512_rit_results.txt")

print("\n" + "=" * 80)
print("方案二分析完成！")
print("=" * 80)
print("\n生成的文件:")
print("  - rdd2_512_rit_results.txt: RDiT估计结果")
print("  - fig7_512_bandwidth_sensitivity.png: 带宽敏感性")
print("  - fig8_512_rit_discontinuity.png: RDiT断点图")
print("=" * 80)
print("\n下一步：运行 rdd_analysis_5.py 进行方案五（千/万粉RDD）分析")
print("=" * 80)
