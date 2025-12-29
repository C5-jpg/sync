import pandas as pd
import numpy as np
import torch
import os
from tqdm import tqdm
from collections import defaultdict
import gc

# --- Configuration ---
DATA_DIR = 'data'
OUTPUT_FILE = os.path.join(DATA_DIR, 'processed', 'user_advanced_features.csv')
CHUNK_SIZE = 100000
TOP_K_TOPICS = 5000  # Only compute embeddings for top K popular topics
MIN_FOLLOWED_TOPICS = 5 # Filter users with too few followed topics
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'

print(f"Using device: {DEVICE}")

def load_token_embeddings():
    """Load pre-trained token embeddings into a dictionary."""
    print("Loading token embeddings...")
    token_emb = {}
    # info_token.csv format: token_id, vec_str
    # We need to handle potential format issues
    try:
        # Assuming space separated vector string in the second column
        # Reading line by line might be safer if csv structure is complex
        # But let's try pandas first with appropriate handling
        df = pd.read_csv(os.path.join(DATA_DIR, 'info_token.csv'), header=None, skiprows=1) 
        # Check columns. If only 2 columns, it matches description.
        # Description says: 0: token ID, 1: word vector (separated by spaces)
        
        for _, row in tqdm(df.iterrows(), total=len(df), desc="Parsing Tokens"):
            tid = row[0]
            vec_str = row[1]
            if pd.isna(vec_str): continue
            vec = np.fromstring(vec_str, sep=' ')
            if len(vec) == 64:
                token_emb[tid] = vec
    except Exception as e:
        print(f"Error loading tokens: {e}")
        # Fallback or specific handling if needed
    
    print(f"Loaded {len(token_emb)} token embeddings.")
    return token_emb

def compute_topic_embeddings(token_emb):
    """
    Compute topic embeddings by averaging token embeddings of answers belonging to the topic.
    Optimized: 
    1. Identify Top K Topics first (by occurrence in answers).
    2. Aggregate tokens for these topics.
    3. Mean Pool.
    """
    print("Loading answer info to build Topic-Token mapping...")
    # We need answer -> tokens AND answer -> topics
    # info_answer.csv: 16: tokens, 17: topics
    
    # Use chunking to avoid OOM if info_answer is huge (917MB is manageable but safer)
    topic_token_sums = defaultdict(lambda: np.zeros(64))
    topic_token_counts = defaultdict(int)
    topic_frequency = defaultdict(int)
    
    chunk_iter = pd.read_csv(os.path.join(DATA_DIR, 'info_answer.csv'), chunksize=50000, 
                             usecols=['token_ids', 'topic_ids'])
    
    for chunk in tqdm(chunk_iter, desc="Scanning Answers"):
        for _, row in chunk.iterrows():
            if pd.isna(row['topic_ids']) or pd.isna(row['token_ids']):
                continue
                
            t_ids = str(row['topic_ids']).split()
            tok_ids = str(row['token_ids']).split()
            
            # Update topic frequency
            for tid in t_ids:
                topic_frequency[tid] += 1
                
            # We need to aggregate tokens for each topic.
            # To save time, we only sum up vectors now.
            # First, get the mean vector for THIS answer
            # (Wait, description says Topic Vector = Mean of Tokens in that Topic. 
            #  So we should sum all tokens in all answers for that topic, then divide by total count.)
            
            # Optimization: Convert tokens to indices, look up vectors
            # This inner loop is heavy. 
            # Vectorized approach for the answer's tokens:
            valid_vecs = []
            for tok in tok_ids:
                if tok in token_emb: # token_emb keys might be strings or ints, check consistent types
                    # Check type in token_emb
                    # Let's assume token_emb keys are whatever read_csv inferred (likely strings if ID contains chars, or ints)
                    # Let's cast to string to be safe if keys are mixed
                    # Actually, let's just try direct access.
                    # Based on sample: token IDs look like numbers.
                    try:
                        valid_vecs.append(token_emb[int(tok)])
                    except:
                        pass
            
            if not valid_vecs:
                continue
                
            ans_vec_sum = np.sum(valid_vecs, axis=0)
            ans_token_count = len(valid_vecs)
            
            for tid in t_ids:
                topic_token_sums[tid] += ans_vec_sum
                topic_token_counts[tid] += ans_token_count

    # Filter Top K Topics
    sorted_topics = sorted(topic_frequency.items(), key=lambda x: x[1], reverse=True)
    top_topics = [t for t, _ in sorted_topics[:TOP_K_TOPICS]]
    print(f"Identified Top {len(top_topics)} topics.")
    
    # Compute Final Embeddings
    topic_embeddings = {}
    for tid in top_topics:
        count = topic_token_counts[tid]
        if count > 0:
            topic_embeddings[tid] = topic_token_sums[tid] / count
            
    return topic_embeddings

def compute_distance_matrix(topic_embeddings):
    """
    Compute pairwise cosine distance matrix for topics on GPU.
    Returns: DataFrame (index=topic_id, columns=topic_id, values=distance)
    """
    print("Computing Topic Distance Matrix on GPU...")
    topics = list(topic_embeddings.keys())
    # Stack vectors
    vecs = np.array([topic_embeddings[t] for t in topics])
    
    # To Tensor
    # Ensure 2D tensor (N, D) even if empty or single
    if len(vecs) == 0:
        return pd.DataFrame(index=topics, columns=topics)
    
    tensor = torch.tensor(vecs, dtype=torch.float32).to(DEVICE)
    if tensor.ndim == 1:
        tensor = tensor.unsqueeze(0)
    
    # Normalize for Cosine Similarity (A . B / |A||B|)
    # If we normalize rows first, Cosine Sim is just dot product.
    tensor = torch.nn.functional.normalize(tensor, p=2, dim=1)
    
    # Cosine Similarity Matrix: N x N
    # sim_matrix = mm(tensor, tensor.t())
    sim_matrix = torch.mm(tensor, tensor.t())
    
    # Cosine Distance = 1 - Cosine Similarity
    dist_matrix = 1.0 - sim_matrix
    
    # Move back to CPU
    dist_matrix_np = dist_matrix.cpu().numpy()
    
    # Create DataFrame for easy lookup
    # Only need this for looking up pairs. 
    # Storing N x N matrix for 5000 topics: 5000^2 * 4 bytes = 100MB. Fine.
    dist_df = pd.DataFrame(dist_matrix_np, index=topics, columns=topics)
    
    # Cleanup GPU
    del tensor, sim_matrix, dist_matrix
    torch.cuda.empty_cache()
    
    return dist_df

def process_impressions(valid_users_set):
    """
    Stream process inter_impression.csv to count Recommendations (Q) and Clicks.
    Returns:
        user_rec_counts: dict {user_id: {topic_id: count}}
        user_clicked_topics: dict {user_id: set(topic_ids)}
    """
    print("Processing Impressions (Streaming)...")
    
    # We need mapping from answer_id -> topic_ids to process impressions
    # Load this into memory (it's needed for every impression)
    print("Loading Answer->Topic Map...")
    ans_topic_map = {}
    df_ans = pd.read_csv(os.path.join(DATA_DIR, 'info_answer.csv'), usecols=['answer_id', 'topic_ids'])
    for _, row in df_ans.iterrows():
        if pd.notna(row['topic_ids']):
            ans_topic_map[row['answer_id']] = str(row['topic_ids']).split()
            
    user_rec_counts = defaultdict(lambda: defaultdict(int))
    user_clicked_topics = defaultdict(set)
    
    # Chunked Read
    chunk_iter = pd.read_csv(os.path.join(DATA_DIR, 'inter_impression.csv'), chunksize=CHUNK_SIZE)
    
    for chunk in tqdm(chunk_iter, desc="Reading Impressions"):
        # Filter valid users
        chunk = chunk[chunk['user_id'].isin(valid_users_set)]
        if chunk.empty: continue
        
        for _, row in chunk.iterrows():
            uid = row['user_id']
            aid = row['answer_id']
            is_click = row['click_time'] > 0
            
            if aid not in ans_topic_map: continue
            
            topics = ans_topic_map[aid]
            
            # Update Rec Counts (Q)
            for t in topics:
                user_rec_counts[uid][t] += 1
                
            # Update Clicked Topics
            if is_click:
                user_clicked_topics[uid].update(topics)
                
    return user_rec_counts, user_clicked_topics

def calculate_metrics(users_df, dist_matrix, user_rec_counts, user_clicked_topics):
    """
    Calculate final metrics: Span, KL, Active Ratio.
    """
    print("Calculating Final Metrics...")
    
    results = []
    
    # Pre-calculate global topic probability for smoothing (optional, or just uniform)
    # Let's use uniform smoothing for simplicity + robustness
    
    # Valid topics in distance matrix (Top K)
    valid_topics_set = set(dist_matrix.index)
    
    for _, row in tqdm(users_df.iterrows(), total=len(users_df), desc="User Metrics"):
        uid = row['user_id']
        followed_str = row['followed_topic_ids']
        
        if pd.isna(followed_str): continue
        followed_topics = str(followed_str).split()
        
        # 1. Active Ratio
        # (Clicked & Followed) / Followed
        clicked_set = user_clicked_topics.get(uid, set())
        followed_set = set(followed_topics)
        
        if len(followed_set) == 0:
            active_ratio = 0.0
        else:
            active_intersection = followed_set.intersection(clicked_set)
            active_ratio = len(active_intersection) / len(followed_set)
            
        # 2. Topic Span
        # Average distance between followed topics (only those in Top K)
        valid_followed = [t for t in followed_topics if t in valid_topics_set]
        span_score = 0.0
        
        if len(valid_followed) > 1:
            # Vectorized lookup from DataFrame
            # subset = dist_matrix.loc[valid_followed, valid_followed]
            # span_score = subset.values.sum() / (len(valid_followed) * (len(valid_followed) - 1))
            
            # Optimization: The above is slow inside a loop.
            # But for 5000 users it's fine. For 800k users, it's slow.
            # Let's just do it. If slow, we optimize.
            # Actually, sum of upper triangle is faster.
            dists = []
            for i in range(len(valid_followed)):
                for j in range(i+1, len(valid_followed)):
                    dists.append(dist_matrix.at[valid_followed[i], valid_followed[j]])
            if dists:
                span_score = np.mean(dists)
        
        # 3. KL Divergence
        # P = Followed Distribution (Uniform over followed topics? Or weighted?)
        # Assumption: User interest is uniformly distributed over followed topics (Simplest proxy)
        # Q = Recommended Distribution (From user_rec_counts)
        
        # Define Universe of Topics for this user: Union of Followed and Recommended
        rec_dict = user_rec_counts.get(uid, {})
        rec_topics = set(rec_dict.keys())
        
        union_topics = followed_set.union(rec_topics)
        if not union_topics:
            kl_div = 0.0 # No data
        else:
            # Construct P and Q vectors
            # Smoothing alpha
            alpha = 1e-5
            
            p_vals = []
            q_vals = []
            
            # Total counts for normalization
            total_rec = sum(rec_dict.values())
            n_followed = len(followed_set)
            n_union = len(union_topics)
            
            for t in union_topics:
                # P(t)
                if t in followed_set:
                    p_raw = 1.0 / n_followed
                else:
                    p_raw = 0.0
                
                # Q(t)
                q_raw = rec_dict.get(t, 0)
                if total_rec > 0:
                    q_raw = q_raw / total_rec
                else:
                    q_raw = 0.0
                
                # Laplace Smoothing applied to probability? 
                # Better: Add alpha to counts before normalizing.
                # But P is already probability.
                # Let's simple smooth: P_smooth = (P + alpha) / (1 + alpha*N)
                
                p_smooth = (p_raw + alpha) / (1 + alpha * n_union)
                q_smooth = (q_raw + alpha) / (1 + alpha * n_union)
                
                p_vals.append(p_smooth)
                q_vals.append(q_smooth)
            
            # Calculate KL(P || Q) = sum P * log(P/Q)
            p_vec = np.array(p_vals)
            q_vec = np.array(q_vals)
            
            kl_div = np.sum(p_vec * np.log(p_vec / q_vec))
            
        results.append({
            'user_id': uid,
            'topic_span': span_score,
            'kl_divergence': kl_div,
            'active_ratio': active_ratio,
            'num_followed': len(followed_set)
        })
        
    return pd.DataFrame(results)

def main():
    # 1. Load User Info & Filter
    print("Loading Users...")
    users = pd.read_csv(os.path.join(DATA_DIR, 'info_user.csv'))
    
    # Filter users with < MIN_FOLLOWED_TOPICS
    # Need to parse first
    valid_users = []
    print("Filtering Users...")
    for _, row in tqdm(users.iterrows(), total=len(users)):
        if pd.isna(row['followed_topic_ids']): continue
        topics = str(row['followed_topic_ids']).split()
        if len(topics) >= MIN_FOLLOWED_TOPICS:
            valid_users.append(row)
            
    users_df = pd.DataFrame(valid_users)
    valid_users_set = set(users_df['user_id'].values)
    print(f"Valid Users: {len(users_df)}")
    
    # 2. Path A: Topic Embeddings & Distance
    token_emb = load_token_embeddings()
    topic_embeddings = compute_topic_embeddings(token_emb)
    dist_matrix = compute_distance_matrix(topic_embeddings)
    
    # Clear memory
    del token_emb
    gc.collect()
    
    # 3. Path B & C: Process Impressions
    user_rec_counts, user_clicked_topics = process_impressions(valid_users_set)
    
    # 4. Calculate Metrics
    final_df = calculate_metrics(users_df, dist_matrix, user_rec_counts, user_clicked_topics)
    
    # 5. Save
    print(f"Saving results to {OUTPUT_FILE}...")
    final_df.to_csv(OUTPUT_FILE, index=False)
    print("Done!")

if __name__ == "__main__":
    main()
