"""
中文字体配置模块

用于解决matplotlib中文显示问题
"""

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

def setup_chinese_font():
    """
    设置matplotlib的中文字体
    
    策略：
    1. 优先使用Noto Sans CJK (完整支持中英文)
    2. 使用Droid Sans Fallback + DejaVu Sans组合
    3. 最后使用Droid Sans Fallback
    """
    # 尝试找到支持中文的字体
    chinese_fonts = [
        'Noto Sans CJK SC',  # 最佳选择，完整支持中英文
        'WenQuanYi Micro Hei',
        'WenQuanYi Zen Hei',
        'Droid Sans Fallback',  # 系统自带，支持中文
        'SimHei',
        'SimKai',
        'AR PL UMing CN',
        'AR PL UKai CN'
    ]
    
    # 获取系统所有可用字体
    available_fonts = set([f.name for f in fm.fontManager.ttflist])
    
    # 找到第一个可用的中文字体
    selected_font = None
    for font in chinese_fonts:
        if font in available_fonts:
            selected_font = font
            break
    
    if selected_font:
        print(f"✓ 使用中文字体: {selected_font}")
        
        # 如果是Droid Sans Fallback，添加DejaVu Sans作为英文备用
        if selected_font == 'Droid Sans Fallback':
            font_list = ['DejaVu Sans', selected_font]
        else:
            font_list = [selected_font]
    else:
        print("⚠ 未找到中文字体，使用默认字体")
        font_list = ['DejaVu Sans']
    
    # 配置matplotlib
    plt.rcParams['font.sans-serif'] = font_list
    plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
    plt.rcParams['font.family'] = ['sans-serif']
    
    return selected_font

def get_font_path(font_name=None):
    """
    获取字体文件路径
    
    Parameters:
    -----------
    font_name : str, optional
        字体名称，如果为None则使用默认的中文字体
    
    Returns:
    --------
    str : 字体文件路径
    """
    if font_name is None:
        font_name = 'Droid Sans Fallback'
    
    fonts = [f for f in fm.fontManager.ttflist if f.name == font_name]
    if fonts:
        return fonts[0].fname
    else:
        return None

# 自动配置
if __name__ == "__main__":
    font = setup_chinese_font()
    print(f"当前字体: {font}")
    
    # 测试绘图
    import numpy as np
    fig, ax = plt.subplots(figsize=(8, 6))
    x = np.linspace(0, 2*np.pi, 100)
    y = np.sin(x)
    ax.plot(x, y, label='正弦函数')
    ax.set_xlabel('横轴')
    ax.set_ylabel('纵轴')
    ax.set_title('中文字体测试')
    ax.legend()
    plt.savefig('output/font_test.png', dpi=150, bbox_inches='tight')
    print("✓ 字体测试图片已保存: output/font_test.png")
