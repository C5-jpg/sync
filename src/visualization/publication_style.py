"""
顶刊级可视化样式模块

用于生成符合Nature/Science/PNAS标准的学术图表

作者：Heke
日期：2025-12-28
"""

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
from pathlib import Path

# ============================================================================
# 配色方案
# ============================================================================

# 方案A：Nature/Science风格（冷色调）
COLORS_NATURE = {
    'primary': '#0072B2',      # Nature蓝
    'secondary': '#009E73',    # Nature绿
    'accent': '#D55E00',       # Nature橙
    'neutral': '#56B4E9',      # Nature青
    'cutoff': '#E64B35',       # 断点红色
    'fill': '#F0F0F0',        # 背景填充
    'grid': '#D0D0D0',        # 网格线
    'text': '#000000',          # 文本颜色
    'ci': '#0072B2',           # 置信区间
    'bar1': '#0072B2',         # 柱状图颜色1
    'bar2': '#009E73',         # 柱状图颜色2
    'bar3': '#D55E00',         # 柱状图颜色3
    'bar4': '#CC79A7',         # 柱状图颜色4
}

# 方案B：Economic/PNAS风格（学术经典）
COLORS_PNAS = {
    'primary': '#1f77b4',      # 经典蓝
    'secondary': '#ff7f0e',    # 经典橙
    'tertiary': '#2ca02c',     # 经典绿
    'quaternary': '#d62728',   # 经典红
    'cutoff': '#9467bd',       # 紫色断点
    'fill': '#F8F9FA9',        # 浅灰背景
    'grid': '#E9ECEF',         # 网格线
    'text': '#212529',          # 深灰文本
    'ci': '#1f77b4',           # 蓝色置信区间
    'bar1': '#1f77b4',
    'bar2': '#ff7f0e',
    'bar3': '#2ca02c',
    'bar4': '#d62728',
}

# 方案C：Viridis（现代渐变，色盲友好）
COLORS_VIRIDIS = {
    'primary': '#440154',
    'secondary': '#3b528b',
    'tertiary': '#21918c',
    'cutoff': '#fde725',
    'fill': '#FAFAFA',
    'grid': '#E0E0E0',
    'text': '#000000',
}

# 默认使用Nature配色
COLORS = COLORS_NATURE

# ============================================================================
# 字体配置
# ============================================================================

def setup_publication_font():
    """
    配置顶刊级中文字体
    
    优先级：
    1. Noto Sans CJK SC (最佳选择，完整支持中英文)
    2. Source Han Sans SC (思源黑体，高质量)
    3. PingFang SC (苹果系统)
    4. Microsoft YaHei UI (Windows)
    5. Droid Sans Fallback (Android) + DejaVu Sans (英文数字）
    """
    # 尝试找到支持中文的字体（按优先级排序）
    chinese_fonts = [
        'Noto Sans CJK SC',        # 最佳选择（系统自带，完整支持中英文）
        'Noto Sans CJK TC',        # 繁体中文
        'Source Han Sans SC',       # 思源黑体
        'PingFang SC',           # 苹方黑体
        'Microsoft YaHei UI',     # 微软雅黑
        'SimHei',               # 黑体
    ]
    
    # 英文字体（补充数字和英文）
    english_fonts = [
        'DejaVu Sans',          # 完整支持英文和数字
        'Arial',                # 经典英文字体
        'Helvetica',            # Mac系统英文字体
    ]
    
    # 获取系统所有可用字体
    available_fonts = set([f.name for f in fm.fontManager.ttflist])
    
    # 找到第一个可用的中文字体
    selected_chinese = None
    for font in chinese_fonts:
        if font in available_fonts:
            selected_chinese = font
            break
    
    # 找到第一个可用的英文字体
    selected_english = None
    for font in english_fonts:
        if font in available_fonts:
            selected_english = font
            break
    
    if selected_chinese:
        # Noto Sans CJK SC已包含完整英文字符，无需额外英文字体
        if 'Noto Sans CJK' in selected_chinese or 'Noto Sans' in selected_chinese:
            font_list = [selected_chinese]
            print(f"✓ 顶刊字体配置: {selected_chinese} (完整中英文支持)")
        else:
            # 其他中文字体需要补充英文字体
            if selected_english:
                font_list = [selected_chinese, selected_english, 'DejaVu Sans']
                print(f"✓ 顶刊字体配置: 中文={selected_chinese}, 英文={selected_english}")
            else:
                font_list = [selected_chinese, 'DejaVu Sans']
                print(f"✓ 顶刊字体配置: {selected_chinese} (仅中文)")
    else:
        print("⚠ 未找到中文字体，使用默认字体")
        font_list = ['DejaVu Sans', 'Arial']
    
    # 配置matplotlib（顶刊级标准）
    plt.rcParams['font.family'] = ['sans-serif']
    plt.rcParams['font.sans-serif'] = font_list
    plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
    plt.rcParams['mathtext.fontset'] = 'dejavusans'
    plt.rcParams['mathtext.default'] = 'it'
    
    return selected_chinese

def setup_publication_style(style='nature', dpi=600):
    """
    配置顶刊级全局样式
    
    Parameters:
    -----------
    style : str, default='nature'
        配色方案：'nature', 'pnas', 'viridis'
    dpi : int, default=600
        图像分辨率（DPI）
    """
    global COLORS
    
    # 选择配色方案
    if style == 'nature':
        COLORS = COLORS_NATURE
    elif style == 'pnas':
        COLORS = COLORS_PNAS
    elif style == 'viridis':
        COLORS = COLORS_VIRIDIS
    else:
        print(f"⚠ 未知的样式: {style}, 使用nature")
        COLORS = COLORS_NATURE
    
    # 配置中文字体
    setup_publication_font()
    
    # ========== 关键配置：强制使用文本而非路径 ==========
    # 防止matplotlib将中文转换成矢量路径
    plt.rcParams['text.usetex'] = False
    plt.rcParams['svg.fonttype'] = 'none'  # 强制使用文本，不转为路径
    plt.rcParams['axes.unicode_minus'] = False
    # =====================================================
    
    # 顶刊级全局配置
    plt.rcParams.update({
        # 图像质量
        'figure.dpi': dpi,              # 超高分辨率
        'savefig.dpi': dpi,
        'savefig.bbox': 'tight',
        'savefig.transparent': False,
        
        # 字体大小
        'font.size': 10,                # 基础字体大小
        'axes.titlesize': 14,           # 标题字号
        'axes.labelsize': 12,            # 坐标轴标签字号
        'xtick.labelsize': 10,          # x轴刻度字号
        'ytick.labelsize': 10,          # y轴刻度字号
        'legend.fontsize': 10,           # 图例字号
        
        # 线条样式
        'lines.linewidth': 2.5,          # 线条粗细
        'lines.markersize': 8,           # 标记大小
        'lines.markeredgewidth': 1.5,     # 标记边框宽度
        'patch.linewidth': 2.0,          # 补丁线宽
        'axes.linewidth': 1.5,          # 坐标轴线宽
        
        # 网格和边框
        'grid.alpha': 0.3,             # 网格透明度
        'grid.linewidth': 0.8,          # 网格线宽
        'grid.linestyle': '-',           # 网格线样式
        'axes.spines.top': False,          # 隐藏顶部边框
        'axes.spines.right': False,         # 隐藏右侧边框
        'axes.edgecolor': COLORS['grid'],
        
        # 图形样式
        'figure.facecolor': 'white',
        'axes.facecolor': 'white',
        'text.color': COLORS['text'],
        'axes.labelcolor': COLORS['text'],
        'xtick.color': COLORS['text'],
        'ytick.color': COLORS['text'],
        
        # 图例样式
        'legend.frameon': True,
        'legend.framealpha': 0.9,
        'legend.facecolor': 'white',
        'legend.edgecolor': COLORS['grid'],
        'legend.fancybox': True,
        'legend.shadow': True,
    })
    
    print(f"✓ 顶刊样式配置完成 (风格: {style}, DPI: {dpi})")
    
    return COLORS

# ============================================================================
# 辅助函数
# ============================================================================

def optimize_figure_size(nrows=1, ncols=1, width=None, height=None):
    """
    优化图形尺寸
    
    Parameters:
    -----------
    nrows, ncols : int
        子图行数和列数
    width, height : float, optional
        自定义宽度和高度（英寸）
    
    Returns:
    --------
    figsize : tuple
        (width, height) in inches
    """
    if width is None and height is None:
        # 自动计算
        if nrows == 1 and ncols == 1:
            figsize = (8, 6)
        elif nrows == 1 and ncols == 2:
            figsize = (12, 6)
        elif nrows == 2 and ncols == 2:
            figsize = (16, 12)
        else:
            # 默认比例
            width = 6 * ncols
            height = 5 * nrows
            figsize = (width, height)
    else:
        figsize = (width, height)
    
    return figsize

def adjust_subplot_spacing(fig):
    """
    优化子图间距
    
    Parameters:
    -----------
    fig : matplotlib.figure.Figure
    """
    fig.subplots_adjust(
        left=0.08,      # 左边距
        right=0.95,     # 右边距
        bottom=0.10,    # 下边距（给x轴标签留空间）
        top=0.92,       # 上边距（给标题留空间）
        wspace=0.25,    # 子图水平间距
        hspace=0.30,    # 子图垂直间距
    )

def add_stat_annotation(ax, x, y, text, color=None, fontsize=9):
    """
    添加统计注释
    
    Parameters:
    -----------
    ax : matplotlib.axes.Axes
    x, y : float
        注释位置
    text : str
        注释内容（如 p < 0.001 ***）
    color : str, optional
        文本颜色
    fontsize : int, optional
        字体大小
    """
    if color is None:
        color = COLORS['text']
    
    ax.text(
        x, y, text,
        fontsize=fontsize,
        color=color,
        bbox=dict(
            boxstyle='round,pad=0.5',
            facecolor='white',
            edgecolor=COLORS['grid'],
            alpha=0.9,
            linewidth=1.0
        ),
        ha='center',
        va='center'
    )

def save_figure(fig, filename, formats=['png', 'pdf']):
    """
    保存图形（多格式）
    
    Parameters:
    -----------
    fig : matplotlib.figure.Figure
    filename : str
        文件名（不含扩展名）
    formats : list
        输出格式列表
    """
    for fmt in formats:
        output_path = Path(f"output/rdd_figures/{filename}.{fmt}")
        fig.savefig(
            output_path,
            dpi=plt.rcParams['figure.dpi'],
            bbox_inches='tight',
            facecolor='white',
            edgecolor='none'
        )
        print(f"  - 保存: {output_path.name} ({fmt.upper()})")

# ============================================================================
# 图表美化函数
# ============================================================================

def beautify_scatter(ax, s=20, alpha=0.6, edgecolor='white', linewidth=0.5):
    """
    美化散点图
    
    Parameters:
    -----------
    ax : matplotlib.axes.Axes
    s : float
        点大小
    alpha : float
        透明度
    edgecolor : str
        边框颜色
    linewidth : float
        边框线宽
    """
    # 设置散点样式
    for collection in ax.collections:
        collection.set_sizes([s])
        collection.set_alpha(alpha)
        collection.set_edgecolor(edgecolor)
        collection.set_linewidth(linewidth)

def beautify_line(ax, linewidth=2.5, markersize=8, markeredgecolor='white', markeredgewidth=1.5):
    """
    美化折线图
    
    Parameters:
    -----------
    ax : matplotlib.axes.Axes
    linewidth : float
        线条粗细
    markersize : float
        标记大小
    markeredgecolor : str
        标记边框颜色
    markeredgewidth : float
        标记边框线宽
    """
    for line in ax.get_lines():
        line.set_linewidth(linewidth)
        if line.get_marker() != 'None':
            line.set_markersize(markersize)
            line.set_markeredgecolor(markeredgecolor)
            line.set_markeredgewidth(markeredgewidth)

def beautify_errorbar(ax, markersize=8, capsize=6, capthick=2, elinewidth=2.5, zorder=3):
    """
    美化误差条图
    
    Parameters:
    -----------
    ax : matplotlib.axes.Axes
    markersize : float
        标记大小
    capsize : float
        端帽宽度
    capthick : float
        端帽粗细
    elinewidth : float
        误差线宽度
    zorder : int
        图层顺序
    """
    for container in ax.containers:
        for child in container.get_children():
            if isinstance(child, plt.matplotlib.container.ErrorbarContainer):
                # 调整误差条样式
                pass  # matplotlib的误差条样式需要在创建时设置

def beautify_boxplot(ax, alpha=0.7, linewidth=1.5):
    """
    美化箱线图
    
    Parameters:
    -----------
    ax : matplotlib.axes.Axes
    alpha : float
        填充透明度
    linewidth : float
        线条粗细
    """
    for box in ax.artists:
        box.set_alpha(alpha)
        box.set_linewidth(linewidth)
    
    for whisker in ax.lines:
        whisker.set_linewidth(linewidth)
        whisker.set_color(COLORS['text'])

def add_cutoff_line(ax, cutoff_value, label='断点', color=None, linestyle='--', linewidth=2.0):
    """
    添加断点线
    
    Parameters:
    -----------
    ax : matplotlib.axes.Axes
    cutoff_value : float
        断点位置
    label : str
        标签
    color : str, optional
        线条颜色
    linestyle : str
        线条样式
    linewidth : float
        线条粗细
    """
    if color is None:
        color = COLORS['cutoff']
    
    ax.axvline(
        cutoff_value,
        color=color,
        linestyle=linestyle,
        linewidth=linewidth,
        label=label,
        alpha=0.8,
        zorder=5
    )

def format_axis_labels(ax, xlabel=None, ylabel=None, title=None, fontsize_title=14, fontsize_label=12):
    """
    格式化坐标轴标签
    
    Parameters:
    -----------
    ax : matplotlib.axes.Axes
    xlabel, ylabel, title : str, optional
        标签和标题
    fontsize_title : int
        标题字号
    fontsize_label : int
        标签字号
    """
    if xlabel is not None:
        ax.set_xlabel(xlabel, fontsize=fontsize_label)
    if ylabel is not None:
        ax.set_ylabel(ylabel, fontsize=fontsize_label)
    if title is not None:
        ax.set_title(title, fontsize=fontsize_title, fontweight='bold', pad=10)

def optimize_legend(ax, loc='best', ncol=1, fontsize=10):
    """
    优化图例
    
    Parameters:
    -----------
    ax : matplotlib.axes.Axes
    loc : str
        位置：'best', 'upper right', 'lower left'等
    ncol : int
        列数
    fontsize : int
        字体大小
    """
    legend = ax.legend(
        loc=loc,
        ncol=ncol,
        fontsize=fontsize,
        frameon=True,
        framealpha=0.9,
        facecolor='white',
        edgecolor=COLORS['grid'],
        fancybox=True,
        shadow=True,
        handlelength=1.5,
        handletextpad=0.5,
        borderaxespad=0.5
    )
    return legend

# ============================================================================
# 测试代码
# ============================================================================

if __name__ == "__main__":
    # 测试样式配置
    print("=" * 80)
    print("顶刊可视化样式模块测试")
    print("=" * 80)
    
    # 测试不同配色方案
    for style in ['nature', 'pnas', 'viridis']:
        print(f"\n测试风格: {style}")
        colors = setup_publication_style(style=style, dpi=300)
        print(f"  主要色: {colors['primary']}")
        print(f"  次要色: {colors['secondary']}")
        print(f"  断点色: {colors['cutoff']}")
    
    # 测试绘图
    fig, ax = plt.subplots(figsize=optimize_figure_size())
    x = np.linspace(0, 10, 100)
    y1 = np.sin(x)
    y2 = np.cos(x)
    
    ax.plot(x, y1, linewidth=2.5, label='正弦函数', color=COLORS['primary'])
    ax.plot(x, y2, linewidth=2.5, label='余弦函数', color=COLORS['secondary'])
    ax.axvline(5, color=COLORS['cutoff'], linestyle='--', linewidth=2, label='断点')
    
    format_axis_labels(ax, xlabel='X轴', ylabel='Y轴', title='顶刊样式测试')
    optimize_legend(ax, loc='best')
    
    save_figure(fig, 'publication_style_test')
    print("\n✓ 样式测试图片已保存")
