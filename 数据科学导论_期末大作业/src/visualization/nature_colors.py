#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Nature Publishing Group官方配色方案
来源：https://www.nature.com/npg/publish/for-authors/figures-and-tables/figure-guidelines
"""

# NPG官方配色方案（8种主要颜色）
NATURE_COLORS = {
    'red': '#E64B35',        # 主要强调色1 - 红色
    'blue': '#4DBBD5',       # 主要强调色2 - 蓝色
    'green': '#00A087',      # 主要强调色3 - 绿色
    'purple': '#3C5488',     # 次要强调色1 - 紫色
    'orange': '#F39B7F',     # 次要强调色2 - 橙色
    'yellow': '#8491B4',     # 次要强调色3 - 黄色
    'pink': '#91D1C2',       # 辅助色 - 粉色
    'gray': '#7E6148',       # 中性色 - 灰色
    'dark_gray': '#666666',   # 次要元素 - 深灰
    'light_gray': '#CCCCCC'    # 网格线 - 浅灰
}

# 按优先级排序的配色列表（用于多组数据）
NATURE_PALETTE = [
    NATURE_COLORS['red'],
    NATURE_COLORS['blue'],
    NATURE_COLORS['green'],
    NATURE_COLORS['purple'],
    NATURE_COLORS['orange'],
    NATURE_COLORS['yellow'],
    NATURE_COLORS['pink']
]

# 配色方案字典（用于特定场景）
NATURE_SCHEMES = {
    'default': NATURE_PALETTE,
    'binary': [NATURE_COLORS['blue'], NATURE_COLORS['red']],
    'sequential': [NATURE_COLORS['light_gray'], NATURE_COLORS['blue'], NATURE_COLORS['purple']],
    'diverging': [NATURE_COLORS['blue'], NATURE_COLORS['gray'], NATURE_COLORS['red']],
    'contrast': [NATURE_COLORS['red'], NATURE_COLORS['blue'], NATURE_COLORS['green'],
                 NATURE_COLORS['purple'], NATURE_COLORS['orange']]
}

# 辅助函数
def get_color(index, scheme='default'):
    """根据索引获取颜色"""
    if scheme in NATURE_SCHEMES:
        palette = NATURE_SCHEMES[scheme]
        return palette[index % len(palette)]
    else:
        return NATURE_PALETTE[index % len(NATURE_PALETTE)]

def get_n_colors(n, scheme='default'):
    """获取n个颜色"""
    if scheme in NATURE_SCHEMES:
        palette = NATURE_SCHEMES[scheme]
        return [palette[i % len(palette)] for i in range(n)]
    else:
        return [NATURE_PALETTE[i % len(NATURE_PALETTE)] for i in range(n)]

if __name__ == '__main__':
    # 测试打印
    print("Nature Publishing Group 配色方案")
    print("=" * 50)
    for name, color in NATURE_COLORS.items():
        print(f"{name:15s}: {color}")
    print("\n调色板（用于多组数据）:")
    for i, color in enumerate(NATURE_PALETTE):
        print(f"  Color {i+1}: {color}")
