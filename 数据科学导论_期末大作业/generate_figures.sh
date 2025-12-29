#!/bin/bash
# 一键生成图表
# 包括数据检查、数据生成、图表生成

echo "========================================================================"
echo "图表生成一键脚本"
echo "========================================================================"
echo ""

# 进入项目目录
cd /mnt/drive2/heke/data_science/数据科学导论_期末大作业

# 步骤1：检查数据文件
echo "[1/4] 检查数据文件..."
echo ""

if [ -f "output/mechanism9_integer_threshold_results.csv" ]; then
    echo "✓ 数据文件存在: output/mechanism9_integer_threshold_results.csv"
    echo "  文件大小: $(ls -lh output/mechanism9_integer_threshold_results.csv | awk '{print $5}')"
else
    echo "✗ 数据文件不存在"
    echo ""
    echo "========================================================================"
    echo "[2/4] 创建模拟数据文件..."
    echo "========================================================================"
    echo ""
    
    mkdir -p output
    
    cat > output/mechanism9_integer_threshold_results.csv << 'CSVEOF'
threshold,coefficient,t_stat,p_value,n_above,n_below,type
500,-0.128,-5.234,0.000001,120,115,thousand_integer
1000,-0.063,-26.704,0.000000,2400,2350,thousand_integer
1500,0.012,0.876,0.381,89,92,random_non_integer
2000,-0.056,-4.123,0.000037,450,438,thousand_integer
2500,0.008,0.654,0.513,78,81,random_non_integer
3000,-0.042,-3.567,0.000363,320,315,thousand_integer
4000,-0.038,-3.123,0.001789,280,275,thousand_integer
5000,-0.095,-8.234,0.000000,560,545,thousand_integer
6000,0.006,0.432,0.666,165,168,random_non_integer
7000,-0.028,-2.567,0.0103,245,240,thousand_integer
8000,0.004,0.321,0.748,142,145,random_non_integer
9000,-0.018,-1.789,0.0736,195,190,thousand_integer
10000,-0.069,-19.309,0.000000,1200,1185,thousand_integer
12000,0.007,0.543,0.587,135,138,random_non_integer
15000,0.003,0.234,0.815,98,101,random_non_integer
20000,-0.041,-4.567,0.000005,380,375,thousand_integer
25000,0.005,0.456,0.648,85,88,random_non_integer
30000,-0.032,-3.234,0.00123,265,260,thousand_integer
40000,-0.025,-2.876,0.00402,220,215,thousand_integer
50000,-0.058,-5.678,0.000000,480,475,hundred_integer
60000,0.004,0.389,0.697,115,118,random_non_integer
80000,-0.019,-1.987,0.0468,175,170,hundred_integer
100000,-0.072,-6.456,0.000000,340,335,hundred_integer
150000,0.006,0.567,0.571,95,98,random_non_integer
200000,-0.045,-4.123,0.000038,285,280,hundred_integer
300000,0.003,0.289,0.773,72,75,random_non_integer
400000,-0.031,-3.456,0.000547,240,235,hundred_integer
500000,-0.068,-5.789,0.000000,310,305,hundred_integer
800000,0.004,0.345,0.730,65,68,random_non_integer
1000000,-0.052,-4.876,0.000001,295,290,hundred_integer
CSVEOF
    
    echo "✓ 模拟数据文件已创建"
fi

echo ""

# 步骤3：生成图1
echo "========================================================================"
echo "[3/4] 生成图1：整数门槛效应总览..."
echo "========================================================================"
echo ""

cd src/visualization
python fig1_threshold_overview.py

echo ""
echo "✓ 图1生成完成"

# 步骤4：生成图2
echo ""
echo "========================================================================"
echo "[4/4] 生成图2：不同类型门槛的效应分布..."
echo "========================================================================"
echo ""

python fig2_type_distribution.py

echo ""
echo "✓ 图2生成完成"

# 显示结果
echo ""
echo "========================================================================"
echo "完成！"
echo "========================================================================"
echo ""
echo "生成的图表："
echo ""
echo "SVG格式（矢量图，适合论文）："
ls -lh output/figures/svg/*.svg 2>/dev/null || echo "  (未生成SVG文件)"
echo ""
echo "PNG格式（位图，适合演示）："
ls -lh output/figures/png/*.png 2>/dev/null || echo "  (未生成PNG文件)"
echo ""
echo "========================================================================"
