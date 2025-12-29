import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import statsmodels.api as sm
import statsmodels.formula.api as smf
import warnings
warnings.filterwarnings('ignore')

# 设置绘图风格
sns.set(style="whitegrid")
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False

def run_rdd_at_threshold(df, threshold, bandwidth_pct=0.2):
    """
    在给定阈值和带宽百分比下运行RDD
    """
    # 计算实际带宽
    bandwidth = threshold * bandwidth_pct
    
    # 筛选样本
    lower_bound = threshold - bandwidth
    upper_bound = threshold + bandwidth
    
    # 边界检查：确保有足够的数据在两侧
    sample = df[(df['followers'] >= lower_bound) & (df['followers'] <= upper_bound)].copy()
    
    if len(sample) < 50:
        return None
    
    # 构造RDD变量
    sample['above_cutoff'] = (sample['followers'] > threshold).astype(int)
    sample['followers_centered'] = sample['followers'] - threshold
    sample['const'] = 1.0
    
    # 使用鲁棒标准误进行回归
    X = sample[['const', 'above_cutoff', 'followers_centered']]
    y = sample['CTR']
    
    # 增加截断项以允许斜率在阈值处变化
    # interaction = above_cutoff * followers_centered
    sample['interaction'] = sample['above_cutoff'] * sample['followers_centered']
    X['interaction'] = sample['interaction']
    
    # 模型: y = b0 + b1*above + b2*centered + b3*interaction
    model = sm.OLS(y, X).fit(cov_type='HC3')
    
    results = {
        'threshold': threshold,
        'bandwidth': bandwidth,
        'n': len(sample),
        'r_squared': model.rsquared,
        'discontinuity': model.params['above_cutoff'],
        'discontinuity_se': model.bse['above_cutoff'],
        'discontinuity_t': model.tvalues['above_cutoff'],
        'discontinuity_p': model.pvalues['above_cutoff'],
        'slope_below': model.params['followers_centered'],
        'slope_above': model.params['followers_centered'] + model.params['interaction'],
        'slope_diff': model.params['interaction']
    }
    
    return results

def main():
    print("=== 步骤3：机制2分析（多阈值与结构化）===")
    
    # 1. 读取数据
    print("\n1. 读取数据...")
    try:
        df = pd.read_parquet('output/results/author_traffic.parquet')
        print(f"   数据加载成功，共 {len(df)} 条记录")
    except FileNotFoundError:
        print("   错误：未找到 output/results/author_traffic.parquet")
        print("   请先运行 step1_calculate_ctr.py")
        return

    # 2. 数据清洗（移除极端异常值）
    print("\n2. 数据清洗...")
    original_len = len(df)
    # 移除 CTR 为 0 或 1 的极端情况（通常是数据错误）
    df = df[(df['CTR'] > 0) & (df['CTR'] < 1)]
    # 移除粉丝数异常少的样本（噪声）
    df = df[df['followers'] > 100] 
    print(f"   清洗后剩余 {len(df)} 条记录 (移除了 {original_len - len(df)} 条)")

    # 3. 定义阈值列表
    # 覆盖从1000到500000的范围
    print("\n3. 定义分析阈值...")
    thresholds = [1000, 5000, 10000, 20000, 50000, 100000, 200000, 500000, 1000000]
    
    # 4. 运行多阈值RDD
    print("\n4. 运行多阈值回归分析...")
    all_results = []
    
    for th in thresholds:
        print(f"   正在处理阈值: {th}...", end=" ")
        res = run_rdd_at_threshold(df, th, bandwidth_pct=0.2)
        
        if res:
            print(f"完成. (样本量: {res['n']}, 效应: {res['discontinuity']:.4f}, p: {res['discontinuity_p']:.4e})")
            all_results.append(res)
        else:
            print("跳过 (样本量不足)")

    # 5. 汇总结果
    print("\n5. 汇总分析结果...")
    results_df = pd.DataFrame(all_results)
    
    # 标记显著的断点 (p < 0.05)
    results_df['significant'] = results_df['discontinuity_p'] < 0.05
    
    print("\n=== 多阈值RDD结果汇总 ===")
    print(results_df[['threshold', 'n', 'discontinuity', 'discontinuity_se', 'discontinuity_t', 'discontinuity_p', 'significant']].round(4))
    
    # 6. 机制2分析：结构化与阶层固化
    print("\n6. 机制2分析：结构化与阶层固化")
    
    # 6.1 断点效应的大小变化趋势
    print("\n--- 分析6.1：断点效应的大小变化 ---")
    
    # 绘制断点效应大小随阈值的变化
    plt.figure(figsize=(10, 6))
    sns.lineplot(x='threshold', y='discontinuity', data=results_df, marker='o', label='断点大小')
    plt.axhline(0, color='red', linestyle='--')
    
    # 标注显著的点
    sig_points = results_df[results_df['significant']]
    if not sig_points.empty:
        plt.scatter(sig_points['threshold'], sig_points['discontinuity'], color='red', s=100, label='显著断点 (p<0.05)', zorder=5)
    
    plt.xscale('log')
    plt.xlabel('粉丝数阈值 (对数刻度)')
    plt.ylabel('CTR 断点大小 (ΔCTR)')
    plt.title('机制2分析：不同门槛下的流量分配扭曲程度')
    plt.legend()
    plt.grid(True, which="both", ls="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig('output/figures/mechanism2_discontinuity_trend.png', dpi=300)
    print("   已保存图表: output/figures/mechanism2_discontinuity_trend.png")
    
    # 6.2 斜点显著性趋势
    print("\n--- 分析6.2：门槛效应的显著性边界 ---")
    # 这里的逻辑是：如果在较低门槛显著，在较高门槛不显著，说明存在结构化边界
    # 反之，如果普遍显著，说明是一种普遍的“结构化”机制
    
    plt.figure(figsize=(10, 6))
    sns.lineplot(x='threshold', y='discontinuity_t', data=results_df, marker='o', label='t统计量')
    plt.axhline(1.96, color='red', linestyle='--', label='临界值 (p=0.05)')
    plt.axhline(-1.96, color='red', linestyle='--')
    plt.xscale('log')
    plt.xlabel('粉丝数阈值 (对数刻度)')
    plt.ylabel('t统计量')
    plt.title('机制2分析：门槛效应的统计显著性边界')
    plt.legend()
    plt.grid(True, which="both", ls="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig('output/figures/mechanism2_significance_boundary.png', dpi=300)
    print("   已保存图表: output/figures/mechanism2_significance_boundary.png")
    
    # 6.3 斜点斜率变化
    # 分析在阈值前后，粉丝数的影响力（斜率）如何变化，以此推断算法对阶层的态度
    print("\n--- 分析6.3：阶层内部流动性的差异 ---")
    
    plt.figure(figsize=(10, 6))
    sns.lineplot(x='threshold', y='slope_below', data=results_df, marker='o', label='阈值下斜率')
    sns.lineplot(x='threshold', y='slope_above', data=results_df, marker='s', label='阈值上斜率')
    plt.xscale('log')
    plt.xlabel('粉丝数阈值 (对数刻度)')
    plt.ylabel('粉丝数对CTR的边际影响')
    plt.title('机制2分析：阶层内部流动性的差异')
    plt.legend()
    plt.grid(True, which="both", ls="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig('output/figures/mechanism2_mobility_within_tier.png', dpi=300)
    print("   已保存图表: output/figures/mechanism2_mobility_within_tier.png")

    # 6.4 增长放缓分析
    # 检查断点大小是否随着门槛增加而减小（增长放缓效应）
    print("\n--- 分析6.4：数字声望增长的红利递减效应 ---")
    # 计算断点大小的绝对值，看其随阈值的趋势
    results_df['abs_discontinuity'] = results_df['discontinuity'].abs()
    
    plt.figure(figsize=(10, 6))
    sns.regplot(x='threshold', y='abs_discontinuity', data=results_df, logx=True, truncate=False)
    plt.xlabel('粉丝数阈值 (对数刻度)')
    plt.ylabel('|ΔCTR| (流量分配扭曲的绝对大小)')
    plt.title('机制2分析：数字声望增长的红利递减效应')
    plt.grid(True, which="both", ls="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig('output/figures/mechanism2_marginal_return_diminishing.png', dpi=300)
    print("   已保存图表: output/figures/mechanism2_marginal_return_diminishing.png")

    # 7. 保存分析结果
    print("\n7. 保存分析结果...")
    results_df.to_csv('output/mechanism2_results.csv', index=False)
    print("   已保存数据: output/mechanism2_results.csv")
    
    # 8. 生成文本分析报告
    print("\n8. 生成分析报告...")
    with open('output/mechanism2_report.txt', 'w', encoding='utf-8') as f:
        f.write("=== 步骤3：机制2分析报告 ===\n\n")
        f.write("分析日期: 2025-12-29\n")
        f.write("分析对象: Author CTR vs Followers\n")
        f.write("分析方法: 多阈值RDD\n\n")
        
        f.write("--- 核心发现 ---\n")
        f.write(f"1. 分析阈值数量: {len(results_df)}\n")
        f.write(f"2. 显著性门槛数量: {len(sig_points)}\n")
        
        if len(sig_points) > 0:
            f.write(f"3. 最显著的门槛: {sig_points.loc[sig_points['discontinuity_t'].abs().idxmax(), 'threshold']}\n")
            f.write(f"4. 平均断点大小: {results_df['discontinuity'].mean():.6f}\n")
            
            # 推断
            f.write("\n--- 机制推断 ---\n")
            
            # 检查断点大小是否随阈值单调递减
            # 使用Spearman相关系数（因为threshold是指数增长的）
            corr = results_df['threshold'].corr(results_df['abs_discontinuity'], method='spearman')
            
            if corr < -0.5:
                f.write(f"推断: 强烈支持'结构化机制' (Spearman R={corr:.3f} < -0.5)。\n")
                f.write("      流量分配的扭曲程度随声望阶层上升而减小，表明低层结构更明显。\n")
            elif corr > 0.5:
                f.write(f"推断: 支持'阶层固化机制' (Spearman R={corr:.3f} > 0.5)。\n")
                f.write("      流量分配的扭曲程度随声望阶层上升而增大，表明高层对算法的控制力更强。\n")
            else:
                f.write(f"推断: '结构化机制'证据较弱 (Spearman R={corr:.3f})。\n")
                f.write("      各阶层均存在不同程度的流量分配扭曲，可能是普遍的算法偏见。\n")
        else:
            f.write("警告: 未发现显著的门槛效应 (p<0.05)。\n")
            f.write("      可能无法验证机制2，需要检查数据或带宽设置。\n")

    print("   已保存报告: output/mechanism2_report.txt")
    print("\n=== 步骤3完成 ===")

if __name__ == '__main__':
    main()
