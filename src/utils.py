import os
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import font_manager

# --- Path Configuration ---
# Use relative paths from the project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
FIGURES_DIR = os.path.join(PROJECT_ROOT, 'figures')

def get_data_path(filename):
    """Returns the absolute path for a data file."""
    return os.path.join(DATA_DIR, filename)

def get_figure_path(filename):
    """Returns the absolute path for a figure file."""
    return os.path.join(FIGURES_DIR, filename)

# --- Visualization Configuration ---
def setup_plotting_style():
    """
    Configures Matplotlib/Seaborn for publication-quality figures 
    with Chinese character support.
    """
    # 1. Basic Style
    sns.set_theme(style="whitegrid", context="paper", font_scale=1.2)
    
    # 2. Font Configuration for Chinese Support
    # Try to find Noto Sans CJK SC or similar
    font_candidates = ["Noto Sans CJK SC", "SimHei", "Microsoft YaHei", "WenQuanYi Micro Hei"]
    
    # Force load known font path if available (specific to this environment)
    known_font_path = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    if os.path.exists(known_font_path):
        try:
            font_manager.fontManager.addfont(known_font_path)
            prop = font_manager.FontProperties(fname=known_font_path)
            plt.rcParams['font.family'] = 'sans-serif'
            plt.rcParams['font.sans-serif'] = [prop.get_name()]
            print(f"Successfully loaded font from {known_font_path}, family name: {prop.get_name()}")
            return
        except Exception as e:
            print(f"Failed to load font from {known_font_path}: {e}")

    available_fonts = set([f.name for f in font_manager.fontManager.ttflist])
    
    chosen_font = None
    for font in font_candidates:
        if font in available_fonts:
            chosen_font = font
            break
            
    # If not found in ttflist, try to force it if we know it exists (like from fc-list)
    # The user environment has 'Noto Sans CJK SC', so let's prefer that explicit family name
    if not chosen_font:
         # Fallback logic: check specific system paths if needed, or just set the family
         # For this environment, we know 'Noto Sans CJK SC' is there.
         chosen_font = 'Noto Sans CJK SC'

    plt.rcParams['font.family'] = ['sans-serif']
    plt.rcParams['font.sans-serif'] = [chosen_font] + plt.rcParams['font.sans-serif']
    
    # Fix minus sign display
    plt.rcParams['axes.unicode_minus'] = False
    
    # 3. High-Quality Output Settings
    plt.rcParams['figure.dpi'] = 300
    plt.rcParams['savefig.dpi'] = 300
    plt.rcParams['savefig.bbox'] = 'tight'
    
    # 4. Color Palette
    # Use a sophisticated palette suitable for academic papers
    sns.set_palette("deep")

def save_figure(fig, filename):
    """Saves the figure to the figures directory."""
    path = get_figure_path(filename)
    print(f"Saving figure to {path}...")
    fig.savefig(path)
    print("Done.")
