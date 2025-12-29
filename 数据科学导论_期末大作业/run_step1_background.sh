#!/bin/bash
# 后台运行CTR计算脚本

cd "$(dirname "$0")"

# 激活conda环境
source ~/miniconda3/etc/profile.d/conda.sh
conda activate data

# 运行CTR计算（后台）
nohup python step1_calculate_ctr_v2.py > logs/step1_ctr.log 2>&1 &
PID=$!

echo "=========================================="
echo "CTR计算已在后台启动"
echo "=========================================="
echo "进程PID: $PID"
echo ""
echo "查看实时进度:"
echo "  tail -f logs/step1_ctr.log"
echo ""
echo "检查进程状态:"
echo "  ps aux | grep step1_calculate_ctr_v2"
echo ""
echo "停止进程:"
echo "  kill $PID"
echo "=========================================="

# 保存PID到文件
echo $PID > logs/step1.pid

echo "PID已保存到: logs/step1.pid"
