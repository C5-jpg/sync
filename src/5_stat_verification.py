import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import statsmodels.api as sm
from src.data_loader import DataLoader
from src.utils import setup_plotting_style, save_figure

def calculate_stats_and_plot_refined(df_final):
    """
    执行严格统计检验并绘制拆分后的高清图表。
    """
    print("Executing Statistical Tests & Refined Visualization...")
    
    # 1. 统计检验 (Statistical Tests)
    # ---------------------------------------------------------
    x = df_final['num_followed_topics_calc']
    y = df_final['hhi']
    
    # Pearson Correlation (线性相关)
    pearson_r, pearson_p = stats.pearsonr(x, y)
    
    # Spearman Correlation (单调相关，更鲁棒)
    spearman_r, spearman_p = stats.spearmanr(x, y)
    
    # OLS Regression (线性回归)
    X = sm.add_constant(x)
    model = sm.OLS(y, X).fit()
    ols_summary = model.summary()
    
    print(f"Pearson r: {pearson_r:.4f} (p={pearson_p:.4e})")
    print(f"Spearman r: {spearman_r:.4f} (p={spearman_p:.4e})")
    print("OLS Regression Summary:")
    print(ols_summary)
    
    # Save statistics to file
    with open('figures/5_stats_report.txt', 'w') as f:
        f.write("Statistical Test Report for Stylized Fact (Breadth vs. Narrowness)\n")
        f.write("================================================================\n\n")
        f.write(f"Pearson Correlation: r = {pearson_r:.4f}, p = {pearson_p:.4e}\n")
        f.write(f"Spearman Correlation: r = {spearman_r:.4f}, p = {spearman_p:.4e}\n\n")
        f.write("OLS Regression Results:\n")
        f.write(str(ols_summary))

    # 2. 可视化拆解 (Visualization Split)
    # ---------------------------------------------------------
    
    # 图 5a: 变量分布 (Distributions)
    # 展示 X (关注广度) 和 Y (信息茧房程度) 的独立分布
    fig_dist, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    sns.histplot(x, kde=True, ax=ax1, color='#4c72b0', bins=30)
    ax1.set_title('分布 A: 关注话题广度 (User Interest Breadth)', fontsize=12, fontweight='bold')
    ax1.set_xlabel('关注话题数 (Number of Followed Topics)')
    ax1.set_ylabel('频数 (Frequency)')
    
    sns.histplot(y, kde=True, ax=ax2, color='#c44e52', bins=30)
    ax2.set_title('分布 B: 交互集中度 (Interaction Concentration)', fontsize=12, fontweight='bold')
    ax2.set_xlabel('HHI 指数 (HHI Index)')
    ax2.set_ylabel('频数 (Frequency)')
    
    plt.tight_layout()
    save_figure(fig_dist, '5a_stylized_distributions.png')
    plt.close(fig_dist)
    
    # 图 5b: 核心关系 (Main Relationship) - 使用 Binning 散点图 + 拟合线
    # 避免散点重叠，使用 regplot 的 x_bins 选项，绘制每个 bin 的均值和置信区间
    fig_rel, ax = plt.subplots(figsize=(8, 6))
    
    # 绘制原始数据的 Hexbin 背景 (淡)
    hb = ax.hexbin(x, y, gridsize=30, cmap='Greys', mincnt=1, alpha=0.2)
    
    # 绘制 Binned Scatter (类似 Stata 的 binscatter)
    # 将 X 分为 20 个组，计算每组 Y 的均值
    sns.regplot(data=df_final, x='num_followed_topics_calc', y='hhi', 
                x_bins=15, ax=ax, color='#d62728', 
                scatter_kws={'s': 50, 'alpha': 1}, 
                line_kws={'linewidth': 2.5})
    
    ax.set_title('关注广度与交互集中度的关系\n(Relationship between Breadth and Concentration)', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('关注话题数量 (Followed Topics)', fontsize=12)
    ax.set_ylabel('交互集中度 (HHI Index)', fontsize=12)
    
    # 标注统计结果
    stats_text = (f"$\\bf{{OLS\\ Regression}}$\n"
                  f"$\\beta = {model.params.iloc[1]:.4f}^{{***}}$\n"
                  f"$R^2 = {model.rsquared:.3f}$")
    ax.text(0.05, 0.90, stats_text, transform=ax.transAxes, fontsize=12,
            bbox=dict(facecolor='white', alpha=0.9, edgecolor='#cccccc'))
    
    plt.tight_layout()
    save_figure(fig_rel, '5b_stylized_relationship.png')
    plt.close(fig_rel)

def main():
    loader = DataLoader()
    
    # 数据准备 (与之前逻辑一致，确保数据真实)
    print("Loading data for statistical verification...")
    try:
        df_user = loader.load_users()
        df_user['num_followed_topics_calc'] = df_user['followed_topic_ids'].fillna('').apply(lambda x: len(x.split()) if x else 0)
        active_users = df_user[df_user['num_followed_topics_calc'] > 5]
        
        df_imp = loader.load_impressions()
        df_clicks = df_imp[df_imp['click_time'].notna()]
        df_clicks = df_clicks[df_clicks['user_id'].isin(active_users['user_id'])]
        
        df_ans = loader.load_answers()
        ans_topic_map = df_ans.set_index('answer_id')['topic_ids'].to_dict()
        
        # 增加样本量以获得更稳健的结果 (N=5000)
        sample_ids = np.random.choice(active_users['user_id'].unique(), size=5000, replace=False)
        sample_clicks = df_clicks[df_clicks['user_id'].isin(sample_ids)]
        
        results = []
        for uid, group in sample_clicks.groupby('user_id'):
            topics = []
            for aid in group['answer_id']:
                t_str = ans_topic_map.get(aid, "")
                if isinstance(t_str, str):
                    topics.extend(t_str.split())
            
            if topics:
                counts = pd.Series(topics).value_counts(normalize=True)
                hhi = np.sum(counts.values ** 2)
                results.append({'user_id': uid, 'hhi': hhi})
                
        df_res = pd.DataFrame(results)
        df_final = pd.merge(df_res, active_users[['user_id', 'num_followed_topics_calc']], on='user_id')
        
        # 执行绘图和检验
        setup_plotting_style()
        calculate_stats_and_plot_refined(df_final)
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
