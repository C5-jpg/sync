import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from src.data_loader import DataLoader
from src.utils import setup_plotting_style, save_figure

def calculate_entropy(probabilities):
    """计算香农熵"""
    # Filter out zeros to avoid log(0)
    probs = probabilities[probabilities > 0]
    return -np.sum(probs * np.log2(probs))

def calculate_hhi(probabilities):
    """计算 HHI 指数 (Sum of squared probabilities)"""
    return np.sum(probabilities ** 2)

def verify_stylized_fact_breadth_vs_polarization():
    """
    验证风格化事实：
    关注话题广度 (Breadth) vs 实际交互集中度 (Polarization/Concentration)
    """
    print("Verifying Stylized Fact: Breadth vs. Polarization...")
    loader = DataLoader()
    
    # 1. Load User Info (Breadth)
    df_user = loader.load_users()
    # 'followed_topic_ids' is a space-separated string
    # We need to count the number of topics
    df_user['num_followed_topics_calc'] = df_user['followed_topic_ids'].fillna('').apply(lambda x: len(x.split()) if x else 0)
    
    # Filter users who follow at least some topics to avoid noise
    active_users = df_user[df_user['num_followed_topics_calc'] > 5].copy()
    print(f"Active users (following > 5 topics): {len(active_users)}")
    
    # 2. Load Interactions (Concentration)
    # Load a sample of impressions to save memory, but enough to get user history
    # For accurate HHI, we need full history per user. 
    # Let's try loading a larger chunk or full data if possible. 
    # Given 2.6GB, full load is fine on this machine usually.
    df_imp = loader.load_impressions()
    
    # Filter for clicks only (Interactions)
    df_clicks = df_imp[df_imp['click_time'].notna()].copy()
    print(f"Total clicks: {len(df_clicks)}")
    
    # Keep only clicks from our active users
    df_clicks = df_clicks[df_clicks['user_id'].isin(active_users['user_id'])]
    
    # 3. Load Answer Topics
    df_ans = loader.load_answers()
    # Map answer_id to topic_ids
    ans_topic_map = df_ans.set_index('answer_id')['topic_ids'].to_dict()
    
    # 4. Calculate Concentration per User
    # This step can be slow. We need to:
    #   a. Get all topics clicked by a user
    #   b. Calculate distribution
    #   c. Calculate HHI
    
    user_concentration = []
    
    # Group by user
    grouped = df_clicks.groupby('user_id')
    
    print("Calculating concentration metrics for users (this may take a while)...")
    count = 0
    # Process top N users for visualization if too slow, or optimize
    # Optimization: Explode topics first?
    # Let's do a sample of users for the plot to be fast
    sample_user_ids = np.random.choice(active_users['user_id'].unique(), size=min(1000, len(active_users)), replace=False)
    
    # Filter clicks for sample users
    sample_clicks = df_clicks[df_clicks['user_id'].isin(sample_user_ids)]
    
    # Helper to get topics list from answer_id
    def get_topics(aid):
        t_str = ans_topic_map.get(aid, "")
        return t_str.split() if isinstance(t_str, str) else []

    # Iterate over sample users
    for uid, group in sample_clicks.groupby('user_id'):
        all_topics = []
        for aid in group['answer_id']:
            all_topics.extend(get_topics(aid))
        
        if not all_topics:
            continue
            
        # Calculate distribution
        topic_counts = pd.Series(all_topics).value_counts(normalize=True)
        hhi = calculate_hhi(topic_counts.values)
        entropy = calculate_entropy(topic_counts.values)
        
        user_concentration.append({
            'user_id': uid,
            'hhi': hhi,
            'entropy': entropy,
            'unique_topics_clicked': len(topic_counts)
        })
        
    df_conc = pd.DataFrame(user_concentration)
    
    # Merge with breadth info
    df_final = pd.merge(df_conc, active_users[['user_id', 'num_followed_topics_calc']], on='user_id')
    
    # 5. Plotting
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Scatter plot
    sns.scatterplot(data=df_final, x='num_followed_topics_calc', y='hhi', 
                    alpha=0.6, edgecolor=None, color='#d62728', ax=ax)
    
    # Fit a regression line
    sns.regplot(data=df_final, x='num_followed_topics_calc', y='hhi', 
                scatter=False, color='black', ax=ax, line_kws={'linestyle': '--'})
    
    ax.set_title('反直觉事实验证：关注广度 vs. 交互集中度\n(Stylized Fact: Breadth vs. Concentration)', fontsize=14)
    ax.set_xlabel('关注话题数量 (Followed Topics Breadth)', fontsize=12)
    ax.set_ylabel('交互内容集中度 (HHI Index)', fontsize=12)
    
    # Add correlation text
    corr = df_final['num_followed_topics_calc'].corr(df_final['hhi'])
    ax.text(0.05, 0.95, f'Correlation: {corr:.3f}', transform=ax.transAxes, 
            fontsize=12, bbox=dict(facecolor='white', alpha=0.8))
            
    save_figure(fig, '5_stylized_fact_breadth_vs_hhi.png')
    plt.close(fig)
    print("Verification complete.")

if __name__ == "__main__":
    setup_plotting_style()
    verify_stylized_fact_breadth_vs_polarization()
