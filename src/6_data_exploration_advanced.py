import pandas as pd
import numpy as np
import os
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics.pairwise import cosine_similarity
import matplotlib.pyplot as plt
import seaborn as sns

# Set relative paths
DATA_DIR = 'data'
FIGURES_DIR = 'figures'

def load_data():
    print("Loading data...")
    # Load user info (follow data)
    users = pd.read_csv(os.path.join(DATA_DIR, 'info_user.csv'))
    
    # Load answer info (topic mapping)
    answers = pd.read_csv(os.path.join(DATA_DIR, 'info_answer.csv'))
    
    # Load impressions (actual consumption) - sample for speed if needed, but we need coverage
    # Reading a subset of columns to save memory
    impressions = pd.read_csv(os.path.join(DATA_DIR, 'inter_impression.csv'), 
                            usecols=['user_id', 'answer_id', 'click_time'])
    
    return users, answers, impressions

def analyze_active_ratio(users, impressions, answers):
    print("\nAnalyzing Active Ratio (Correction for Survivor Bias)...")
    
    # 1. Map Impressions to Topics
    # We need answer -> topics mapping
    # answers['topic_ids'] is a string "1 2 3". Split it.
    
    # Create a mapping dict: answer_id -> set of topic_ids
    print("Building Answer->Topic mapping...")
    ans_topic_map = {}
    for idx, row in answers.iterrows():
        if pd.notna(row['topic_ids']):
            ans_topic_map[row['answer_id']] = set(row['topic_ids'].split())
            
    # 2. Calculate User's Clicked Topics
    print("Calculating User Clicked Topics...")
    # Filter only clicks
    clicks = impressions[impressions['click_time'] > 0]
    
    user_clicked_topics = {} # user_id -> set of topic_ids
    
    # This might be slow. Optimization: Merge?
    # Let's merge clicks with answers on answer_id
    # But answers dataframe is complex. Let's make a simplified one.
    ans_simple = answers[['answer_id', 'topic_ids']].dropna()
    
    merged_clicks = clicks.merge(ans_simple, on='answer_id', how='left')
    
    # Group by user and aggregate topics
    # This is memory intensive. Let's process iteratively or use a simpler approach for stats.
    # For exploration, let's take top 1000 active users to demonstrate.
    top_users = clicks['user_id'].value_counts().head(1000).index
    subset_clicks = merged_clicks[merged_clicks['user_id'].isin(top_users)]
    
    user_stats = []
    
    print(f"Processing {len(top_users)} active users for demonstration...")
    for uid in top_users:
        u_clicks = subset_clicks[subset_clicks['user_id'] == uid]
        clicked_topics = set()
        for t_str in u_clicks['topic_ids']:
            if isinstance(t_str, str):
                clicked_topics.update(t_str.split())
        
        # Get followed topics
        u_info = users[users['user_id'] == uid]
        if len(u_info) == 0: continue
        
        followed_str = u_info.iloc[0]['followed_topic_ids']
        if pd.isna(followed_str):
            followed_topics = set()
        else:
            followed_topics = set(str(followed_str).split())
            
        n_followed = len(followed_topics)
        n_clicked = len(clicked_topics)
        
        # Intersection
        n_active_followed = len(followed_topics.intersection(clicked_topics))
        
        # Active Ratio: How many of the followed topics did they actually consume?
        # Note: Users might click topics they don't follow (Rec). 
        # But "Survivor Bias" is about "Followed but not Consumed".
        # So Ratio = (Followed & Clicked) / Followed
        
        ratio = n_active_followed / n_followed if n_followed > 0 else 0
        
        user_stats.append({
            'user_id': uid,
            'n_followed': n_followed,
            'n_clicked_total': n_clicked,
            'n_active_followed': n_active_followed,
            'active_ratio': ratio
        })
        
    stats_df = pd.DataFrame(user_stats)
    print("\nActive Ratio Stats (Top 1000 Users):")
    print(stats_df[['n_followed', 'active_ratio']].describe())
    
    return stats_df

def explore_topic_similarity(answers):
    print("\nExploring Topic Co-occurrence for 'Span' Analysis (Path A)...")
    # We don't have semantic names, but we can see if topics cluster.
    # We can build a Topic-Answer matrix.
    
    # Get all unique topics
    # This is a bit heavy for a quick script, let's just count unique topics first
    all_topics = set()
    topic_counts = {}
    
    sample_answers = answers.head(10000) # Sample for speed
    
    for t_str in sample_answers['topic_ids']:
        if pd.notna(t_str):
            topics = t_str.split()
            for t in topics:
                all_topics.add(t)
                topic_counts[t] = topic_counts.get(t, 0) + 1
                
    print(f"Found {len(all_topics)} unique topics in sample of 10k answers.")
    print("Most common topics:", sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:5])
    
    print("Feasibility Check: We can build a Topic-Topic co-occurrence matrix to define 'Distance'.")
    print("Users who follow topics with high co-occurrence -> Low Span (Narrow).")
    print("Users who follow topics with low co-occurrence -> High Span (Broad).")

if __name__ == "__main__":
    users, answers, impressions = load_data()
    explore_topic_similarity(answers)
    stats_df = analyze_active_ratio(users, impressions, answers)
