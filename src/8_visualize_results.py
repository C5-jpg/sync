import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
from matplotlib.font_manager import FontProperties

# --- Configuration ---
DATA_DIR = 'data'
PROCESSED_DIR = os.path.join(DATA_DIR, 'processed')
FIGURE_DIR = 'figures'
os.makedirs(FIGURE_DIR, exist_ok=True)

# Set Font for Chinese Support (Noto Sans CJK)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Noto Sans CJK JP', 'Noto Sans CJK SC', 'WenQuanYi Micro Hei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def load_data():
    print("Loading data...")
    # Load computed metrics
    df_metrics = pd.read_csv(os.path.join(PROCESSED_DIR, 'user_advanced_features.csv'))
    
    # Load original user info to get 'followed_topic_count' (or calculate from raw if needed)
    # Actually we can merge with info_user.csv to get raw counts if not in metrics
    # But wait, metrics file doesn't have count. Let's get it from info_user.
    
    df_user = pd.read_csv(os.path.join(DATA_DIR, 'info_user.csv'), usecols=['user_id', 'followed_topic_ids'])
    df_user['followed_count'] = df_user['followed_topic_ids'].astype(str).apply(lambda x: len(x.split()) if pd.notna(x) else 0)
    
    # Merge
    df = pd.merge(df_metrics, df_user[['user_id', 'followed_count']], on='user_id', how='inner')
    
    # Filter valid
    df = df[df['followed_count'] >= 5]
    return df

def plot_path_c_active_ratio(df):
    """
    Path C: Active Ratio vs Followed Count.
    Demonstrates 'The Illusion of Polymathy'.
    """
    print("Plotting Path C (Active Ratio)...")
    plt.figure(figsize=(10, 6))
    
    # Use Hexbin for large data density
    # Log scale for X axis
    x = df['followed_count']
    y = df['active_ratio']
    
    plt.hexbin(x, y, gridsize=50, cmap='inferno', bins='log', xscale='log')
    plt.colorbar(label='Log10(User Count)')
    
    # Add trend line (Lowess or simple rolling mean)
    # Rolling mean
    df_sorted = df.sort_values('followed_count')
    rolling_mean = df_sorted['active_ratio'].rolling(window=5000, min_periods=100).mean()
    plt.plot(df_sorted['followed_count'], rolling_mean, color='cyan', linewidth=2, label='Trend (Rolling Mean)')
    
    plt.xlabel('关注话题数 (Followed Topic Count, Log Scale)')
    plt.ylabel('活跃关注比 (Active Ratio)')
    plt.title('Path C: 关注越多，真的看越多吗？(The Illusion of Polymathy)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.savefig(os.path.join(FIGURE_DIR, 'path_c_active_ratio.png'), dpi=300, bbox_inches='tight')
    plt.close()

def plot_path_a_span_distribution(df):
    """
    Path A: Topic Span Distribution by User Group.
    High Count vs Low Count Users.
    """
    print("Plotting Path A (Topic Span)...")
    plt.figure(figsize=(10, 6))
    
    # Split users into quantiles
    # Low: Bottom 25%, High: Top 25%
    q1 = df['followed_count'].quantile(0.25)
    q3 = df['followed_count'].quantile(0.75)
    
    low_group = df[df['followed_count'] <= q1]['topic_span']
    high_group = df[df['followed_count'] >= q3]['topic_span']
    
    data_to_plot = [low_group, high_group]
    labels = [f'Low Follow (<{int(q1)})', f'High Follow (>{int(q3)})']
    
    # Violin Plot
    sns.violinplot(data=data_to_plot, orient='h', palette="muted")
    plt.yticks([0, 1], labels)
    plt.xlabel('话题跨度 (Topic Span Score)')
    plt.title('Path A: "博学者"的话题跨度真的更大吗？')
    
    plt.savefig(os.path.join(FIGURE_DIR, 'path_a_span_dist.png'), dpi=300, bbox_inches='tight')
    plt.close()

def plot_path_b_algorithm_cage(df):
    """
    Path B: KL Divergence vs Topic Span.
    Does algorithm punish high span users?
    """
    print("Plotting Path B (Algorithm Cage)...")
    plt.figure(figsize=(10, 6))
    
    # Sample for scatter plot speed if data is huge
    plot_df = df.sample(n=min(10000, len(df)), random_state=42)
    
    sns.regplot(x='topic_span', y='kl_divergence', data=plot_df, 
                scatter_kws={'alpha':0.3, 's':10}, line_kws={'color':'red'})
    
    plt.xlabel('用户潜在跨度 (Topic Span)')
    plt.ylabel('算法偏差 (KL Divergence)')
    plt.title('Path B: 算法是否在遏制跨界？(Algorithm Cage)')
    
    # Calculate Correlation
    corr = df['topic_span'].corr(df['kl_divergence'])
    plt.text(0.05, 0.95, f'Correlation: {corr:.3f}', transform=plt.gca().transAxes, 
             fontsize=12, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    plt.savefig(os.path.join(FIGURE_DIR, 'path_b_algo_cage.png'), dpi=300, bbox_inches='tight')
    plt.close()

def main():
    df = load_data()
    print(f"Data loaded: {len(df)} users")
    
    plot_path_c_active_ratio(df)
    plot_path_a_span_distribution(df)
    plot_path_b_algorithm_cage(df)
    print("All plots generated in 'figures/' directory.")

if __name__ == "__main__":
    main()
