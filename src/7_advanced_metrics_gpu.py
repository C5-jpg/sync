import pandas as pd
import numpy as np
import torch
import os
from tqdm import tqdm
from collections import defaultdict
import gc
import scipy.sparse as sp
from concurrent.futures import ThreadPoolExecutor

# --- Configuration ---
DATA_DIR = 'data'
OUTPUT_FILE = os.path.join(DATA_DIR, 'processed', 'user_advanced_features.csv')
CHUNK_SIZE = 5000000
MIN_FOLLOWED_TOPICS = 5
BATCH_SIZE = 4096  # Can increase batch size now due to O(L) optimization

def get_device_list():
    count = torch.cuda.device_count()
    if count == 0: return ['cpu']
    return [f'cuda:{i}' for i in range(count)]

DEVICES = get_device_list()
print(f"Using Devices: {DEVICES}")

def load_and_embed_topics():
    print(">>> [Step 1] Loading Token Embeddings...")
    token_map = {}
    try:
        df_tok = pd.read_csv(os.path.join(DATA_DIR, 'info_token.csv'), header=None, skiprows=1, sep=',')
        for val in df_tok.values:
            try:
                tid = int(val[0])
                vec = np.fromstring(val[1], sep=' ')
                if len(vec) == 64:
                    token_map[tid] = vec
            except: pass
    except: pass

    print(">>> [Step 2] Aggregating Answer -> Topic Embeddings...")
    topic_sums = defaultdict(lambda: np.zeros(64))
    topic_counts = defaultdict(int)
    answer_topic_map = {}
    
    df_ans = pd.read_csv(os.path.join(DATA_DIR, 'info_answer.csv'))
    for _, row in tqdm(df_ans.iterrows(), total=len(df_ans), desc="Parsing Answers"):
        aid = row['answer_id']
        t_str = row['topic_ids']
        tok_str = row['token_ids']
        if pd.isna(t_str): continue
        topics = str(t_str).split()
        answer_topic_map[aid] = topics
        if pd.isna(tok_str): continue
        tokens = [int(x) for x in str(tok_str).split() if x.isdigit()]
        valid_vecs = [token_map[t] for t in tokens if t in token_map]
        if not valid_vecs: continue
        ans_vec = np.sum(valid_vecs, axis=0) / len(valid_vecs)
        for t in topics:
            topic_sums[t] += ans_vec
            topic_counts[t] += 1
            
    del token_map
    gc.collect()
    
    print(">>> [Step 3] Finalizing Topic Matrix...")
    all_topics = sorted(topic_sums.keys())
    topic_to_idx = {t: i for i, t in enumerate(all_topics)}
    emb_matrix = np.zeros((len(all_topics), 64), dtype=np.float32)
    for t, vec_sum in topic_sums.items():
        cnt = topic_counts[t]
        if cnt > 0:
            emb_matrix[topic_to_idx[t]] = vec_sum / cnt
            
    # Pre-normalize embeddings for Cosine Similarity optimization
    # If normalized, Dot Product = Cosine Similarity
    emb_tensor = torch.tensor(emb_matrix, dtype=torch.float32)
    emb_tensor = torch.nn.functional.normalize(emb_tensor, p=2, dim=1)
            
    return emb_tensor, topic_to_idx, answer_topic_map

def build_interaction_sparse_matrix(user_to_idx, topic_to_idx, answer_topic_map):
    print(">>> [Step 4] Building Sparse Interaction Matrices...")
    rows_exp, cols_exp, data_exp = [], [], []
    rows_clk, cols_clk, data_clk = [], [], []
    
    print("    Optimizing Answer Map...")
    optimized_ans_map = {}
    for aid, t_list in answer_topic_map.items():
        indices = [topic_to_idx[t] for t in t_list if t in topic_to_idx]
        if indices: optimized_ans_map[aid] = indices
    del answer_topic_map
    gc.collect()
    
    chunk_iter = pd.read_csv(os.path.join(DATA_DIR, 'inter_impression.csv'), 
                             chunksize=CHUNK_SIZE, usecols=['user_id', 'answer_id', 'click_time'])
    
    for chunk in tqdm(chunk_iter, desc="Scanning Impressions"):
        chunk = chunk[chunk['user_id'].isin(user_to_idx)]
        if chunk.empty: continue
        uids = chunk['user_id'].values
        aids = chunk['answer_id'].values
        clks = (chunk['click_time'] > 0).values
        
        for i in range(len(uids)):
            if aids[i] not in optimized_ans_map: continue
            u_idx = user_to_idx[uids[i]]
            t_indices = optimized_ans_map[aids[i]]
            
            # Efficient list extension
            count = len(t_indices)
            rows_exp.extend([u_idx] * count)
            cols_exp.extend(t_indices)
            data_exp.extend([1] * count)
            
            if clks[i]:
                rows_clk.extend([u_idx] * count)
                cols_clk.extend(t_indices)
                data_clk.extend([1] * count)
                
    n_users = len(user_to_idx)
    n_topics = len(topic_to_idx)
    exposure_csr = sp.coo_matrix((data_exp, (rows_exp, cols_exp)), shape=(n_users, n_topics)).tocsr()
    click_csr = sp.coo_matrix((data_clk, (rows_clk, cols_clk)), shape=(n_users, n_topics)).tocsr()
    click_csr.data = (click_csr.data > 0).astype(int)
    return exposure_csr, click_csr

def calculate_metrics_optimized(batch_data, device, topic_emb, n_all_topics):
    """
    O(L) Complexity Implementation of Span and KL.
    No large matrices.
    """
    followed_inds = batch_data['followed_indices'].to(device) # (B, L)
    lengths = batch_data['lengths'].to(device) # (B,)
    q_matrix = batch_data['q_matrix'].to(device) # (B, N_Topics)
    
    # --- 1. Optimized Span (Centroid Method) ---
    # Avg Dist = 1 - Avg Sim
    # Avg Sim (off-diagonal) = (||Sum V||^2 - L) / (L * (L-1))
    
    # Gather vectors: (B, L, 64)
    vecs = topic_emb.to(device)[followed_inds]
    
    # Mask padding (Zero out padded vectors)
    mask = (torch.arange(vecs.size(1), device=device)[None, :] < lengths[:, None]).float().unsqueeze(2)
    vecs = vecs * mask
    
    # Sum vectors: (B, 64)
    sum_vec = vecs.sum(dim=1)
    # Norm Squared: (B,)
    norm_sq = (sum_vec ** 2).sum(dim=1)
    
    L_float = lengths.float()
    numerator = norm_sq - L_float
    denominator = L_float * (L_float - 1)
    
    # Avoid division by zero for L < 2
    valid_span = L_float > 1
    span_scores = torch.zeros_like(L_float)
    # Span = 1 - Sim
    span_scores[valid_span] = 1.0 - (numerator[valid_span] / denominator[valid_span])
    
    # --- 2. KL Divergence ---
    # KL = -log(L) - (1/L) * Sum(log(Q_smooth))
    
    q_gathered = torch.gather(q_matrix, 1, followed_inds)
    
    alpha = 1e-3
    K = n_all_topics
    q_totals = q_matrix.sum(dim=1, keepdim=True)
    prob_q_gathered = (q_gathered + alpha) / (q_totals + alpha * K)
    
    log_q = torch.log(prob_q_gathered) # (B, L)
    mask_1d = mask.squeeze(2)
    
    # Sum log(Q) over followed topics
    sum_log_q = (log_q * mask_1d).sum(dim=1)
    
    kl_scores = -torch.log(L_float.clamp(min=1)) - (sum_log_q / L_float.clamp(min=1))
    kl_scores[lengths == 0] = 0
    
    return span_scores.cpu(), kl_scores.cpu()

def main():
    # 1. Load Data
    topic_emb, topic_to_idx, answer_topic_map = load_and_embed_topics()
    if topic_emb is None: return
    n_topics = len(topic_to_idx)
    
    # 2. Filter Users
    users_df = pd.read_csv(os.path.join(DATA_DIR, 'info_user.csv'))
    valid_users = []
    print("Filtering Users...")
    for tup in users_df.itertuples():
        if pd.isna(tup.followed_topic_ids): continue
        topics = str(tup.followed_topic_ids).split()
        # Pre-filter valid topics
        valid_t = [t for t in topics if t in topic_to_idx]
        if len(valid_t) >= MIN_FOLLOWED_TOPICS:
            valid_users.append({'user_id': tup.user_id, 'followed_raw': valid_t})
    
    users_df = pd.DataFrame(valid_users)
    # SORT by length for efficient batching (Dynamic Batching)
    users_df['len'] = users_df['followed_raw'].apply(len)
    users_df = users_df.sort_values('len', ascending=False).reset_index(drop=True)
    
    user_to_idx = {uid: i for i, uid in enumerate(users_df['user_id'])}
    print(f"Valid Users: {len(users_df)}")
    
    # 3. Build Sparse Interaction Matrix
    exposure_csr, click_csr = build_interaction_sparse_matrix(user_to_idx, topic_to_idx, answer_topic_map)
    
    # 4. Processing Loop
    print(">>> [Step 6] Computing Metrics on Dual GPUs...")
    user_indices = np.arange(len(users_df))
    # Simple even split is fine now because we sorted by length (Load Balancing might be slightly off but acceptable)
    # To balance load better with sorted data: Interleave indices?
    # No, contiguous chunks are better for memory access locality.
    # Let's just split. GPU 0 gets heavy users, GPU 1 gets light users? 
    # That's bad for time balance. 
    # Better: Shuffle indices? Or simple stride.
    # Strided split: 0, 2, 4... to GPU 0; 1, 3, 5... to GPU 1.
    chunks = [user_indices[i::len(DEVICES)] for i in range(len(DEVICES))]
    
    results = []
    
    def process_chunk(chunk_indices, device_id):
        device = DEVICES[device_id]
        local_res = []
        
        for i in tqdm(range(0, len(chunk_indices), BATCH_SIZE), desc=f"GPU {device_id}", position=device_id):
            batch_idx = chunk_indices[i : i + BATCH_SIZE]
            
            # Prepare Batch
            batch_followed = [users_df.iloc[u]['followed_raw'] for u in batch_idx]
            lengths = [len(x) for x in batch_followed]
            max_len = max(lengths)
            
            padded = np.zeros((len(batch_idx), max_len), dtype=np.int64)
            for k, f_list in enumerate(batch_followed):
                f_inds = [topic_to_idx[t] for t in f_list]
                padded[k, :len(f_inds)] = f_inds
            
            batch_exposure = exposure_csr[batch_idx].toarray()
            
            # Active Ratio (CPU)
            batch_clicks = click_csr[batch_idx].toarray()
            active_ratios = []
            for k in range(len(batch_idx)):
                f_inds = padded[k, :lengths[k]]
                if len(f_inds) == 0:
                    active_ratios.append(0)
                    continue
                hits = batch_clicks[k, f_inds].sum()
                active_ratios.append(hits / len(f_inds))
            
            # GPU Metrics
            batch_tensor = {
                'followed_indices': torch.tensor(padded, dtype=torch.long),
                'lengths': torch.tensor(lengths, dtype=torch.long),
                'q_matrix': torch.tensor(batch_exposure, dtype=torch.float32)
            }
            
            span, kl = calculate_metrics_optimized(batch_tensor, device, topic_emb, n_topics)
            
            uids = users_df.iloc[batch_idx]['user_id'].values
            for k in range(len(uids)):
                local_res.append({
                    'user_id': uids[k],
                    'topic_span': span[k].item(),
                    'kl_divergence': kl[k].item(),
                    'active_ratio': active_ratios[k]
                })
        return local_res

    with ThreadPoolExecutor(max_workers=len(DEVICES)) as executor:
        futures = []
        for i, dev_chunk in enumerate(chunks):
            futures.append(executor.submit(process_chunk, dev_chunk, i))
        for f in futures:
            results.extend(f.result())
            
    pd.DataFrame(results).to_csv(OUTPUT_FILE, index=False)
    print("Done.")

if __name__ == "__main__":
    main()
