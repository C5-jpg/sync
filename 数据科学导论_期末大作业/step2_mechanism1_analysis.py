#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
步骤2：机制1分析 - 用户认知 vs 算法调整
通过对比RDD1（粉丝数）和RDD2（CTR）的门槛效应来推断机制
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 设置GPU
import os
os.environ['CUDA_VISIBLE_DEVICES'] = '1'

def run_rdd(data, threshold, bandwidth, outcome_var, log_y=False):
    """运行Sharp RDD回归"""
    
    # 筛选带宽内样本
    sample = data[(data['followers'] >= threshold - bandwidth) & 
                 (data['followers'] <= threshold + bandwidth)].copy()
    
    print(f"    门槛 {threshold:,}，带宽 ±{bandwidth:,}：样本数 {len(sample):,}")
    
    if len(sample) == 0:
        return None
    
    # 生成RDD变量
    sample['above_cutoff'] = (sample['followers'] > threshold).astype(float)
    sample['followers_centered'] = sample['followers'] - threshold
    sample['const'] = 1.0
    
    # 构建回归变量
    X = sample[['const', 'above_cutoff', 'followers_centered']]
    Y = sample[outcome_var]
    
    # 如果需要log变换
    if log_y and outcome_var == 'followers':
        Y = np.log1p(Y)
    elif log_y:
        Y = np.log(Y + 1e-6)
    
    # 运行OLS回归
    model = sm.OLS(Y, X).fit(cov_type='HC3')
    
    return {
        'threshold': threshold,
        'bandwidth': bandwidth,
        'outcome_var': outcome_var,
        'n': len(sample),
        'effect': model.params[1],
        'se': model.bse[1],
        't_stat': model.tvalues[1],
        'p_value': model.pvalues[1],
        'r_squared': model.rsquared
    }

def mechanism1_analysis():
    """机制1分析：对比RDD1 vs RDD2"""
    
    print("=" * 60)
    print("步骤2：机制1分析 - 用户认知 vs 算法调整")
    print("=" * 60)
    
    # 读取数据
    print("\n[1/3] 读取数据...")
    df = pd.read_parquet('output/results/author_traffic.parquet')
    print(f"    ✓ 读取了 {len(df):,} 个作者")
    
    # 过滤掉CTR为0或1的极端值
    print("\n    过滤CTR极端值...")
    df_filtered = df[(df['CTR'] > 0) & (df['CTR'] < 1)]
    print(f"    ✓ 过滤后 {len(df_filtered):,} 个作者")
    
    # 千粉门槛分析
    print("\n[2/3] 千粉门槛分析 (1000)...")
    print("  RDD1: log_followers（粉丝数对数）")
    rdd1_1k = run_rdd(df_filtered, 1000, 500, 'log_followers', log_y=False)
    
    if rdd1_1k:
        print(f"    效应: {rdd1_1k['effect']:.4f}")
        print(f"    标准误: {rdd1_1k['se']:.4f}")
        print(f"    t统计量: {rdd1_1k['t_stat']:.2f}")
        print(f"    p值: {rdd1_1k['p_value']:.4e}")
        print(f"    R²: {rdd1_1k['r_squared']:.4f}")
    
    print("\n  RDD2: CTR（点击率）")
    rdd2_1k = run_rdd(df_filtered, 1000, 500, 'CTR', log_y=False)
    
    if rdd2_1k:
        print(f"    效应: {rdd2_1k['effect']:.6f}")
        print(f"    标准误: {rdd2_1k['se']:.6f}")
        print(f"    t统计量: {rdd2_1k['t_stat']:.2f}")
        print(f"    p值: {rdd2_1k['p_value']:.4e}")
        print(f"    R²: {rdd2_1k['r_squared']:.4f}")
    
    # 万粉门槛分析
    print("\n  万粉门槛分析 (10000)...")
    print("  RDD1: log_followers（粉丝数对数）")
    rdd1_10k = run_rdd(df_filtered, 10000, 5000, 'log_followers', log_y=False)
    
    if rdd1_10k:
        print(f"    效应: {rdd1_10k['effect']:.4f}")
        print(f"    标准误: {rdd1_10k['se']:.4f}")
        print(f"    t统计量: {rdd1_10k['t_stat']:.2f}")
        print(f"    p值: {rdd1_10k['p_value']:.4e}")
        print(f"    R²: {rdd1_10k['r_squared']:.4f}")
    
    print("\n  RDD2: CTR（点击率）")
    rdd2_10k = run_rdd(df_filtered, 10000, 5000, 'CTR', log_y=False)
    
    if rdd2_10k:
        print(f"    效应: {rdd2_10k['effect']:.6f}")
        print(f"    标准误: {rdd2_10k['se']:.6f}")
        print(f"    t统计量: {rdd2_10k['t_stat']:.2f}")
        print(f"    p值: {rdd2_10k['p_value']:.4e}")
        print(f"    R²: {rdd2_10k['r_squared']:.4f}")
    
    # 3. 机制推断
    print("\n[3/3] 机制推断...")
    
    results = {
        'threshold_1k_rdd1': rdd1_1k,
        'threshold_1k_rdd2': rdd2_1k,
        'threshold_10k_rdd1': rdd1_10k,
        'threshold_10k_rdd2': rdd2_10k
    }
    
    # 千粉门槛推断
    if rdd1_1k and rdd2_1k:
        print(f"\n  千粉门槛 (1000):")
        if rdd1_1k['p_value'] < 0.05 and rdd2_1k['p_value'] >= 0.05:
            mechanism_1k = "用户认知驱动（符号崇拜）"
            print(f"    ✓ RDD1显著 (p={rdd1_1k['p_value']:.4e})")
            print(f"    ✓ RDD2不显著 (p={rdd2_1k['p_value']:.4e})")
            print(f"    → 推断: {mechanism_1k}")
        elif rdd1_1k['p_value'] < 0.05 and rdd2_1k['p_value'] < 0.05:
            mechanism_1k = "算法调整驱动（流量歧视）"
            print(f"    ✓ RDD1显著 (p={rdd1_1k['p_value']:.4e})")
            print(f"    ✓ RDD2显著 (p={rdd2_1k['p_value']:.4e})")
            print(f"    → 推断: {mechanism_1k}")
        elif rdd1_1k['p_value'] >= 0.05:
            mechanism_1k = "无明显门槛效应"
            print(f"    ✓ RDD1不显著 (p={rdd1_1k['p_value']:.4e})")
            print(f"    → 推断: {mechanism_1k}")
        else:
            mechanism_1k = "混合效应"
            print(f"    → 推断: {mechanism_1k}")
    
    # 万粉门槛推断
    if rdd1_10k and rdd2_10k:
        print(f"\n  万粉门槛 (10000):")
        if rdd1_10k['p_value'] < 0.05 and rdd2_10k['p_value'] >= 0.05:
            mechanism_10k = "用户认知驱动（符号崇拜）"
            print(f"    ✓ RDD1显著 (p={rdd1_10k['p_value']:.4e})")
            print(f"    ✓ RDD2不显著 (p={rdd2_10k['p_value']:.4e})")
            print(f"    → 推断: {mechanism_10k}")
        elif rdd1_10k['p_value'] < 0.05 and rdd2_10k['p_value'] < 0.05:
            mechanism_10k = "算法调整驱动（流量歧视）"
            print(f"    ✓ RDD1显著 (p={rdd1_10k['p_value']:.4e})")
            print(f"    ✓ RDD2显著 (p={rdd2_10k['p_value']:.4e})")
            print(f"    → 推断: {mechanism_10k}")
        elif rdd1_10k['p_value'] >= 0.05:
            mechanism_10k = "无明显门槛效应"
            print(f"    ✓ RDD1不显著 (p={rdd1_10k['p_value']:.4e})")
            print(f"    → 推断: {mechanism_10k}")
        else:
            mechanism_10k = "混合效应"
            print(f"    → 推断: {mechanism_10k}")
    
    # 保存结果
    print("\n  保存结果...")
    results_list = [rdd1_1k, rdd2_1k, rdd1_10k, rdd2_10k]
    df_results = pd.DataFrame([r for r in results_list if r is not None])
    df_results['mechanism'] = [
        mechanism_1k if 'rdd1' in r.get('outcome_var', '') else mechanism_1k 
        if 'rdd2' in r.get('outcome_var', '') else mechanism_10k
        if r is not None else None
        for r in results_list
    ]
    
    df_results.to_csv('output/results/mechanism1_results.csv', index=False)
    print(f"    ✓ 保存到 output/results/mechanism1_results.csv")
    
    # 输出汇总
    print("\n" + "=" * 60)
    print("机制1分析完成")
    print("=" * 60)
    
    return df_results

if __name__ == '__main__':
    try:
        results = mechanism1_analysis()
        print("\n成功！")
    except Exception as e:
        print(f"\n错误: {str(e)}")
        import traceback
        traceback.print_exc()
