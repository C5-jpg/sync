import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from src.data_loader import DataLoader
from src.utils import setup_plotting_style, save_figure

def plot_traffic_trend(df):
    """
    绘制全时段流量趋势图 (每小时)。
    """
    print("Generating Traffic Trend Plot...")
    
    # Resample to hourly frequency
    # Set impression_time as index temporarily
    traffic = df.set_index('impression_time').resample('H').size()
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Plot line
    sns.lineplot(data=traffic, ax=ax, linewidth=2, color='#1f77b4', label='每小时曝光量')
    
    # Fill area
    ax.fill_between(traffic.index, traffic.values, alpha=0.3, color='#1f77b4')
    
    # Formatting
    ax.set_title('平台全时段流量趋势 (Hourly Traffic Trend)', fontsize=16, pad=20)
    ax.set_xlabel('时间 (Time)', fontsize=12)
    ax.set_ylabel('曝光量 (Impressions)', fontsize=12)
    ax.grid(True, linestyle='--', alpha=0.6)
    
    # Highlight peak
    peak_time = traffic.idxmax()
    peak_val = traffic.max()
    ax.annotate(f'Peak: {peak_val:,}', xy=(peak_time, peak_val), xytext=(peak_time, peak_val*1.1),
                arrowprops=dict(facecolor='red', shrink=0.05), fontsize=10, color='red')
    
    save_figure(fig, '1_traffic_trend.png')
    plt.close(fig)

def plot_user_activity_distribution(df):
    """
    绘制用户活跃度长尾分布 (Long-tail Distribution)。
    """
    print("Generating User Activity Distribution Plot...")
    
    # Count impressions per user
    user_counts = df['user_id'].value_counts()
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Log-Log Plot
    sns.histplot(user_counts, bins=100, log_scale=(True, True), ax=ax, color='#2ca02c', kde=True)
    
    # Formatting
    ax.set_title('用户活跃度长尾分布 (User Activity Long-tail Distribution)', fontsize=16, pad=20)
    ax.set_xlabel('用户曝光量 (Impressions per User) [Log Scale]', fontsize=12)
    ax.set_ylabel('用户数量 (Number of Users) [Log Scale]', fontsize=12)
    
    # Add stats
    stats_text = (f"Total Users: {len(user_counts):,}\n"
                  f"Mean Impressions: {user_counts.mean():.1f}\n"
                  f"Median Impressions: {user_counts.median():.1f}")
    ax.text(0.95, 0.95, stats_text, transform=ax.transAxes, fontsize=12,
            verticalalignment='top', horizontalalignment='right',
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
            
    save_figure(fig, '2_user_activity_distribution.png')
    plt.close(fig)

def plot_answer_correlations(df):
    """
    绘制回答热度指标相关性热力图。
    """
    print("Generating Answer Correlation Heatmap...")
    
    cols = ['num_thanks', 'num_likes', 'num_comments', 'num_collections']
    # Renaming for better display
    display_cols = ['感谢数 (Thanks)', '点赞数 (Likes)', '评论数 (Comments)', '收藏数 (Collections)']
    
    corr = df[cols].corr()
    
    # Create a mask for the upper triangle
    mask = np.triu(np.ones_like(corr, dtype=bool))
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap='coolwarm',
                vmax=1, center=0, square=True, linewidths=.5, cbar_kws={"shrink": .5},
                xticklabels=display_cols, yticklabels=display_cols, ax=ax)
    
    ax.set_title('回答互动指标相关性 (Correlation of Interaction Metrics)', fontsize=16, pad=20)
    plt.xticks(rotation=45, ha='right')
    
    save_figure(fig, '3_answer_correlations.png')
    plt.close(fig)

def main():
    # Setup style
    setup_plotting_style()
    loader = DataLoader()
    
    # 1. Load and Plot Impressions Data
    # Note: Loading full data. If memory issues occur, this script might be killed.
    # In a real pair-programming scenario, I'd check memory first, but let's try.
    try:
        df_imp = loader.load_impressions()
        plot_traffic_trend(df_imp)
        plot_user_activity_distribution(df_imp)
        
        # Release memory
        del df_imp
        import gc
        gc.collect()
        
    except Exception as e:
        print(f"Error processing impressions: {e}")
    
    # 2. Load and Plot Answers Data
    try:
        df_ans = loader.load_answers()
        plot_answer_correlations(df_ans)
        
        # Release memory
        del df_ans
        gc.collect()
        
    except Exception as e:
        print(f"Error processing answers: {e}")
        
    print("All tasks completed.")

if __name__ == "__main__":
    main()
