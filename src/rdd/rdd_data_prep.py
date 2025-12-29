"""
RDD数据准备脚本 - 阶段一：数据探索与断点探测

功能：
1. 优秀回答者标签分布分析
2. 时间序列特征分析
3. 千/万粉阈值分析
4. 生成初步可视化图表

作者：Heke
日期：2025-12-28
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sys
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
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 80)
print("RDD数据准备 - 阶段一：数据探索与断点探测")
print("=" * 80)

# ============================================================================
# 任务1.1：优秀回答者标签分布分析
# ============================================================================
print("\n[任务1.1] 优秀回答者标签分布分析...")

# 读取数据
print("  - 读取 info_author.csv...")
df_author = pd.read_csv(DATA_DIR / "info_author.csv")
# 确保列名正确
df_author.columns = ['author_id', 'is_excellent_author', 'followers', 'is_excellent_answerer']

print(f"  - 总作者数: {len(df_author):,}")
print(f"  - 优秀回答者数量: {df_author['is_excellent_answerer'].sum():,}")
print(f"  - 优秀回答者占比: {df_author['is_excellent_answerer'].mean()*100:.2f}%")

# 读取用户数据（获取获赞数）
print("  - 读取 info_user.csv...")
df_user = pd.read_csv(DATA_DIR / "info_user.csv", usecols=[0, 12])
df_user.columns = ['user_id', 'likes_received']

# 合并数据
print("  - 合并作者和用户数据...")
df_analysis = df_author.merge(df_user, left_on='author_id', right_on='user_id', how='left')
df_analysis['likes_received'] = df_analysis['likes_received'].fillna(0)

print(f"  - 合并后记录数: {len(df_analysis):,}")

# 计算不同获赞数区间的优秀率
print("  - 计算不同获赞数区间的优秀率...")
df_analysis['likes_log'] = np.log1p(df_analysis['likes_received'])
df_analysis['followers_log'] = np.log1p(df_analysis['followers'])

# 创建获赞数分箱
bins = [0, 10, 100, 1000, 10000, 100000, np.inf]
labels = ['0-10', '10-100', '100-1K', '1K-10K', '10K-100K', '100K+']
df_analysis['likes_bin'] = pd.cut(df_analysis['likes_received'], bins=bins, labels=labels)

# 计算每个区间的优秀率
excellent_rate_by_bin = df_analysis.groupby('likes_bin')['is_excellent_answerer'].agg(['mean', 'count'])
excellent_rate_by_bin['rate_pct'] = excellent_rate_by_bin['mean'] * 100

print("\n不同获赞数区间的优秀回答者占比：")
print(excellent_rate_by_bin[['count', 'rate_pct']])

# 可视化1：优秀回答者概率分布
print("\n  - 生成可视化图表...")
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 图1a：整体分布
ax1 = axes[0, 0]
excellent_counts = df_analysis['is_excellent_answerer'].value_counts()
ax1.bar(['非优秀回答者', '优秀回答者'], excellent_counts.values, 
        color=['#3498db', '#e74c3c'], alpha=0.7)
ax1.set_title('优秀回答者标签整体分布', fontsize=14, fontweight='bold')
ax1.set_ylabel('作者数量', fontsize=12)
for i, v in enumerate(excellent_counts.values):
    ax1.text(i, v, f'{v:,}', ha='center', va='bottom', fontsize=11)

# 图1b：按获赞数分箱的优秀率
ax2 = axes[0, 1]
x_pos = np.arange(len(excellent_rate_by_bin))
bars = ax2.bar(x_pos, excellent_rate_by_bin['rate_pct'], 
               color='#2ecc71', alpha=0.7)
ax2.set_xticks(x_pos)
ax2.set_xticklabels(excellent_rate_by_bin.index, rotation=45, ha='right')
ax2.set_title('不同获赞数区间的优秀回答者占比', fontsize=14, fontweight='bold')
ax2.set_ylabel('优秀回答者占比 (%)', fontsize=12)
for i, v in enumerate(excellent_rate_by_bin['rate_pct']):
    ax2.text(i, v, f'{v:.1f}%', ha='center', va='bottom', fontsize=10)

# 图1c：粉丝数分布（优秀 vs 非优秀）
ax3 = axes[1, 0]
sns.kdeplot(data=df_analysis[df_analysis['is_excellent_answerer']==0], 
            x='followers_log', label='非优秀回答者', ax=ax3, fill=True, alpha=0.5)
sns.kdeplot(data=df_analysis[df_analysis['is_excellent_answerer']==1], 
            x='followers_log', label='优秀回答者', ax=ax3, fill=True, alpha=0.5)
ax3.set_title('粉丝数分布对比（对数）', fontsize=14, fontweight='bold')
ax3.set_xlabel('粉丝数（对数）', fontsize=12)
ax3.set_ylabel('密度', fontsize=12)
ax3.legend()

# 图1d：获赞数分布（优秀 vs 非优秀）
ax4 = axes[1, 1]
sns.kdeplot(data=df_analysis[df_analysis['is_excellent_answerer']==0], 
            x='likes_log', label='非优秀回答者', ax=ax4, fill=True, alpha=0.5)
sns.kdeplot(data=df_analysis[df_analysis['is_excellent_answerer']==1], 
            x='likes_log', label='优秀回答者', ax=ax4, fill=True, alpha=0.5)
ax4.set_title('获赞数分布对比（对数）', fontsize=14, fontweight='bold')
ax4.set_xlabel('获赞数（对数）', fontsize=12)
ax4.set_ylabel('密度', fontsize=12)
ax4.legend()

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'fig1_excellent_rate_distribution.png', dpi=300, bbox_inches='tight')
print(f"  - 保存图表: {OUTPUT_DIR / 'fig1_excellent_rate_distribution.png'}")

# ============================================================================
# 任务1.2：时间序列特征分析
# ============================================================================
print("\n[任务1.2] 时间序列特征分析...")

# 读取impression数据的前100万行作为样本
print("  - 读取 inter_impression.csv (样本100万行)...")
sample_impression = pd.read_csv(DATA_DIR / "inter_impression.csv", nrows=1000000)
sample_impression.columns = ['user_id', 'answer_id', 'impression_time', 'click_time']

# 转换时间戳
print("  - 转换时间戳...")
sample_impression['datetime'] = pd.to_datetime(sample_impression['impression_time'], unit='s')
sample_impression['is_clicked'] = (sample_impression['click_time'] > 0).astype(int)

# 计算小时级别的流量
print("  - 聚合小时级别流量...")
sample_impression['hour'] = sample_impression['datetime'].dt.floor('H')
hourly_stats = sample_impression.groupby('hour').agg({
    'user_id': 'count',
    'is_clicked': 'sum'
}).rename(columns={'user_id': 'impressions', 'is_clicked': 'clicks'})
hourly_stats['ctr'] = hourly_stats['clicks'] / hourly_stats['impressions']

print(f"  - 时间范围: {hourly_stats.index.min()} 到 {hourly_stats.index.max()}")
print(f"  - 总小时数: {len(hourly_stats)}")

# 标记5.12 14:28时刻
cutoff_time = pd.Timestamp('2018-05-12 14:28:00')
print(f"  - 断点时刻: {cutoff_time}")

# 可视化2：时间流量趋势
fig, axes = plt.subplots(3, 1, figsize=(16, 12))

# 图2a：曝光量趋势
ax1 = axes[0]
ax1.plot(hourly_stats.index, hourly_stats['impressions'], 
         color='#3498db', linewidth=1.5)
ax1.axvline(cutoff_time, color='red', linestyle='--', linewidth=2, label='5.12 14:28')
ax1.set_title('每小时曝光量趋势', fontsize=14, fontweight='bold')
ax1.set_ylabel('曝光量', fontsize=12)
ax1.legend()
ax1.grid(True, alpha=0.3)

# 图2b：点击量趋势
ax2 = axes[1]
ax2.plot(hourly_stats.index, hourly_stats['clicks'], 
         color='#e74c3c', linewidth=1.5)
ax2.axvline(cutoff_time, color='red', linestyle='--', linewidth=2, label='5.12 14:28')
ax2.set_title('每小时点击量趋势', fontsize=14, fontweight='bold')
ax2.set_ylabel('点击量', fontsize=12)
ax2.legend()
ax2.grid(True, alpha=0.3)

# 图2c：CTR趋势
ax3 = axes[2]
ax3.plot(hourly_stats.index, hourly_stats['ctr'], 
         color='#2ecc71', linewidth=1.5)
ax3.axvline(cutoff_time, color='red', linestyle='--', linewidth=2, label='5.12 14:28')
ax3.set_title('每小时点击率（CTR）趋势', fontsize=14, fontweight='bold')
ax3.set_ylabel('CTR', fontsize=12)
ax3.legend()
ax3.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'fig2_time_trend.png', dpi=300, bbox_inches='tight')
print(f"  - 保存图表: {OUTPUT_DIR / 'fig2_time_trend.png'}")

# ============================================================================
# 任务1.3：千/万粉阈值分析
# ============================================================================
print("\n[任务1.3] 千/万粉阈值分析...")

# 统计粉丝数分布
print(f"  - 粉丝数统计:")
print(f"    - 平均值: {df_author['followers'].mean():.2f}")
print(f"    - 中位数: {df_author['followers'].median():.2f}")
print(f"    - 最大值: {df_author['followers'].max():,}")
print(f"    - 零粉丝数用户: {(df_author['followers']==0).sum():,}")

# 计算关键阈值附近的样本密度
thresholds = [999, 1000, 9999, 10000]
for threshold in thresholds:
    range_width = 50
    mask = (df_author['followers'] >= threshold - range_width) & \
           (df_author['followers'] <= threshold + range_width)
    count = mask.sum()
    print(f"  - {threshold}附近(±{range_width}): {count:,}个作者")

# 可视化3：粉丝数分布
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 图3a：粉丝数整体分布（直方图）
ax1 = axes[0, 0]
ax1.hist(df_author['followers'], bins=100, color='#9b59b6', alpha=0.7, edgecolor='black')
ax1.set_xlabel('粉丝数', fontsize=12)
ax1.set_ylabel('作者数量', fontsize=12)
ax1.set_title('粉丝数分布（线性刻度）', fontsize=14, fontweight='bold')
ax1.set_xlim(0, df_author['followers'].quantile(0.99))

# 图3b：粉丝数分布（对数）
ax2 = axes[0, 1]
ax2.hist(np.log1p(df_author['followers']), bins=100, color='#9b59b6', alpha=0.7, edgecolor='black')
ax2.set_xlabel('粉丝数（对数）', fontsize=12)
ax2.set_ylabel('作者数量', fontsize=12)
ax2.set_title('粉丝数分布（对数刻度）', fontsize=14, fontweight='bold')

# 图3c：千粉附近放大
ax3 = axes[1, 0]
mask_1k = (df_author['followers'] >= 900) & (df_author['followers'] <= 1100)
ax3.hist(df_author.loc[mask_1k, 'followers'], bins=40, color='#f39c12', alpha=0.7, edgecolor='black')
ax3.axvline(1000, color='red', linestyle='--', linewidth=2, label='1000粉')
ax3.set_xlabel('粉丝数', fontsize=12)
ax3.set_ylabel('作者数量', fontsize=12)
ax3.set_title('千粉附近分布（900-1100）', fontsize=14, fontweight='bold')
ax3.legend()

# 图3d：万粉附近放大
ax4 = axes[1, 1]
mask_10k = (df_author['followers'] >= 9900) & (df_author['followers'] <= 10100)
ax4.hist(df_author.loc[mask_10k, 'followers'], bins=40, color='#1abc9c', alpha=0.7, edgecolor='black')
ax4.axvline(10000, color='red', linestyle='--', linewidth=2, label='10000粉')
ax4.set_xlabel('粉丝数', fontsize=12)
ax4.set_ylabel('作者数量', fontsize=12)
ax4.set_title('万粉附近分布（9900-10100）', fontsize=14, fontweight='bold')
ax4.legend()

plt.tight_layout()
plt.savefig(OUTPUT_DIR / 'fig3_follower_distribution.png', dpi=300, bbox_inches='tight')
print(f"  - 保存图表: {OUTPUT_DIR / 'fig3_follower_distribution.png'}")

# ============================================================================
# 保存数据预处理结果
# ============================================================================
print("\n[数据保存] 保存预处理结果...")

# 保存分析数据集
df_analysis.to_parquet(BASE_DIR / "output" / "rdd_results" / "author_analysis_data.parquet")
print(f"  - 保存: author_analysis_data.parquet")

# 保存分箱统计
excellent_rate_by_bin.to_csv(BASE_DIR / "output" / "rdd_results" / "excellent_rate_by_bin.csv")
print(f"  - 保存: excellent_rate_by_bin.csv")

# 保存小时级别统计
hourly_stats.to_csv(BASE_DIR / "output" / "rdd_results" / "hourly_stats_sample.csv")
print(f"  - 保存: hourly_stats_sample.csv")

print("\n" + "=" * 80)
print("阶段一完成！已生成3张可视化图表和预处理数据。")
print("=" * 80)
print("\n下一步：运行 rdd_analysis_1.py 进行方案一（优秀回答者RDD）分析")
print("=" * 80)
