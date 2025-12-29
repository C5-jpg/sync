#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
步骤5：稳健性检验
检验门槛效应的稳健性和可靠性
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import statsmodels.api as sm
import warnings
warnings.filterwarnings('ignore')

# 设置绘图风格
sns.set(style="whitegrid")
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def run_rdd_at_threshold(df, threshold, bandwidth):
    """
    在给定阈值和带宽下运行RDD
    """
    # 筛选样本
    lower_bound = threshold - bandwidth
    upper_bound = threshold + bandwidth
    
    sample = df[(df['followers'] >= lower_bound) & (df['followers'] <= upper_bound)].copy()
    
    if len(sample) < 30:
        return None
    
    # 构造RDD变量
    sample['above_cutoff'] = (sample['followers'] > threshold).astype(float)
    sample['followers_centered'] = sample['followers'] - threshold
    sample['const'] = 1.0
    
    # 运行回归
    X = sample[['const', 'above_cutoff', 'followers_centered']]
    y = sample['CTR']
    
    model = sm.OLS(y, X).fit(cov_type='HC3')
    
    results = {
        'threshold': threshold,
        'bandwidth': bandwidth,
        'n': len(sample),
        'effect': model.params[1],
        'se': model.bse[1],
        't_stat': model.tvalues[1],
        'p_value': model.pvalues[1],
        'r_squared': model.rsquared
    }
    
    return results

def bandwidth_sensitivity_analysis(df, threshold, bandwidths):
    """
    带宽敏感性分析
    """
    results = []
    
    for bw in bandwidths:
        res = run_rdd_at_threshold(df, threshold, bw)
        if res:
            results.append(res)
            print(f"  带宽 {bw:4d}: 效应={res['effect']:+.4f}, t={res['t_stat']:+.2f}, p={res['p_value']:.2e}")
    
    return pd.DataFrame(results)

def placebo_test(df, threshold, bandwidth):
    """
    安慰剂检验：在非符号化门槛测试
    """
    # 选择一些非符号化的门槛
    placebo_thresholds = [threshold // 2, threshold * 3 // 2, threshold + threshold // 4]
    
    print("\n  安慰剂检验（非符号化门槛）:")
    print("  " + "-" * 60)
    print("  门槛      样本量  效应      t统计量   p值")
    print("  " + "-" * 60)
    
    results = []
    for pt in placebo_thresholds:
        res = run_rdd_at_threshold(df, pt, bandwidth)
        if res:
            print(f"  {pt:6d}  {res['n']:6d}  {res['effect']:+.4f}  {res['t_stat']:+.2f}  {res['p_value']:.2e}")
            res['test_type'] = 'placebo'
            results.append(res)
    
    return pd.DataFrame(results)

def mccrary_density_test(df, threshold, bandwidth):
    """
    McCrary检验：检验门槛处样本密度的连续性
    """
    # 简化版McCrary检验
    sample = df[(df['followers'] >= threshold - bandwidth) & 
                (df['followers'] <= threshold + bandwidth)].copy()
    
    # 计算左右两侧的样本密度
    left_density = len(sample[sample['followers'] < threshold]) / bandwidth
    right_density = len(sample[sample['followers'] >= threshold]) / bandwidth
    
    density_ratio = right_density / left_density if left_density > 0 else np.nan
    
    print("\n  McCrary密度检验:")
    print(f"  左侧密度: {left_density:.6f}")
    print(f"  右侧密度: {right_density:.6f}")
    print(f"  密度比率: {density_ratio:.3f}")
    
    if 0.8 <= density_ratio <= 1.2:
        print("  密度连续性良好，样本操纵可能性低")
        density_ok = True
    else:
        print("  密度不连续，可能存在样本操纵")
        density_ok = False
    
    return density_ok, density_ratio

def main():
    print("=" * 60)
    print("步骤5：稳健性检验")
    print("=" * 60)
    
    # 1. 读取数据
    print("\n[1/4] 读取数据...")
    df = pd.read_parquet('output/results/author_traffic.parquet')
    print("    读取了", len(df), "个作者")
    
    # 数据清洗
    df = df[(df['CTR'] > 0) & (df['CTR'] < 1)]
    df = df[df['followers'] > 100]
    print("    清洗后剩余", len(df), "个作者")
    
    # 2. 带宽敏感性分析
    print("\n[2/4] 带宽敏感性分析...")
    
    # 千粉门槛
    print("\n  --- 千粉门槛（1000）带宽敏感性 ---")
    bandwidths_1k = [200, 300, 400, 500, 600]
    results_bw_1k = bandwidth_sensitivity_analysis(df, 1000, bandwidths_1k)
    
    # 万粉门槛
    print("\n  --- 万粉门槛（10000）带宽敏感性 ---")
    bandwidths_10k = [2000, 3000, 4000, 5000, 6000]
    results_bw_10k = bandwidth_sensitivity_analysis(df, 10000, bandwidths_10k)
    
    # 3. 安慰剂检验
    print("\n[3/4] 安慰剂检验...")
    
    placebo_1k = placebo_test(df, 1000, 300)
    placebo_10k = placebo_test(df, 10000, 3000)
    
    # 4. McCrary密度检验
    print("\n[4/4] McCrary密度检验...")
    
    density_ok_1k, ratio_1k = mccrary_density_test(df, 1000, 300)
    density_ok_10k, ratio_10k = mccrary_density_test(df, 10000, 3000)
    
    # 5. 保存结果
    print("\n[5/5] 保存分析结果...")
    
    # 合并所有结果
    all_results = []
    
    # 带宽敏感性结果
    results_bw_1k['test_type'] = 'bandwidth_sensitivity'
    results_bw_1k['threshold_type'] = '千粉'
    all_results.append(results_bw_1k)
    
    results_bw_10k['test_type'] = 'bandwidth_sensitivity'
    results_bw_10k['threshold_type'] = '万粉'
    all_results.append(results_bw_10k)
    
    # 安慰剂检验结果
    placebo_1k['threshold_type'] = '千粉'
    all_results.append(placebo_1k)
    
    placebo_10k['threshold_type'] = '万粉'
    all_results.append(placebo_10k)
    
    df_all = pd.concat(all_results, ignore_index=True)
    df_all.to_csv('output/robustness_results.csv', index=False)
    print("    保存到 output/robustness_results.csv")
    
    # 6. 生成图表
    print("\n[6/6] 生成分析图表...")
    
    # 图1：带宽敏感性
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # 千粉门槛
    ax1 = axes[0]
    ax1.plot(results_bw_1k['bandwidth'], results_bw_1k['effect'], 'o-', label='效应')
    ax1.axhline(0, color='red', linestyle='--')
    ax1.fill_between(results_bw_1k['bandwidth'], 
                    results_bw_1k['effect'] - results_bw_1k['se'],
                    results_bw_1k['effect'] + results_bw_1k['se'],
                    alpha=0.3, label='标准误')
    ax1.set_xlabel('带宽', fontsize=12)
    ax1.set_ylabel('门槛效应', fontsize=12)
    ax1.set_title('千粉门槛 - 带宽敏感性分析', fontsize=14)
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # 万粉门槛
    ax2 = axes[1]
    ax2.plot(results_bw_10k['bandwidth'], results_bw_10k['effect'], 'o-', label='效应')
    ax2.axhline(0, color='red', linestyle='--')
    ax2.fill_between(results_bw_10k['bandwidth'], 
                    results_bw_10k['effect'] - results_bw_10k['se'],
                    results_bw_10k['effect'] + results_bw_10k['se'],
                    alpha=0.3, label='标准误')
    ax2.set_xlabel('带宽', fontsize=12)
    ax2.set_ylabel('门槛效应', fontsize=12)
    ax2.set_title('万粉门槛 - 带宽敏感性分析', fontsize=14)
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('output/figures/robustness_bandwidth_sensitivity.png', dpi=300, bbox_inches='tight')
    print("    保存图表: output/figures/robustness_bandwidth_sensitivity.png")
    plt.close()
    
    # 7. 生成报告
    print("\n[7/7] 生成稳健性检验报告...")
    
    with open('output/robustness_report.txt', 'w', encoding='utf-8') as f:
        f.write("=== 步骤5：稳健性检验报告 ===\n\n")
        f.write("分析日期: 2025-12-29\n")
        f.write("检验目标: 确保门槛效应的稳健性和可靠性\n\n")
        
        f.write("--- 1. 带宽敏感性分析 ---\n")
        
        # 评估千粉门槛稳健性
        sig_1k_count = len(results_bw_1k[results_bw_1k['p_value'] < 0.05])
        f.write("千粉门槛（1000）:\n")
        f.write(f"  分析带宽数: {len(results_bw_1k)}\n")
        f.write(f"  显著结果数: {sig_1k_count}\n")
        if sig_1k_count >= 3:
            f.write("  稳健性: 良好（大部分带宽下显著）\n\n")
        else:
            f.write("  稳健性: 较弱（显著结果较少）\n\n")
        
        # 评估万粉门槛稳健性
        sig_10k_count = len(results_bw_10k[results_bw_10k['p_value'] < 0.05])
        f.write("万粉门槛（10000）:\n")
        f.write(f"  分析带宽数: {len(results_bw_10k)}\n")
        f.write(f"  显著结果数: {sig_10k_count}\n")
        if sig_10k_count >= 3:
            f.write("  稳健性: 良好（大部分带宽下显著）\n\n")
        else:
            f.write("  稳健性: 较弱（显著结果较少）\n\n")
        
        f.write("--- 2. 安慰剂检验 ---\n")
        f.write("在非符号化门槛（如500, 1500, 1250等）测试门槛效应。\n")
        f.write("预期结果: 这些门槛处不应存在显著效应。\n")
        
        placebo_sig_1k = len(placebo_1k[placebo_1k['p_value'] < 0.05])
        placebo_sig_10k = len(placebo_10k[placebo_10k['p_value'] < 0.05])
        
        f.write(f"千粉门槛安慰剂检验显著结果: {placebo_sig_1k}/{len(placebo_1k)}\n")
        f.write(f"万粉门槛安慰剂检验显著结果: {placebo_sig_10k}/{len(placebo_10k)}\n")
        
        if placebo_sig_1k == 0 and placebo_sig_10k == 0:
            f.write("结论: 安慰剂检验通过，符号门槛效应具有特异性\n\n")
        else:
            f.write("结论: 安慰剂检验未完全通过，需谨慎解读结果\n\n")
        
        f.write("--- 3. McCrary密度检验 ---\n")
        f.write("检验门槛处样本密度的连续性，排除样本操纵。\n\n")
        
        f.write("千粉门槛:\n")
        f.write(f"  密度比率: {ratio_1k:.3f}\n")
        if density_ok_1k:
            f.write("  样本操纵风险: 低\n\n")
        else:
            f.write("  样本操纵风险: 高\n\n")
        
        f.write("万粉门槛:\n")
        f.write(f"  密度比率: {ratio_10k:.3f}\n")
        if density_ok_10k:
            f.write("  样本操纵风险: 低\n\n")
        else:
            f.write("  样本操纵风险: 高\n\n")
        
        f.write("--- 总体评估 ---\n")
        
        robustness_score = 0
        if sig_1k_count >= 3: robustness_score += 1
        if sig_10k_count >= 3: robustness_score += 1
        if placebo_sig_1k == 0 and placebo_sig_10k == 0: robustness_score += 1
        if density_ok_1k and density_ok_10k: robustness_score += 1
        
        f.write(f"稳健性得分: {robustness_score}/4\n")
        
        if robustness_score >= 3:
            f.write("总体稳健性: 良好\n")
        elif robustness_score >= 2:
            f.write("总体稳健性: 中等\n")
        else:
            f.write("总体稳健性: 较弱\n")
    
    print("    保存报告: output/robustness_report.txt")
    
    print("\n" + "=" * 60)
    print("步骤5完成")
    print("=" * 60)
    
    return df_all

if __name__ == '__main__':
    try:
        results = main()
        print("\n成功！")
    except Exception as e:
        print("\n错误:", str(e))
        import traceback
        traceback.print_exc()
