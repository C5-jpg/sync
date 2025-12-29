#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
步骤1：计算每个作者的CTR（点击率）
从inter_impression数据计算每个作者的曝光量和点击量
支持后台运行和进度可视化
"""

import pandas as pd
import numpy as np
from tqdm import tqdm
import os
import sys
import warnings
import time
warnings.filterwarnings('ignore')

# 设置GPU使用（如果需要）
os.environ['CUDA_VISIBLE_DEVICES'] = '1'

def calculate_ctr():
    """计算每个作者的CTR"""
    
    print("=" * 60)
    print("步骤1：计算每个作者的CTR（点击率）")
    print("=" * 60)
    
    # 1. 读取answer → author映射
    print("\n[1/5] 读取answer数据...")
    answer_df = pd.read_csv('../data/info_answer.csv', 
                             usecols=['answer_id', 'author_id'])
    print(f"    ✓ 读取了 {len(answer_df):,} 个回答")
    
    # 创建answer_id到author_id的映射字典
    answer_to_author = dict(zip(answer_df['answer_id'], 
                                 answer_df['author_id']))
    print(f"    ✓ 创建了映射字典")
    
    # 2. 读取impression数据并计算CTR（分块处理）
    print("\n[2/5] 处理impression数据...")
    chunksize = 5_000_000  # 每次处理500万条
    total_rows = 0
    
    # 用于统计每个author的曝光和点击
    author_stats = {}
    
    # 读取impression文件（先查看总行数）
    print("    正在计算总行数...")
    with open('../data/inter_impression.csv', 'r') as f:
        total_lines = sum(1 for _ in f) - 1  # 减去表头
    print(f"    总行数: {total_lines:,}")
    
    # 分块读取
    print("\n    开始分块处理...")
    start_time = time.time()
    
    chunks = pd.read_csv('../data/inter_impression.csv', 
                         chunksize=chunksize)
    
    for i, chunk in enumerate(chunks):
        # 关联author_id
        chunk['author_id'] = chunk['answer_id'].map(answer_to_author)
        
        # 过滤掉没有匹配到author的记录
        chunk = chunk[chunk['author_id'].notna()]
        chunk['author_id'] = chunk['author_id'].astype(int)
        
        # 判断是否点击（click_time不为0就是点击）
        chunk['clicked'] = (chunk['click_time'] != 0).astype(int)
        
        # 统计每个author的曝光和点击
        exposures = chunk.groupby('author_id').size()
        clicks = chunk.groupby('author_id')['clicked'].sum()
        
        # 合并到统计字典
        for author_id in exposures.index:
            if author_id not in author_stats:
                author_stats[author_id] = {'impressions': 0, 'clicks': 0}
            author_stats[author_id]['impressions'] += exposures[author_id]
        
        for author_id in clicks.index:
            if author_id not in author_stats:
                author_stats[author_id] = {'impressions': 0, 'clicks': 0}
            author_stats[author_id]['clicks'] += clicks[author_id]
        
        total_rows += len(chunk)
        
        # 显示进度（每个chunk）
        elapsed = time.time() - start_time
        progress = (i + 1) / (total_lines // chunksize + 1) * 100
        remaining = (elapsed / (i + 1)) * (total_lines // chunksize - i) if i > 0 else 0
        
        print(f"    [{i+1:2d}/~20] 已处理: {total_rows:10,} 行 | "
              f"{len(author_stats):6,} 个作者 | "
              f"进度: {progress:5.1f}% | "
              f"已用: {elapsed/60:5.1f}分钟 | "
              f"预计剩余: {remaining/60:5.1f}分钟")
    
    print(f"\n    ✓ 处理完成，共处理 {total_rows:,} 行")
    print(f"    ✓ 统计了 {len(author_stats):,} 个作者的流量数据")
    
    # 3. 转换为DataFrame并计算CTR
    print("\n[3/5] 计算CTR...")
    df_ctr = pd.DataFrame.from_dict(author_stats, orient='index')
    df_ctr.index.name = 'author_id'
    df_ctr = df_ctr.reset_index()
    
    # 计算CTR
    df_ctr['CTR'] = df_ctr['clicks'] / df_ctr['impressions']
    
    print(f"    ✓ CTR统计:")
    print(f"      - 平均CTR: {df_ctr['CTR'].mean():.6f}")
    print(f"      - 中位数CTR: {df_ctr['CTR'].median():.6f}")
    print(f"      - 最小CTR: {df_ctr['CTR'].min():.6f}")
    print(f"      - 最大CTR: {df_ctr['CTR'].max():.6f}")
    
    # 4. 关联粉丝数
    print("\n[4/5] 关联粉丝数...")
    authors_df = pd.read_csv('../data/info_author.csv',
                              usecols=['author_id', 'num_followers'])
    
    # 重命名字段
    authors_df = authors_df.rename(columns={'num_followers': 'followers'})
    
    df_traffic = df_ctr.merge(authors_df, on='author_id', how='left')
    
    # 过滤掉没有粉丝数据的作者
    df_traffic = df_traffic[df_traffic['followers'].notna()]
    
    # 计算对数粉丝数
    df_traffic['log_followers'] = np.log1p(df_traffic['followers'])
    
    print(f"    ✓ 最终数据: {len(df_traffic):,} 个作者")
    
    # 5. 保存结果
    print("\n[5/5] 保存结果...")
    df_traffic.to_csv('output/results/author_traffic.csv', 
                       index=False)
    df_traffic.to_parquet('output/results/author_traffic.parquet',
                          index=False)
    
    print(f"    ✓ 保存到 output/results/author_traffic.csv")
    print(f"    ✓ 保存到 output/results/author_traffic.parquet")
    
    # 6. 输出数据统计
    print("\n" + "=" * 60)
    print("数据统计摘要")
    print("=" * 60)
    print(f"\n总作者数: {len(df_traffic):,}")
    print(f"粉丝数范围: {df_traffic['followers'].min():,} - {df_traffic['followers'].max():,}")
    print(f"平均粉丝数: {df_traffic['followers'].mean():,.0f}")
    print(f"中位数粉丝数: {df_traffic['followers'].median():,.0f}")
    
    print(f"\nCTR统计:")
    print(f"  平均CTR: {df_traffic['CTR'].mean():.6f}")
    print(f"  中位数CTR: {df_traffic['CTR'].median():.6f}")
    print(f"  CTR标准差: {df_traffic['CTR'].std():.6f}")
    
    # 门槛附近的样本统计
    print(f"\n门槛附近样本数:")
    near_1k = len(df_traffic[(df_traffic['followers'] >= 500) & 
                              (df_traffic['followers'] <= 1500)])
    near_10k = len(df_traffic[(df_traffic['followers'] >= 5000) & 
                               (df_traffic['followers'] <= 15000)])
    print(f"  千粉门槛 (500-1500): {near_1k:,} 个作者")
    print(f"  万粉门槛 (5K-15K):  {near_10k:,} 个作者")
    
    print("\n" + "=" * 60)
    print("步骤1完成！CTR计算成功")
    print("=" * 60)
    
    return df_traffic

if __name__ == '__main__':
    try:
        df_traffic = calculate_ctr()
        sys.exit(0)
    except Exception as e:
        print(f"\n错误: {str(e)}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
