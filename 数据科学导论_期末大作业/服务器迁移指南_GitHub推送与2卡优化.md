# 服务器迁移指南：GitHub推送与2卡GPU优化方案

**文档创建时间**：2025-12-29  
**当前服务器**：4× NVIDIA RTX A6000 (49GB each)  
**新服务器**：2× GPU (48GB each)  

---

## 一、服务器对比与影响分析

### 1.1 硬件配置对比

| 配置项 | 当前服务器 | 新服务器 | 变化 |
|---------|-----------|---------|------|
| GPU数量 | 4× RTX A6000 | 2× GPU | ⬇️ 减少50% |
| 每卡显存 | 49GB | 48GB | ⬇️ 减少1GB |
| 总显存 | 196GB | 96GB | ⬇️ 减少51% |
| 并行策略 | 4片并行 | 2片并行 | ⬇️ 减少2个并行进程 |
| 总GPU利用率 | 100% (4卡) | 100% (2卡) | - |

### 1.2 对项目的影响

**显存减少的影响**：
1. **数据处理能力**：从4片并行减少到2片并行
2. **单次处理量**：每片从2500万条增加到5000万条
3. **内存压力**：单卡需要处理更多数据，内存管理更关键
4. **计算时间**：预计增加30-50%（从5-8分钟增加到8-12分钟）

**优势**：
1. 96GB显存仍然充足（远超CPU内存）
2. cuDF仍可提供10-50倍加速
3. 2卡并行仍比CPU快6-10倍

---

## 二、GitHub推送指南（当前服务器）

### 2.1 前置检查

```bash
# 1. 检查git状态
cd /home/kehe/data-science
git status

# 2. 查看当前分支
git branch

# 3. 检查远程仓库
git remote -v
```

### 2.2 GitHub仓库准备

**步骤1：在GitHub上创建新仓库**

1. 访问 https://github.com/new
2. 仓库名：`zhihurec_datascience`
3. 设置为Public或Private（根据需要）
4. 不要初始化README（会与本地冲突）
5. 点击"Create repository"

**步骤2：获取仓库URL**

创建后，GitHub会显示仓库URL，格式为：
```
https://github.com/您的用户名/zhihurec_datascience.git
```

### 2.3 推送代码到GitHub

```bash
# 1. 确保在项目根目录
cd /home/kehe/data-science

# 2. 查看将被推送的文件（确认.gitignore生效）
git status

# 输出示例：
# On branch master
# No commits yet
#
# Untracked files:
#   (use "git add <file>..." to include in what will be committed)
#   src/
#   output/
#   数据科学导论_期末大作业/
#
# 注意：data/ 和 data_backup/ 不会被推送（因为.gitignore）

# 3. 添加所有文件
git add .

# 4. 查看暂存状态
git status

# 5. 提交
git commit -m "迁移到2卡服务器 - 包含完整代码和分析结果"

# 6. 添加远程仓库（替换为您的GitHub用户名）
git remote add origin https://github.com/您的用户名/zhihurec_datascience.git

# 7. 验证远程仓库
git remote -v

# 8. 推送到GitHub（首次推送需要-u参数）
git push -u origin master

# 如果使用token认证，会提示输入：
# Username: 您的GitHub用户名
# Password: 您的Personal Access Token（不是密码）
```

### 2.4 创建GitHub Personal Access Token（如果需要）

**步骤**：

1. 访问 https://github.com/settings/tokens
2. 点击"Generate new token" → "Generate new token (classic)"
3. Token名称：`data-science-migration`
4. Expiration：选择`No expiration`或`90 days`
5. 勾选权限：
   - ✅ `repo` (Full control of private repositories)
6. 点击"Generate token"
7. **复制token**（只显示一次，务必保存）

**使用token推送**：

```bash
git push -u origin master
# Username: 您的GitHub用户名
# Password: 粘贴刚才复制的token
```

### 2.5 推送完成验证

```bash
# 1. 查看本地提交历史
git log --oneline

# 2. 验证远程分支
git branch -r

# 3. 访问GitHub仓库确认
# https://github.com/您的用户名/zhihurec_datascience
```

---

## 三、2卡服务器优化方案

### 3.1 核心策略调整

**从4片并行改为2片并行**

```
原方案（4卡）：
inter_impression.csv (1亿条)
    ↓
分成4片（每片2500万条）
    ↓
┌───┴───┬───┴───┬───┴───┐
GPU 0   GPU 1   GPU 2   GPU 3
(49GB)  (49GB)  (49GB)  (49GB)
  ↓       ↓       ↓       ↓
并行处理（4进程）

新方案（2卡）：
inter_impression.csv (1亿条)
    ↓
分成2片（每片5000万条）
    ↓
┌───┴───┐
GPU 0   GPU 1
(48GB)  (48GB)
  ↓       ↓
并行处理（2进程）
```

### 3.2 显存管理策略

#### 策略1：分批加载（推荐）

```python
import cudf

def process_large_csv_in_batches(csv_path, batch_size=50_000_000):
    """
    分批加载CSV，避免显存溢出
    
    参数:
        csv_path: CSV文件路径
        batch_size: 每批处理的行数（默认5000万）
    """
    import pandas as pd
    
    all_results = []
    
    # 分块读取CSV（使用pandas）
    for i, chunk in enumerate(pd.read_csv(csv_path, chunksize=batch_size)):
        print(f"处理批次 {i+1}: {len(chunk)} 行")
        
        # 转换为GPU DataFrame
        gpu_chunk = cudf.from_pandas(chunk)
        
        # 在GPU上处理
        result = process_on_gpu(gpu_chunk)
        
        # 将结果转回CPU（释放GPU内存）
        result_cpu = result.to_pandas()
        all_results.append(result_cpu)
        
        # 删除GPU数据，释放显存
        del gpu_chunk, result
        import gc
        gc.collect()
    
    # 合并所有批次结果
    final_result = pd.concat(all_results, ignore_index=True)
    return final_result

def process_on_gpu(df_gpu):
    """在GPU上处理数据"""
    # 示例：计算CTR
    result = df_gpu.groupby('author_id').agg({
        'impression_count': 'sum',
        'click': 'sum'
    }).reset_index()
    result['CTR'] = result['click'] / result['impression_count']
    return result
```

#### 策略2：使用Dask（自动内存管理）

```python
import dask_cudf
import cudf

def process_with_dask(csv_path, gpu_devices=[0, 1]):
    """
    使用dask_cudf自动分配到2个GPU
    
    参数:
        csv_path: CSV文件路径
        gpu_devices: 可用的GPU ID列表
    """
    # 读取CSV（自动分片到2个GPU）
    ddf = dask_cudf.read_csv(csv_path, blocksize=256e6)
    
    # 设置要使用的GPU
    from dask_cuda import LocalCUDACluster
    cluster = LocalCUDACluster(gpu_devices=gpu_devices)
    from dask.distributed import Client
    client = Client(cluster)
    
    # 在GPU上执行操作
    result = ddf.groupby('author_id').agg({
        'impression_count': 'sum',
        'click': 'sum'
    }).compute()
    
    # 计算CTR
    result['CTR'] = result['click'] / result['impression_count']
    
    # 关闭客户端
    client.close()
    
    return result
```

#### 策略3：混合计算（GPU + CPU）

```python
import cudf
import pandas as pd
import statsmodels.api as sm

def mixed_gpu_cpu_rdd(data_path, threshold, bandwidth, outcome_var):
    """
    混合计算：GPU负责数据处理，CPU负责回归
    
    优势：
    - GPU加速数据处理（快10-50倍）
    - CPU运行statsmodels（稳定）
    - 节省GPU显存用于其他任务
    """
    # 步骤1：GPU读取和筛选数据
    df_gpu = cudf.read_parquet(data_path)
    
    # 筛选带宽内样本
    mask = (df_gpu['followers'] >= threshold - bandwidth) & \
           (df_gpu['followers'] <= threshold + bandwidth)
    sample_gpu = df_gpu[mask].copy()
    
    # 生成RDD变量（GPU操作）
    sample_gpu['above_cutoff'] = (sample_gpu['followers'] > threshold).astype(int)
    sample_gpu['followers_centered'] = sample_gpu['followers'] - threshold
    sample_gpu['const'] = 1.0
    
    # 步骤2：转换为numpy（释放GPU内存）
    X = sample_gpu[['const', 'above_cutoff', 'followers_centered']].to_pandas().values
    Y = sample_gpu[outcome_var].to_pandas().values
    
    # 删除GPU数据，释放显存
    del df_gpu, sample_gpu
    import gc
    gc.collect()
    
    # 步骤3：CPU运行回归（statsmodels）
    model = sm.OLS(Y, X).fit(cov_type='HC3')
    
    return {
        'threshold': threshold,
        'bandwidth': bandwidth,
        'effect': model.params[1],
        'se': model.bse[1],
        't_stat': model.tvalues[1],
        'p_value': model.pvalues[1],
        'n': len(Y)
    }
```

### 3.3 优化后的代码模板

#### 模板1：数据预处理（2卡优化版）

```python
import cudf
import pandas as pd
import os
import gc

def main():
    print("=== 步骤1：数据预处理（2卡优化版）===")
    
    # 1.1 读取answer→author映射
    print("读取answer数据...")
    answers = pd.read_csv('data/info_answer.csv', usecols=['answer_id', 'author_id'])
    answer_to_author = dict(zip(answers['answer_id'], answers['author_id']))
    
    # 1.2 使用cuDF读取impression数据（分批处理）
    print("读取impression数据（使用GPU，分批处理）...")
    batch_size = 50_000_000  # 每批5000万条
    all_chunks = []
    
    for i, chunk in enumerate(pd.read_csv('data/inter_impression.csv', chunksize=batch_size)):
        print(f"处理批次 {i+1}: {len(chunk)} 行")
        
        # 关联author_id
        chunk['author_id'] = chunk['answer_id'].map(answer_to_author)
        
        # 转换为GPU DataFrame
        gpu_chunk = cudf.from_pandas(chunk)
        
        # 在GPU上聚合
        batch_result = gpu_chunk.groupby('author_id').agg({
            'impression_count': 'sum',
            'click': 'sum'
        }).reset_index()
        
        # 转换为CPU并保存
        result_cpu = batch_result.to_pandas()
        all_chunks.append(result_cpu)
        
        # 释放GPU内存
        del gpu_chunk, batch_result, chunk
        gc.collect()
    
    # 1.3 合并所有批次结果（CPU操作）
    print("合并所有批次结果...")
    author_stats = pd.concat(all_chunks, ignore_index=True)
    
    # 二次聚合（确保每个author只有一行）
    author_stats = author_stats.groupby('author_id').agg({
        'impression_count': 'sum',
        'click': 'sum'
    }).reset_index()
    
    # 1.4 计算CTR
    author_stats['CTR'] = author_stats['click'] / author_stats['impression_count']
    
    # 1.5 关联粉丝数（使用pandas）
    print("关联粉丝数...")
    authors = pd.read_csv('data/info_author.csv', usecols=['author_id', 'followers'])
    author_stats = author_stats.merge(authors, on='author_id')
    
    # 1.6 计算对数粉丝数
    author_stats['log_followers'] = np.log1p(author_stats['followers'])
    
    # 1.7 过滤异常值
    print("过滤异常值...")
    # 只保留impression_count > 100的作者（避免小样本）
    author_stats = author_stats[author_stats['impression_count'] > 100]
    
    # CTR缩尾（删除前1%和后1%）
    ctr_lower = author_stats['CTR'].quantile(0.01)
    ctr_upper = author_stats['CTR'].quantile(0.99)
    author_stats = author_stats[
        (author_stats['CTR'] >= ctr_lower) & 
        (author_stats['CTR'] <= ctr_upper)
    ]
    
    # 1.8 保存结果
    print("保存结果...")
    author_stats.to_csv('output/author_traffic.csv', index=False)
    
    print(f"✓ 完成！共处理 {len(author_stats)} 个作者")
    print(f"✓ 平均CTR: {author_stats['CTR'].mean():.6f}")
    print(f"✓ 数据已保存到 output/author_traffic.csv")

if __name__ == '__main__':
    main()
```

#### 模板2：机制1分析（2卡优化版）

```python
import cudf
import pandas as pd
import numpy as np
import statsmodels.api as sm

def run_rdd(data_path, threshold, bandwidth, outcome_var, gpu_id=0):
    """
    在指定GPU上运行RDD（优化版）
    
    参数:
        data_path: 数据文件路径
        threshold: 断点
        bandwidth: 带宽
        outcome_var: 结局变量
        gpu_id: GPU ID
    """
    import os
    os.environ['CUDA_VISIBLE_DEVICES'] = str(gpu_id)
    import cudf
    
    # 读取数据（GPU）
    df = cudf.read_csv(data_path)
    
    # 筛选带宽内样本
    mask = (df['followers'] >= threshold - bandwidth) & \
           (df['followers'] <= threshold + bandwidth)
    sample = df[mask].copy()
    
    # 检查样本量
    if len(sample) < 100:
        print(f"警告：样本量不足（{len(sample)}），跳过此分析")
        return None
    
    # 生成RDD变量（GPU操作）
    sample['above_cutoff'] = (sample['followers'] > threshold).astype(int)
    sample['followers_centered'] = sample['followers'] - threshold
    sample['const'] = 1.0
    
    # 转换为numpy（释放GPU内存）
    X = sample[['const', 'above_cutoff', 'followers_centered']].to_pandas().values
    Y = sample[outcome_var].to_pandas().values
    
    # 删除GPU数据
    del df, sample
    import gc
    gc.collect()
    
    # 运行OLS回归（CPU）
    model = sm.OLS(Y, X).fit(cov_type='HC3')
    
    return {
        'gpu_id': gpu_id,
        'threshold': threshold,
        'bandwidth': bandwidth,
        'outcome_var': outcome_var,
        'effect': model.params[1],
        'se': model.bse[1],
        't_stat': model.tvalues[1],
        'p_value': model.pvalues[1],
        'n': len(Y),
        'r_squared': model.rsquared
    }

def mechanism1_analysis_parallel():
    """
    机制1分析：用户认知 vs 算法调整（2卡并行）
    """
    print("=== 机制1分析：用户认知 vs 算法调整（2卡并行）===")
    
    results = []
    
    # 千粉门槛分析
    print("\n千粉门槛（1000）:")
    
    # RDD1：对数粉丝数（GPU 0）
    rdd1_1000 = run_rdd('output/author_traffic.csv', 1000, 500, 'log_followers', gpu_id=0)
    if rdd1_1000:
        print(f"  GPU 0 - RDD1 (log_followers): 效应={rdd1_1000['effect']:.4f}, t={rdd1_1000['t_stat']:.2f}, p={rdd1_1000['p_value']:.4e}")
        results.append(rdd1_1000)
    
    # RDD2：CTR（GPU 1）
    rdd2_1000 = run_rdd('output/author_traffic.csv', 1000, 500, 'CTR', gpu_id=1)
    if rdd2_1000:
        print(f"  GPU 1 - RDD2 (CTR): 效应={rdd2_1000['effect']:.6f}, t={rdd2_1000['t_stat']:.2f}, p={rdd2_1000['p_value']:.4e}")
        results.append(rdd2_1000)
    
    # 解释机制
    if rdd1_1000 and rdd2_1000:
        if rdd1_1000['p_value'] < 0.05 and rdd2_1000['p_value'] >= 0.05:
            print(f"  ✓ 机制推断：用户认知驱动（符号崇拜）")
        elif rdd1_1000['p_value'] < 0.05 and rdd2_1000['p_value'] < 0.05:
            print(f"  ✓ 机制推断：算法调整驱动（流量歧视）")
        else:
            print(f"  ✓ 机制推断：混合效应")
    
    # 万粉门槛分析
    print("\n万粉门槛（10000）:")
    
    # RDD1：对数粉丝数（GPU 0）
    rdd1_10000 = run_rdd('output/author_traffic.csv', 10000, 5000, 'log_followers', gpu_id=0)
    if rdd1_10000:
        print(f"  GPU 0 - RDD1 (log_followers): 效应={rdd1_10000['effect']:.4f}, t={rdd1_10000['t_stat']:.2f}, p={rdd1_10000['p_value']:.4e}")
        results.append(rdd1_10000)
    
    # RDD2：CTR（GPU 1）
    rdd2_10000 = run_rdd('output/author_traffic.csv', 10000, 5000, 'CTR', gpu_id=1)
    if rdd2_10000:
        print(f"  GPU 1 - RDD2 (CTR): 效应={rdd2_10000['effect']:.6f}, t={rdd2_10000['t_stat']:.2f}, p={rdd2_10000['p_value']:.4e}")
        results.append(rdd2_10000)
    
    # 解释机制
    if rdd1_10000 and rdd2_10000:
        if rdd1_10000['p_value'] < 0.05 and rdd2_10000['p_value'] >= 0.05:
            print(f"  ✓ 机制推断：用户认知驱动（符号崇拜）")
        elif rdd1_10000['p_value'] < 0.05 and rdd2_10000['p_value'] < 0.05:
            print(f"  ✓ 机制推断：算法调整驱动（流量歧视）")
        else:
            print(f"  ✓ 机制推断：混合效应")
    
    # 保存结果
    if results:
        df_results = pd.DataFrame(results)
        df_results.to_csv('output/mechanism1_results.csv', index=False)
        print(f"\n✓ 结果已保存到 output/mechanism1_results.csv")
        print(df_results)
    
    return df_results

if __name__ == '__main__':
    mechanism1_analysis_parallel()
```

### 3.4 性能预估（2卡 vs 4卡）

| 操作 | 4卡服务器 | 2卡服务器 | 时间增加 |
|------|-----------|-----------|---------|
| 读取1亿条数据 | 1-2分钟 | 2-3分钟 | +50% |
| CTR计算（分批） | 1-2分钟 | 2-3分钟 | +50% |
| RDD估计（并行） | 5-10秒 | 8-15秒 | +50% |
| 机制1分析（4个RDD） | 30-60秒 | 45-90秒 | +50% |
| **总数据处理时间** | **5-8分钟** | **8-12分钟** | **+50%** |

**结论**：虽然时间增加50%，但仍比CPU快6-10倍，完全可接受。

---

## 四、新服务器配置与迁移步骤

### 4.1 新服务器环境配置

```bash
# 1. 克隆GitHub仓库
cd ~
git clone https://github.com/您的用户名/zhihurec_datascience.git
cd zhihurec_datascience

# 2. 创建conda环境
conda create -n data python=3.12 -y
conda activate data

# 3. 安装基础库
pip install numpy pandas matplotlib seaborn statsmodels

# 4. 安装GPU库（RAPIDS）
# 检查CUDA版本
nvidia-smi | grep "CUDA Version"
# 假设输出：CUDA Version: 12.4

# 安装cuDF（选择对应CUDA版本）
conda install -c rapidsai -c nvidia -c conda-forge \
    cudf=24.* cuda-version=12.4 \
    dask-cudf cupy

# 5. 验证安装
python -c "import cudf; print('cuDF版本:', cudf.__version__)"

# 6. 检查GPU配置
nvidia-smi

# 预期输出（2卡）：
# +-----------------------------------------------------------------------------+
# | NVIDIA-SMI ...                 Driver Version: ...    CUDA Version: ... |
# |===============================+======================+======================|
# | GPU  Name        Persistence-M| Bus-Id        Disp.A | Volatile Uncorr. ECC |
# |   0  GPU型号      Off |   0000:00:00.0 Off | ...           |
# |   1  GPU型号      Off |   0000:00:01.0 Off | ...           |
# +-----------------------------------------------------------------------------+
```

### 4.2 数据准备

**选项1：直接从原服务器拷贝（推荐，如果两台服务器在同一网络）**

```bash
# 在新服务器上：
# 1. 创建data目录
mkdir -p ~/zhihurec_datascience/data
mkdir -p ~/zhihurec_datascience/data_backup

# 2. 使用rsync从原服务器拷贝
rsync -avz --progress \
    用户名@原服务器IP:/home/kehe/data-science/data/ \
    ~/zhihurec_datascience/data/

rsync -avz --progress \
    用户名@原服务器IP:/home/kehe/data-science/data_backup/ \
    ~/zhihurec_datascience/data_backup/

# 3. 验证数据完整性
ls -lh ~/zhihurec_datascience/data/
ls -lh ~/zhihurec_datascience/data_backup/
```

**选项2：从百度云盘或其他存储下载**

```bash
# 1. 下载到新服务器
# 使用wget下载
wget -O data.zip "百度云盘分享链接"

# 或使用curl
curl -o data.zip "百度云盘分享链接"

# 2. 解压
unzip data.zip -d ~/zhihurec_datascience/

# 3. 验证
ls -lh ~/zhihurec_datascience/data/
```

### 4.3 从GitHub拉取最新代码

```bash
# 确保在项目根目录
cd ~/zhihurec_datascience

# 查看远程仓库
git remote -v

# 拉取最新代码
git pull origin master

# 查看最新提交
git log --oneline -5
```

### 4.4 创建requirements.txt

```bash
# 创建依赖文件
cat > requirements.txt << 'EOF'
numpy>=1.24.0
pandas>=2.0.0
matplotlib>=3.7.0
seaborn>=0.12.0
statsmodels>=0.14.0
scipy>=1.10.0
EOF

# 安装依赖
pip install -r requirements.txt

# 提交到GitHub
git add requirements.txt
git commit -m "添加requirements.txt"
git push origin master
```

### 4.5 运行测试

```bash
# 激活环境
conda activate data

# 创建输出目录
mkdir -p ~/zhihurec_datascience/output
mkdir -p ~/zhihurec_datascience/output/figures

# 运行数据预处理测试
python src/step1_data_preprocessing.py

# 检查输出
ls -lh ~/zhihurec_datascience/output/
head -5 ~/zhihurec_datascience/output/author_traffic.csv

# 运行机制1分析测试
python src/step2_mechanism1_analysis.py

# 检查结果
cat ~/zhihurec_datascience/output/mechanism1_results.csv
```

---

## 五、常见问题与解决方案

### 5.1 GitHub推送问题

**问题1：推送失败 - "Authentication failed"**

```bash
# 解决方案1：使用Personal Access Token
# 1. 生成token（参考2.4节）
# 2. 使用token代替密码
git push -u origin master
# Username: 您的用户名
# Password: 粘贴token

# 解决方案2：配置SSH密钥
# 1. 生成SSH密钥
ssh-keygen -t ed25519 -C "您的邮箱"

# 2. 复制公钥到GitHub
cat ~/.ssh/id_ed25519.pub
# 访问 https://github.com/settings/keys 添加

# 3. 修改远程仓库URL为SSH
git remote set-url origin git@github.com:用户名/zhihurec_datascience.git

# 4. 推送（无需密码）
git push -u origin master
```

**问题2：推送失败 - "error: src refspec master does not match any"**

```bash
# 解决方案：检查是否有提交
git log
# 如果没有提交：
git commit -m "首次提交"

# 然后再次推送
git push -u origin master
```

**问题3：推送失败 - "failed to push some refs"**

```bash
# 解决方案：强制推送（谨慎使用）
git push -f origin master

# 或先拉取远程更改
git pull origin master --allow-unrelated-histories
git push -u origin master
```

### 5.2 2卡GPU问题

**问题1：显存不足 - "Out of Memory"**

```python
# 解决方案：减少批处理大小
# 修改 batch_size 从 50_000_000 到 25_000_000
batch_size = 25_000_000

# 或使用分批加载策略（参考3.2节策略1）
```

**问题2：cuDF安装失败**

```bash
# 解决方案1：检查CUDA版本
nvidia-smi | grep "CUDA Version"

# 解决方案2：使用对应版本的cuDF
# CUDA 11.x
conda install -c rapidsai -c nvidia cudf=23.* cuda-version=11.*

# CUDA 12.x
conda install -c rapidsai -c nvidia cudf=24.* cuda-version=12.*

# 解决方案3：使用pip安装（如果conda失败）
pip install cudf-cu12 --extra-index-url https://pypi.nvidia.com
```

**问题3：计算速度比预期慢**

```python
# 解决方案：启用GPU加速
# 1. 检查GPU是否被使用
nvidia-smi

# 2. 指定使用的GPU
import os
os.environ['CUDA_VISIBLE_DEVICES'] = '0,1'

# 3. 使用dask_cudf自动并行
import dask_cudf
# 参考3.2节策略2
```

**问题4：pandas比cuDF快（异常情况）**

```python
# 解决方案：检查数据类型
# cuDF对某些数据类型支持不佳

# 1. 转换为兼容类型
df['column'] = df['column'].astype('float32')

# 2. 使用pandas作为fallback
try:
    import cudf
    df_gpu = cudf.from_pandas(df_pandas)
    result = process_gpu(df_gpu)
except Exception as e:
    print(f"cuDF失败，使用pandas: {e}")
    result = process_cpu(df_pandas)
```

### 5.3 数据迁移问题

**问题1：rsync失败 - "Connection refused"**

```bash
# 解决方案：检查网络和权限
# 1. 测试网络连通性
ping 原服务器IP

# 2. 测试SSH连接
ssh 用户名@原服务器IP

# 3. 检查防火墙
# 在原服务器上：
sudo ufw allow 22
# 或检查防火墙状态
sudo ufw status
```

**问题2：数据损坏或不完整**

```bash
# 解决方案：验证数据完整性
# 1. 检查文件大小
ls -lh ~/zhihurec_datascience/data/

# 2. 统计行数
wc -l ~/zhihurec_datascience/data/inter_impression.csv
# 应该是 100,000,000+ 行

# 3. 检查CSV格式
head -5 ~/zhihurec_datascience/data/inter_impression.csv

# 4. 重新拷贝损坏的文件
rsync -avz --progress \
    用户名@原服务器IP:/home/kehe/data-science/data/inter_impression.csv \
    ~/zhihurec_datascience/data/
```

---

## 六、迁移检查清单

### 阶段1：GitHub推送（当前服务器）

- [ ] 在GitHub上创建新仓库
- [ ] 生成Personal Access Token
- [ ] 添加远程仓库
- [ ] 执行git add .
- [ ] 执行git commit
- [ ] 执行git push -u origin master
- [ ] 验证GitHub仓库内容
- [ ] 提交requirements.txt到GitHub

### 阶段2：新服务器环境配置

- [ ] 克隆GitHub仓库
- [ ] 创建conda环境
- [ ] 安装基础库
- [ ] 安装cuDF和dask-cudf
- [ ] 验证GPU配置（nvidia-smi）
- [ ] 创建输出目录
- [ ] 运行测试脚本

### 阶段3：数据迁移

- [ ] 选择迁移方案（rsync或云盘下载）
- [ ] 拷贝data文件夹
- [ ] 拷贝data_backup文件夹
- [ ] 验证数据完整性（行数、文件大小）
- [ ] 测试数据读取

### 阶段4：代码优化

- [ ] 更新step1_data_preprocessing.py（2卡优化版）
- [ ] 更新step2_mechanism1_analysis.py（2卡优化版）
- [ ] 更新其他步骤脚本
- [ ] 测试所有脚本
- [ ] 性能对比（记录时间）

### 阶段5：完整运行

- [ ] 运行步骤1：数据预处理
- [ ] 运行步骤2：机制1分析
- [ ] 运行步骤3：机制2分析
- [ ] 运行步骤4：机制3分析
- [ ] 运行步骤5：稳健性检验
- [ ] 运行步骤6：图表制作
- [ ] 运行步骤7-8：报告撰写
- [ ] 验证所有输出文件
- [ ] 提交新代码到GitHub

---

## 七、总结与建议

### 7.1 关键要点

1. **GitHub推送是关键**：
   - 代码和结果推送到GitHub
   - 新服务器直接克隆即可
   - 避免"搬家"的麻烦

2. **2卡优化方案**：
   - 显存减少50%，但仍然充足
   - 需要调整并行策略（4片→2片）
   - 使用分批处理避免显存溢出
   - 混合计算（GPU+CPU）提高效率

3. **数据迁移**：
   - 优先使用rsync（快速可靠）
   - 备选方案：云盘下载
   - 务必验证数据完整性

### 7.2 时间调整

| 任务 | 原计划（4卡） | 调整后（2卡） | 增加时间 |
|------|---------------|---------------|---------|
| 数据预处理 | 2小时 | 3小时 | +1小时 |
| 机制1分析 | 3小时 | 4.5小时 | +1.5小时 |
| 机制2分析 | 3小时 | 4.5小时 | +1.5小时 |
| 机制3分析 | 2小时 | 3小时 | +1小时 |
| 稳健性检验 | 2小时 | 3小时 | +1小时 |
| 图表制作 | 4小时 | 5小时 | +1小时 |
| 报告撰写 | 8小时 | 8小时 | +0小时 |
| **总计** | **24小时** | **31小时** | **+7小时** |

**建议**：预留8小时缓冲（原计划6小时），总时间约39小时（1.6天）

### 7.3 风险与应对

| 风险 | 概率 | 应对方案 |
|------|------|---------|
| GitHub推送失败 | 低 | 使用token或SSH密钥 |
| cuDF安装失败 | 中 | 使用pip安装或fallback到pandas |
| 显存不足 | 中 | 减少批处理大小 |
| 数据迁移失败 | 低 | 使用云盘备份 |
| 时间超期 | 中 | 优先核心步骤，简化补充内容 |

### 7.4 最终建议

**立即行动**：
1. ✅ **当前服务器**：推送代码到GitHub（30分钟）
2. ✅ **新服务器**：克隆仓库并配置环境（1小时）
3. ✅ **数据迁移**：拷贝data文件夹（2-4小时）
4. ✅ **代码优化**：调整2卡并行策略（1小时）
5. ✅ **开始运行**：按调整后的时间表执行（31小时）

**成功标准**：
- 代码和结果在GitHub上
- 新服务器环境配置完成
- 数据完整迁移（1亿条记录）
- 所有脚本在2卡上正常运行
- 最终产出：10个数据文件、10张图表、2个报告

---

**文档创建时间**：2025-12-29  
**作者**：Heke  
**文档版本**：v1.0（2卡服务器迁移版）

---

## 附录：快速参考

### A. 常用命令速查

```bash
# Git命令
git status                    # 查看状态
git add .                     # 添加所有文件
git commit -m "message"        # 提交
git push -u origin master     # 推送
git pull origin master          # 拉取

# Conda命令
conda create -n data python=3.12   # 创建环境
conda activate data                  # 激活环境
conda install cudf                  # 安装cuDF
conda list                       # 查看已安装包

# GPU命令
nvidia-smi                     # 查看GPU状态
CUDA_VISIBLE_DEVICES=0,1 python script.py  # 指定GPU

# 数据命令
wc -l file.csv                 # 统计行数
head -5 file.csv               # 查看前5行
ls -lh file.csv               # 查看文件大小
```

### B. 联系方式与支持

- GitHub Issues：https://github.com/您的用户名/zhihurec_datascience/issues
- Email：您的邮箱
- 文档位置：`zhihurec_datascience/数据科学导论_期末大作业/服务器迁移指南_GitHub推送与2卡优化.md`
