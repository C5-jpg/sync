#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
步骤7：分析"赞转评"指标在门槛处的效应
解决学长质疑：用户点击后才能看到粉丝数，所以CTR可能不合适
改用点赞、评论、收藏等深度互动指标
"""

import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

def calculate_engagement_metrics(impression_file, answer_file, author_file):
    """
    计算每个作者的深度互动指标
    
    返回:
    - impressions: 曝光量
    - clicks: 点击量
    - likes: 点赞数
    - comments: 评论数
    - collections: 收藏数
    - thanks: 感谢数
    - CTR: 点击率
    - like_rate: 点赞率
    - comment_rate: 评论率
    - collection_rate: 收藏率
    - total_engagement_rate: 综合互动率
    """
    print("读取数据...")
    
    # 读取impression数据
    imp_df = pd.read_csv(impression_file)
    print(f"  曝光记录: {len(imp_df):,}")
    
    # 读取answer数据
    ans_df = pd.read_csv(answer_file)
    print(f"  回答记录: {len(ans_df):,}")
    
    # 读取author数据
    auth_df = pd.read_csv(author_file)
    print(f"  作者记录: {len(auth_df):,}")
    
    # 1. 计算每个回答的曝光和点击
    imp_stats = imp_df.groupby('answer_id').agg({
        'impressions': 'count',
        'clicks': lambda x: (x['click_time'] != 0).sum()
    }).reset_index()
    
    print(f"\n曝光统计样本: {len(imp_stats)}")
    print(imp_stats.head(10))
    
    # 2. 关联answer数据
    ans_merged = ans_df[['answer_id', 'author_id', 'num_likes', 'num_comments', 
                       'num_collections', 'num_thanks']].merge(
        imp_stats, on='answer_id', how='left'
    )
    
    print(f"\n关联后的回答: {len(ans_merged)}")
    
    # 3. 填充缺失值（没有曝光记录的回答）
    ans_merged['impressions'] = ans_merged['impressions'].fillna(0)
    ans_merged['clicks'] = ans_merged['clicks'].fillna(0)
    
    # 4. 按作者聚合
    author_stats = ans_merged.groupby('author_id').agg({
        'impressions': 'sum',
        'clicks': 'sum',
        'likes': 'sum',
        'comments': 'sum',
        'collections': 'sum',
        'thanks': 'sum',
        'answer_count': 'count'  # 回答数
    }).reset_index()
    
    print(f"\n有曝光记录的作者: {len(author_stats)}")
    
    # 5. 关联粉丝数
    final_df = author_stats.merge(
        auth_df[['author_id', 'num_followers']], 
        on='author_id', 
        how='left'
    )
    
    # 6. 计算各种指标
    final_df['CTR'] = final_df['clicks'] / final_df['impressions']
    final_df['CTR'] = final_df['CTR'].replace([np.inf, -np.inf], 0)
    
    final_df['like_rate'] = final_df['likes'] / final_df['impressions']
    final_df['like_rate'] = final_df['like_rate'].replace([np.inf, -np.inf], 0)
    
    final_df['comment_rate'] = final_df['comments'] / final_df['impressions']
    final_df['comment_rate'] = final_df['comment_rate'].replace([np.inf, -np.inf], 0)
    
    final_df['collection_rate'] = final_df['collections'] / final_df['impressions']
    final_df['collection_rate'] = final_df['collection_rate'].replace([np.inf, -np.inf], 0)
    
    final_df['total_engagement'] = (final_df['likes'] + final_df['comments'] + 
                                    final_df['collections'] + final_df['thanks'])
    final_df['total_engagement_rate'] = (final_df['total_engagement'] / 
                                           final_df['impressions'])
    final_df['total_engagement_rate'] = final_df['total_engagement_rate'].replace([np.inf, -np.inf], 0)
    
    # 7. 筛选有足够曝光的作者（至少100次曝光）
    final_df = final_df[final_df['impressions'] >= 100].copy()
    
    # 8. 排除极端值（rate=0或rate=1）
    for col in ['CTR', 'like_rate', 'comment_rate', 'collection_rate', 'total_engagement_rate']:
        final_df = final_df[(final_df[col] > 0) & (final_df[col] < 1)].copy()
    
    print(f"\n最终样本数: {len(final_df)}")
    
    return final_df

def run_rdd_analysis(df, threshold, bandwidth, outcome_var):
    """
    在给定门槛处运行RDD分析
    """
    # 筛选门槛附近的样本
    sample = df[(df['num_followers'] >= threshold - bandwidth) & 
                (df['num_followers'] <= threshold + bandwidth)].copy()
    
    if len(sample) == 0:
        return None
    
    # 创建RDD变量
    sample['above_cutoff'] = (sample['num_followers'] > threshold).astype(int)
    sample['followers_centered'] = sample['num_followers'] - threshold
    
    # RDD回归
    formula = f"{outcome_var} ~ above_cutoff + followers_centered"
    model = smf.ols(formula, data=sample).fit(cov_type='HC3')
    
    results = {
        'threshold': threshold,
        'bandwidth': bandwidth,
        'outcome_var': outcome_var,
        'n': len(sample),
        'effect': model.params['above_cutoff'],
        'se': model.bse['above_cutoff'],
        't_stat': model.tvalues['above_cutoff'],
        'p_value': model.pvalues['above_cutoff'],
        'r_squared': model.rsquared
    }
    
    return results

def compare_mechanism(df, threshold, bandwidth):
    """
    对比不同指标的门槛效应，区分机制
    
    分析:
    - CTR（注意力分配）- 点击时可能看不到粉丝数
    - like_rate, comment_rate（深度互动）- 互动时能看到粉丝数
    """
    print(f"\n{'='*60}")
    print(f"门槛: {threshold:,} | 带宽: {bandwidth}")
    print(f"{'='*60}")
    
    metrics = ['CTR', 'like_rate', 'comment_rate', 'total_engagement_rate']
    results = []
    
    for metric in metrics:
        print(f"\n--- {metric} ---")
        result = run_rdd_analysis(df, threshold, bandwidth, metric)
        if result:
            print(f"  效应: {result['effect']:.4f}")
            print(f"  标准误: {result['se']:.4f}")
            print(f"  t统计量: {result['t_stat']:.2f}")
            print(f"  p值: {result['p_value']:.4e}")
            print(f"  R²: {result['r_squared']:.4f}")
            results.append(result)
    
    return pd.DataFrame(results)

def main():
    print("=" * 60)
    print("步骤7：分析'赞转评'指标在门槛处的效应")
    print("=" * 60)
    
    # 数据文件路径
    impression_file = '../data/inter_impression.csv'
    answer_file = '../data/info_answer.csv'
    author_file = '../data/info_author.csv'
    
    # 计算互动指标
    df = calculate_engagement_metrics(impression_file, answer_file, author_file)
    
    print(f"\n数据描述统计:")
    print(f"  粉丝数范围: {df['num_followers'].min():,} - {df['num_followers'].max():,}")
    print(f"  平均曝光量: {df['impressions'].mean():.1f}")
    print(f"  平均CTR: {df['CTR'].mean():.4f}")
    print(f"  平均点赞率: {df['like_rate'].mean():.4f}")
    print(f"  平均评论率: {df['comment_rate'].mean():.4f}")
    print(f"  平均综合互动率: {df['total_engagement_rate'].mean():.4f}")
    
    # 保存完整数据
    df.to_parquet('output/results/author_engagement_metrics.parquet', index=False)
    df.to_csv('output/results/author_engagement_metrics.csv', index=False)
    print("\n数据已保存到 output/results/author_engagement_metrics.csv")
    
    # 在千粉门槛处分析
    print("\n\n" + "=" * 60)
    print("千粉门槛（1,000）分析")
    print("=" * 60)
    results_1k = compare_mechanism(df, 1000, 500)
    results_1k.to_csv('output/results/mechanism7_1k_threshold.csv', index=False)
    
    # 在万粉门槛处分析
    print("\n\n" + "=" * 60)
    print("万粉门槛（10,000）分析")
    print("=" * 60)
    results_10k = compare_mechanism(df, 10000, 5000)
    results_10k.to_csv('output/results/mechanism7_10k_threshold.csv', index=False)
    
    # 生成对比表格
    print("\n\n" + "=" * 60)
    print("机制对比总结")
    print("=" * 60)
    
    # 千粉门槛总结
    print("\n千粉门槛（1,000）：")
    print("-" * 40)
    for _, row in results_1k.iterrows():
        significance = "***" if row['p_value'] < 0.001 else ("**" if row['p_value'] < 0.01 else "*" if row['p_value'] < 0.05 else "")
        print(f"  {row['outcome_var']:>25s}: 效应={row['effect']:>6.2f}, "
              f"t={row['t_stat']:>6.2f}, p={row['p_value']:.4e} {significance}")
    
    # 万粉门槛总结
    print("\n万粉门槛（10,000）：")
    print("-" * 40)
    for _, row in results_10k.iterrows():
        significance = "***" if row['p_value'] < 0.001 else ("**" if row['p_value'] < 0.01 else "*" if row['p_value'] < 0.05 else "")
        print(f"  {row['outcome_var']:>25s}: 效应={row['effect']:>6.2f}, "
              f"t={row['t_stat']:>6.2f}, p={row['p_value']:.4e} {significance}")
    
    # 生成分析报告
    report_lines = []
    report_lines.append("=" * 60)
    report_lines.append("机制7分析报告：CTR vs 赞转评")
    report_lines.append("=" * 60)
    report_lines.append("")
    report_lines.append("1. 研究问题")
    report_lines.append("   学长质疑：用户点击时能否看到粉丝数？")
    report_lines.append("   如果看不到粉丝数 → CTR不能反映符号门槛效应")
    report_lines.append("   如果能看到粉丝数 → CTR可以反映符号门槛效应")
    report_lines.append("")
    report_lines.append("2. 数据处理")
    report_lines.append(f"   计算了5个互动指标：")
    report_lines.append(f"     - CTR（点击率）: {df['CTR'].mean():.4f}")
    report_lines.append(f"     - like_rate（点赞率）: {df['like_rate'].mean():.4f}")
    report_lines.append(f"     - comment_rate（评论率）: {df['comment_rate'].mean():.4f}")
    report_lines.append(f"     - collection_rate（收藏率）: {df['collection_rate'].mean():.4f}")
    report_lines.append(f"     - total_engagement_rate（综合互动率）: {df['total_engagement_rate'].mean():.4f}")
    report_lines.append("")
    report_lines.append("3. 千粉门槛（1,000）结果：")
    report_lines.append("-" * 40)
    for _, row in results_1k.iterrows():
        sig_text = "***" if row['p_value'] < 0.001 else ("**" if row['p_value'] < 0.01 else "*" if row['p_value'] < 0.05 else "不显著")
        report_lines.append(f"   {row['outcome_var']}: 效应={row['effect']:>6.2f}, "
                     f"p={row['p_value']:.4e} ({sig_text})")
    report_lines.append("")
    report_lines.append("4. 万粉门槛（10,000）结果：")
    report_lines.append("-" * 40)
    for _, row in results_10k.iterrows():
        sig_text = "***" if row['p_value'] < 0.001 else ("**" if row['p_value'] < 0.01 else "*" if row['p_value'] < 0.05 else "不显著")
        report_lines.append(f"   {row['outcome_var']}: 效应={row['effect']:>6.2f}, "
                     f"p={row['p_value']:.4e} ({sig_text})")
    report_lines.append("")
    report_lines.append("5. 机制推断：")
    report_lines.append("   场景A（CTR显著，深度互动不显著）:")
    report_lines.append("     → 用户点击时能看到粉丝数，受符号影响")
    report_lines.append("   场景B（CTR不显著，深度互动显著）:")
    report_lines.append("     → 用户点击时看不到粉丝数，但互动时能看到")
    report_lines.append("     → 符号门槛影响深度互动，而非初始点击")
    report_lines.append("")
    report_lines.append("6. 结论建议：")
    report_lines.append("   根据实证结果选择最合适的因变量：")
    report_lines.append("   - 如果深度互动显著 → 使用like_rate/comment_rate")
    report_lines.append("   - 如果CTR显著 → 可以保留CTR作为注意力分配指标")
    report_lines.append("=" * 60)
    
    with open('output/results/mechanism7_report.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print("\n报告已保存到 output/results/mechanism7_report.txt")
    print("\n" + "=" * 60)
    print("分析完成！")
    print("=" * 60)

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
