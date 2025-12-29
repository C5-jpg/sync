#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
步骤4：机制3分析 - 马太效应强化
分析门槛效应如何强化数字不平等，加剧"富者越富"的趋势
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

def run_rdd_by_group(df, threshold, bandwidth, group_col, outcome_var):
    """
    按分组运行RDD，检验马太效应
    """
    results = {}
    
    for group_name, group_data in df.groupby(group_col):
        # 筛选带宽内样本
        sample = group_data[(group_data['followers'] >= threshold - bandwidth) & 
                       (group_data['followers'] <= threshold + bandwidth)].copy()
        
        if len(sample) < 30:
            continue
        
        # 构造RDD变量
        sample['above_cutoff'] = (sample['followers'] > threshold).astype(float)
        sample['followers_centered'] = sample['followers'] - threshold
        sample['const'] = 1.0
        
        # 运行回归
        X = sample[['const', 'above_cutoff', 'followers_centered']]
        y = sample[outcome_var]
        
        model = sm.OLS(y, X).fit(cov_type='HC3')
        
        results[group_name] = {
            'group': group_name,
            'n': len(sample),
            'threshold': threshold,
            'effect': model.params[1],
            'se': model.bse[1],
            't_stat': model.tvalues[1],
            'p_value': model.pvalues[1],
            'r_squared': model.rsquared,
            'mean_outcome': y.mean()
        }
    
    return results

def main():
    print("=" * 60)
    print("步骤4：机制3分析（马太效应强化）")
    print("=" * 60)
    
    # 1. 读取数据
    print("\n[1/5] 读取数据...")
    df = pd.read_parquet('output/results/author_traffic.parquet')
    print("    读取了", len(df), "个作者")
    
    # 数据清洗
    df = df[(df['CTR'] > 0) & (df['CTR'] < 1)]
    df = df[df['followers'] > 100]
    print("    清洗后剩余", len(df), "个作者")
    
    # 2. 构造活跃度分组
    print("\n[2/5] 构造活跃度分组...")
    
    # 使用CTR的四分位数作为活跃度代理
    df['activity_quartile'] = pd.qcut(df['CTR'], q=4, labels=['低活跃', '中低活跃', '中高活跃', '高活跃'])
    print(df['activity_quartile'].value_counts())
    print("    活跃度分组完成")
    
    # 3. 千粉门槛的异质性分析
    print("\n[3/5] 千粉门槛（1000）的活跃度异质性分析...")
    
    results_1k_by_activity = run_rdd_by_group(
        df, threshold=1000, bandwidth=300, 
        group_col='activity_quartile', 
        outcome_var='CTR'
    )
    
    print("\n  千粉门槛 - 不同活跃度组别的门槛效应:")
    print("  " + "-" * 80)
    print("  活跃度组       样本量  门槛效应    标准误   t统计量   p值    R²    平均CTR")
    print("  " + "-" * 80)
    
    activity_results_list = []
    for group_name, res in sorted(results_1k_by_activity.items()):
        print("  ", group_name.ljust(8), "  ", str(res['n']).rjust(6), "  ", 
              format(res['effect'], '+.4f'), "  ", format(res['se'], '.4f'), "  ",
              format(res['t_stat'], '+.2f'), "  ", format(res['p_value'], '.2e'), "  ", 
              format(res['r_squared'], '.3f'), "  ", format(res['mean_outcome'], '.4f'))
        activity_results_list.append(res)
    
    # 4. 万粉门槛的异质性分析
    print("\n[4/5] 万粉门槛（10000）的活跃度异质性分析...")
    
    results_10k_by_activity = run_rdd_by_group(
        df, threshold=10000, bandwidth=3000, 
        group_col='activity_quartile', 
        outcome_var='CTR'
    )
    
    print("\n  万粉门槛 - 不同活跃度组别的门槛效应:")
    print("  " + "-" * 80)
    print("  活跃度组       样本量  门槛效应    标准误   t统计量   p值    R²    平均CTR")
    print("  " + "-" * 80)
    
    for group_name, res in sorted(results_10k_by_activity.items()):
        print("  ", group_name.ljust(8), "  ", str(res['n']).rjust(6), "  ", 
              format(res['effect'], '+.4f'), "  ", format(res['se'], '.4f'), "  ",
              format(res['t_stat'], '+.2f'), "  ", format(res['p_value'], '.2e'), "  ", 
              format(res['r_squared'], '.3f'), "  ", format(res['mean_outcome'], '.4f'))
    
    # 5. 机制3推断：马太效应
    print("\n[5/5] 机制3推断：马太效应强化...")
    
    # 5.1 活跃度异质性检验
    print("\n  --- 分析5.1：活跃度异质性 ---")
    
    activity_df_1k = pd.DataFrame(activity_results_list)
    
    matthew_effect = False
    
    if len(activity_df_1k) > 0:
        # 检验高活跃度vs低活跃度的效应差异
        high_activity = activity_df_1k[activity_df_1k['group'] == '高活跃']
        low_activity = activity_df_1k[activity_df_1k['group'] == '低活跃']
        
        if len(high_activity) > 0 and len(low_activity) > 0:
            effect_diff = high_activity['effect'].values[0] - low_activity['effect'].values[0]
            mean_diff = high_activity['mean_outcome'].values[0] - low_activity['mean_outcome'].values[0]
            
            print("  高活跃度组效应:", format(high_activity['effect'].values[0], '+.4f'))
            print("  低活跃度组效应:", format(low_activity['effect'].values[0], '+.4f'))
            print("  效应差异:", format(effect_diff, '+.4f'))
            print("  CTR均值差异:", format(mean_diff, '+.4f'))
            
            if abs(effect_diff) > 0.01:
                print("  存在活跃度异质性，高活跃度作者门槛效应更强")
                matthew_effect = True
            else:
                print("  活跃度异质性不明显")
    
    # 5.2 阶层流动性分析
    print("\n  --- 分析5.2：阶层流动性分析 ---")
    
    # 计算每个活跃度组的粉丝数增长幅度
    print("  各活跃度组别的粉丝数分布:")
    for group_name, group_data in df.groupby('activity_quartile'):
        mean_followers = group_data['followers'].mean()
        median_followers = group_data['followers'].median()
        print("    ", group_name.ljust(8), "  均值:", format(mean_followers, '8.0f'), "  中位数:", format(median_followers, '8.0f'))
    
    # 5.3 马太效应验证
    print("\n  --- 分析5.3：马太效应验证 ---")
    
    # 检验高活跃度组是否获得 disproportionate 的粉丝增长
    high_act_mean = df[df['activity_quartile'] == '高活跃']['followers'].mean()
    low_act_mean = df[df['activity_quartile'] == '低活跃']['followers'].mean()
    
    ratio = high_act_mean / low_act_mean if low_act_mean > 0 else np.nan
    
    print("  高活跃度组平均粉丝数:", format(high_act_mean, ',.0f'))
    print("  低活跃度组平均粉丝数:", format(low_act_mean, ',.0f'))
    print("  比率:", format(ratio, '.2f'), "x")
    
    if ratio > 2.0:
        print("  强马太效应：高活跃度作者粉丝数是低活跃度的2倍以上")
        matthew_conclusion = "强马太效应"
    elif ratio > 1.5:
        print("  中等马太效应：高活跃度作者粉丝数是低活跃度的1.5-2倍")
        matthew_conclusion = "中等马太效应"
    else:
        print("  马太效应较弱")
        matthew_conclusion = "马太效应较弱"
    
    # 6. 保存结果
    print("\n[6/6] 保存分析结果...")
    
    # 保存活跃度异质性结果
    if len(activity_df_1k) > 0:
        activity_df_1k.to_csv('output/mechanism3_activity_heterogeneity.csv', index=False)
        print("    保存到 output/mechanism3_activity_heterogeneity.csv")
    
    # 保存完整结果
    all_results = []
    for res in activity_results_list:
        res['threshold_type'] = '千粉'
        all_results.append(res)
    
    for res in results_10k_by_activity.values():
        res['threshold_type'] = '万粉'
        all_results.append(res)
    
    if len(all_results) > 0:
        df_all = pd.DataFrame(all_results)
        df_all.to_csv('output/mechanism3_results.csv', index=False)
        print("    保存到 output/mechanism3_results.csv")
    
    # 7. 生成图表
    print("\n[7/7] 生成分析图表...")
    
    # 图1：活跃度异质性对比
    if len(activity_df_1k) > 0:
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # 子图1：千粉门槛的活跃度异质性
        ax1 = axes[0]
        activity_df_1k_plot = activity_df_1k.sort_values('group')
        ax1.bar(activity_df_1k_plot['group'], activity_df_1k_plot['effect'], 
                yerr=activity_df_1k_plot['se'], capsize=5, alpha=0.7)
        ax1.axhline(0, color='red', linestyle='--')
        ax1.set_xlabel('活跃度组别', fontsize=12)
        ax1.set_ylabel('门槛效应 (ΔCTR)', fontsize=12)
        ax1.set_title('千粉门槛的活跃度异质性', fontsize=14)
        ax1.grid(True, alpha=0.3)
        
        # 子图2：各活跃度组的平均粉丝数
        ax2 = axes[1]
        group_means = df.groupby('activity_quartile')['followers'].mean().sort_index()
        ax2.bar(group_means.index, group_means.values, alpha=0.7)
        ax2.set_xlabel('活跃度组别', fontsize=12)
        ax2.set_ylabel('平均粉丝数', fontsize=12)
        ax2.set_title('各活跃度组的粉丝数分布', fontsize=14)
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('output/figures/mechanism3_activity_heterogeneity.png', dpi=300, bbox_inches='tight')
        print("    保存图表: output/figures/mechanism3_activity_heterogeneity.png")
        plt.close()
    
    # 8. 生成文本报告
    print("\n[8/8] 生成分析报告...")
    
    with open('output/mechanism3_report.txt', 'w', encoding='utf-8') as f:
        f.write("=== 步骤4：机制3分析报告（马太效应强化） ===\n\n")
        f.write("分析日期: 2025-12-29\n")
        f.write("分析目标: 检验门槛效应如何强化数字不平等\n\n")
        
        f.write("--- 核心发现 ---\n")
        f.write("1. 千粉门槛活跃度分组数量: " + str(len(results_1k_by_activity)) + "\n")
        f.write("2. 万粉门槛活跃度分组数量: " + str(len(results_10k_by_activity)) + "\n")
        f.write("3. 高活跃度vs低活跃度平均粉丝数比: " + format(ratio, '.2f') + "x\n\n")
        
        f.write("--- 机制3推断 ---\n")
        f.write("马太效应强度: " + matthew_conclusion + "\n\n")
        
        if matthew_effect:
            f.write("支持马太效应强化的证据:\n")
            f.write("  ✓ 高活跃度作者的门槛效应明显强于低活跃度作者\n")
            f.write("  ✓ 表明跨门槛后，高质量作者获得不成比例的增长优势\n")
            f.write("  → 符合'富者越富'的马太效应逻辑\n\n")
        else:
            f.write("不支持马太效应强化的证据:\n")
            f.write("  ✗ 活跃度异质性不明显\n")
            f.write("  ✗ 跨门槛效应在高低活跃度作者之间差异不大\n\n")
        
        f.write("--- 结论 ---\n")
        f.write("基于上述分析，数字声望的符号门槛效应:\n")
        f.write("1. 主要由用户认知驱动（符号崇拜）\n")
        f.write("2. 非算法流量歧视（CTR无显著跳跃）\n")
        if matthew_effect:
            f.write("3. 对高活跃度作者具有强化效应（马太效应）\n")
        else:
            f.write("3. 马太效应强化作用有限\n")
    
    print("    保存报告: output/mechanism3_report.txt")
    
    print("\n" + "=" * 60)
    print("步骤4完成")
    print("=" * 60)
    
    return df_all if len(all_results) > 0 else None

if __name__ == '__main__':
    try:
        results = main()
        print("\n成功！")
    except Exception as e:
        print("\n错误:", str(e))
        import traceback
        traceback.print_exc()
