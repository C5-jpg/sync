#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
批量生成所有Nature风格图表
"""

import os
import sys
import subprocess
from datetime import datetime

# 要生成的图表列表
FIGURES = [
    'fig1_threshold_overview.py',
    'fig2_type_distribution.py',
    # 后续添加更多图表
]

def main():
    """
    批量生成所有图表
    """
    print("=" * 70)
    print("批量生成Nature风格图表")
    print("=" * 70)
    
    # 记录开始时间
    start_time = datetime.now()
    print(f"\n开始时间: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 获取脚本目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 创建输出目录
    output_dirs = [
        'output/figures/svg',
        'output/figures/png'
    ]
    
    print("\n创建输出目录...")
    for d in output_dirs:
        os.makedirs(os.path.join(script_dir, '../../', d), exist_ok=True)
        print(f"  ✓ {d}")
    
    # 统计
    success_count = 0
    fail_count = 0
    
    # 生成每个图表
    print(f"\n开始生成 {len(FIGURES)} 个图表...")
    print("=" * 70)
    
    for i, fig_script in enumerate(FIGURES, 1):
        print(f"\n[{i}/{len(FIGURES)}] 正在生成: {fig_script}")
        
        # 构建完整路径
        script_path = os.path.join(script_dir, fig_script)
        
        # 检查脚本是否存在
        if not os.path.exists(script_path):
            print(f"  ✗ 脚本不存在: {script_path}")
            fail_count += 1
            continue
        
        try:
            # 运行脚本
            result = subprocess.run(
                ['python', script_path],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0:
                print(f"  ✓ 成功")
                success_count += 1
                # 打印关键输出
                if result.stdout:
                    for line in result.stdout.split('\n'):
                        if '保存' in line or 'SVG' in line or 'PNG' in line:
                            print(f"    {line}")
            else:
                print(f"  ✗ 失败 (返回码: {result.returncode})")
                print(f"    错误: {result.stderr}")
                fail_count += 1
                
        except subprocess.TimeoutExpired:
            print(f"  ✗ 超时 (60秒)")
            fail_count += 1
        except Exception as e:
            print(f"  ✗ 异常: {e}")
            fail_count += 1
    
    # 记录结束时间
    end_time = datetime.now()
    duration = end_time - start_time
    
    # 打印总结
    print("\n" + "=" * 70)
    print("生成完成！")
    print("=" * 70)
    print(f"\n结束时间: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"总耗时: {duration}")
    print(f"\n统计:")
    print(f"  总数: {len(FIGURES)}")
    print(f"  成功: {success_count} ✓")
    print(f"  失败: {fail_count} ✗")
    print(f"  成功率: {success_count/len(FIGURES)*100:.1f}%")
    
    # 列出生成的文件
    print(f"\n输出文件:")
    for d in output_dirs:
        dir_path = os.path.join(script_dir, '../../', d)
        if os.path.exists(dir_path):
            files = [f for f in os.listdir(dir_path) if f.endswith(('.png', '.svg'))]
            print(f"  {d}/: {len(files)} 个文件")
    
    print("\n" + "=" * 70)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
