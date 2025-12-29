import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import seaborn as sns
from sklearn.manifold import TSNE
from sklearn.preprocessing import MinMaxScaler
import warnings
import traceback # 用于打印详细错误堆栈但不中断程序

# =================配置区域=================
DATA_PATH = '/mnt/drive2/heke/zhihurec_datascience/data'
OUTPUT_PATH = '/mnt/drive2/heke/zhihurec_datascience/output'
RANDOM_SEED = 42

# 绘图配置
sns.set_style("whitegrid")
warnings.filterwarnings('ignore')
os.makedirs(OUTPUT_PATH, exist_ok=True)

# ================= 1. 健壮的中文字体设置 =================
def set_robust_chinese_font():
    """
    优先寻找简体中文，其次是通用CJK，最后兜底。
    """
    # 优先级列表：简体 -> 繁体/日韩 -> 通用黑体
    priority_keywords = ['SC', 'CN', 'Hei', 'YaHei', 'CJK', 'Arial Unicode']
    
    system_fonts = fm.findSystemFonts(fontpaths=None, fontext='ttf')
    best_font = None
    
    # 暴力搜索最佳匹配
    for keyword in priority_keywords:
        for font_path in system_fonts:
            try:
                font_prop = fm.FontProperties(fname=font_path)
                font_name = font_prop.get_name()
                if keyword in font_name:
                    print(f"✅ 字体匹配成功 [{keyword}]: {font_name}")
                    plt.rcParams['font.sans-serif'] = [font_name] + plt.rcParams['font.sans-serif']
                    plt.rcParams['axes.unicode_minus'] = False
                    return font_prop
            except:
                continue
                
    print("⚠️ 未找到完美匹配的中文字体，尝试使用系统默认回退方案。")
    return None

CHINESE_FONT = set_robust_chinese_font()

# ================= 2. 防御性绘图装饰器 =================
def safe_plot(func):
    """
    装饰器：确保某个图画失败不会导致整个脚本崩溃
    """
    def wrapper(*args, **kwargs):
        try:
            print(f"▶️  正在执行: {func.__name__} ...")
            func(*args, **kwargs)
            print(f"    └─ 成功。")
        except Exception as e:
            print(f"❌ {func.__name__} 失败: {str(e)}")
            # 打印简略堆栈，方便调试
            traceback.print_exc(limit=2)
    return wrapper

# ================= 3. 可视化函数群 =================

@safe_plot
def plot_user_rose_chart(users_df):
    # 1. 采样与清洗
    if len(users_df) > 100:
        df = users_df.sample(n=100, random_state=RANDOM_SEED).copy()
    else:
        df = users_df.copy()
        
    features = ['login_freq', 'num_followers', 'num_answers', 'num_thanks_recv', 'num_comments_recv']
    labels = ['登录频率', '粉丝数', '回答数', '收到感谢', '收到评论']
    
    # 强转数字
    for col in features:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
    # 归一化
    scaler = MinMaxScaler()
    df[features] = scaler.fit_transform(df[features])
    
    # 计算均值
    top_user = df[features].mean().to_frame().T
    values = top_user[features].values.flatten().tolist()
    
    # 闭合数据
    values += values[:1]
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]

    # 绘图
    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    ax.fill(angles, values, color='#6A0572', alpha=0.4)
    ax.plot(angles, values, color='#6A0572', linewidth=2)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontproperties=CHINESE_FONT, fontsize=12)
    ax.set_yticklabels([])
    ax.set_title("用户能力画像 (归一化)", fontproperties=CHINESE_FONT, fontsize=16, pad=20)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_PATH, '1_user_rose.png'), dpi=300)
    plt.close()

@safe_plot
def plot_token_embedding(token_df):
    # 1. 采样 (TSNE 跑不动太多数据，限制在 2000 个)
    n_samples = min(len(token_df), 2000)
    sample_df = token_df.sample(n=n_samples, random_state=RANDOM_SEED).copy()
    
    # 2. 向量解析 (防御性解析)
    valid_vectors = []
    
    for vec_str in sample_df['embedding_vector']:
        try:
            if isinstance(vec_str, str):
                vec = np.fromstring(vec_str, sep=' ')
                # 确保是 64 维 (或者至少是非空的)
                if len(vec) > 0:
                    valid_vectors.append(vec)
        except:
            continue
            
    if not valid_vectors:
        print("    警告: 没有解析出有效的向量数据，跳过此图。")
        return

    vectors = np.array(valid_vectors)
    
    # 3. TSNE 降维 (移除了 n_iter 参数以兼容所有版本)
    # n_components=2 是降维到 2D
    # init='random' 是为了兼容旧版本并加速
    tsne = TSNE(n_components=2, perplexity=30, init='random', random_state=RANDOM_SEED)
    embed_2d = tsne.fit_transform(vectors)
    
    # 4. 绘图
    plt.figure(figsize=(10, 8))
    plt.scatter(embed_2d[:, 0], embed_2d[:, 1], c=embed_2d[:, 1], cmap='viridis', alpha=0.6, s=15)
    plt.title("语义向量空间分布 (t-SNE)", fontproperties=CHINESE_FONT, fontsize=16)
    plt.grid(False)
    plt.savefig(os.path.join(OUTPUT_PATH, '2_token_tsne.png'), dpi=300)
    plt.close()

@safe_plot
def plot_interaction_heatmap(impression_df):
    # 清洗时间戳
    impression_df['impression_time'] = pd.to_numeric(impression_df['impression_time'], errors='coerce')
    impression_df = impression_df.dropna(subset=['impression_time'])
    
    if impression_df.empty:
        return

    impression_df['dt'] = pd.to_datetime(impression_df['impression_time'], unit='s')
    impression_df['hour'] = impression_df['dt'].dt.hour
    impression_df['weekday'] = impression_df['dt'].dt.weekday
    
    heatmap_data = impression_df.groupby(['weekday', 'hour']).size().unstack(fill_value=0)
    
    plt.figure(figsize=(12, 6))
    sns.heatmap(heatmap_data, cmap='YlGnBu', annot=False, fmt='d')
    plt.title("用户活跃时间热力图", fontproperties=CHINESE_FONT, fontsize=16)
    plt.ylabel("星期 (0=周一)", fontproperties=CHINESE_FONT)
    plt.xlabel("小时 (24H)", fontproperties=CHINESE_FONT)
    plt.savefig(os.path.join(OUTPUT_PATH, '3_activity_heatmap.png'), dpi=300)
    plt.close()

@safe_plot
def plot_answer_distribution(answer_df):
    # 强转数字
    answer_df['num_likes'] = pd.to_numeric(answer_df['num_likes'], errors='coerce').fillna(0)
    
    # 筛选 > 0 的数据
    data = answer_df[answer_df['num_likes'] > 0]['num_likes']
    
    # 极值处理 (只取 99 分位以下，防止长尾拉太长导致图看不清)
    if len(data) > 10:
        q99 = data.quantile(0.99)
        data = data[data < q99]
    
    if data.empty:
        return

    fig, ax1 = plt.subplots(figsize=(10, 6))
    sns.histplot(data, bins=50, color='#2c3e50', alpha=0.6, ax=ax1, kde=True)
    ax1.set_xlabel("点赞数", fontproperties=CHINESE_FONT)
    ax1.set_ylabel("频次", fontproperties=CHINESE_FONT)
    
    ax2 = ax1.twinx()
    sns.ecdfplot(data, color='#e74c3c', ax=ax2, linewidth=2)
    ax2.set_ylabel("累积占比", fontproperties=CHINESE_FONT)
    
    plt.title("回答点赞长尾分布", fontproperties=CHINESE_FONT, fontsize=16)
    plt.savefig(os.path.join(OUTPUT_PATH, '4_like_dist.png'), dpi=300)
    plt.close()

# ================= 4. 主程序：大数据分块处理逻辑 =================
if __name__ == "__main__":
    print(f"🚀 开始执行可视化任务... 输出路径: {OUTPUT_PATH}")
    
    # --- 任务 1: 用户数据 ---
    path = os.path.join(DATA_PATH, 'info_user.csv')
    if os.path.exists(path):
        # 读取全部用户数据通常没问题 (几百MB)，如果还是大，可以加 nrows
        try:
            df = pd.read_csv(path, na_values=['', 'null', 'NULL'])
            plot_user_rose_chart(df)
            
            # 额外任务：设备分布
            @safe_plot
            def plot_device(d):
                if 'device_brand' in d.columns:
                    brands = d['device_brand'].astype(str).value_counts().head(5)
                    plt.figure(figsize=(6,6))
                    plt.pie(brands, labels=brands.index, autopct='%1.1f%%', textprops={'fontproperties': CHINESE_FONT})
                    plt.title("用户设备分布 Top5", fontproperties=CHINESE_FONT)
                    plt.savefig(os.path.join(OUTPUT_PATH, '5_device.png'))
                    plt.close()
            plot_device(df)
            del df # 释放内存
        except Exception as e:
            print(f"❌ 读取 info_user.csv 失败: {e}")

    # --- 任务 2: 词向量数据 (只读前 5000 行) ---
    path = os.path.join(DATA_PATH, 'info_token.csv')
    if os.path.exists(path):
        try:
            df = pd.read_csv(path, nrows=5000)
            plot_token_embedding(df)
            del df
        except Exception as e:
            print(f"❌ 读取 info_token.csv 失败: {e}")

    # --- 任务 3: 交互数据 (大数据！只读前 20万 行) ---
    path = os.path.join(DATA_PATH, 'inter_impression.csv')
    if os.path.exists(path):
        try:
            # 关键：nrows=200000 防止内存溢出
            df = pd.read_csv(path, nrows=200000, na_values=[''])
            plot_interaction_heatmap(df)
            del df
        except Exception as e:
            print(f"❌ 读取 inter_impression.csv 失败: {e}")

    # --- 任务 4: 回答数据 ---
    path = os.path.join(DATA_PATH, 'info_answer.csv')
    if os.path.exists(path):
        try:
            df = pd.read_csv(path, nrows=50000, na_values=[''])
            plot_answer_distribution(df)
            del df
        except Exception as e:
            print(f"❌ 读取 info_answer.csv 失败: {e}")

    print("\n✅ 所有任务执行完毕！")