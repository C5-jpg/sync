#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Figure 1: Overview of Integer Threshold Effects
Shows effect sizes and significance for all thresholds
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Import configuration
from font_config import setup_nature_style
from nature_colors import NATURE_COLORS, NATURE_PALETTE

def create_fig1():
    """
    Create Figure 1: Integer Threshold Effects Overview
    """
    
    print("=" * 60)
    print("Creating Figure 1: Integer Threshold Effects Overview")
    print("=" * 60)
    
    # Set Nature style
    setup_nature_style()
    
    # Read data (use absolute path)
    print("\nReading data...")
    # Go up two levels from src/visualization to project root
    script_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    data_file = os.path.join(script_dir, 'output', 'mechanism9_integer_threshold_results.csv')
    print(f"  Data file: {data_file}")
    df = pd.read_csv(data_file)
    print(f"  Loaded {len(df)} threshold results")
    
    # Rename columns to match expected names
    df['effect'] = df['coefficient']
    df['significant'] = df['p_value'] < 0.05
    df['se'] = df['coefficient'].abs() / df['t_stat'].abs()
    
    # Deduplicate (keep one result per threshold)
    df_unique = df.drop_duplicates(subset=['threshold'], keep='first').copy()
    df_unique = df_unique.sort_values('threshold')
    
    # Create figure
    print("\nCreating figure...")
    fig, ax = plt.subplots(figsize=(7, 4.5))
    
    # Determine colors and markers
    colors = [NATURE_COLORS['red'] if sig else NATURE_COLORS['blue'] 
              for sig in df_unique['significant']]
    markers = ['o' if t in ['symbolic_integer', 'decimal_integer', 'hundred_integer'] else 's'
               for t in df_unique['type']]
    
    # Plot scatter + error bars
    for idx, row in df_unique.iterrows():
        ax.errorbar(row['threshold'], row['effect'], 
                   yerr=row['se'],
                   fmt=markers[idx], 
                   color=colors[idx],
                   markersize=8,
                   capsize=4,
                   capthick=1,
                   linewidth=1.5,
                   alpha=0.8,
                   label=f"Threshold {int(row['threshold'])}" if idx == 0 else "")
    
    # Add zero reference line
    ax.axhline(0, color='black', linestyle='--', linewidth=0.8, alpha=0.7)
    
    # Add reference lines for integer thresholds
    integer_thresholds = [500, 1000, 10000]
    for th in integer_thresholds:
        ax.axvline(th, color=NATURE_COLORS['gray'], linestyle=':', linewidth=0.5, alpha=0.5)
    
    # Set axes
    ax.set_xlabel('Threshold (Followers)', fontsize=10)
    ax.set_ylabel('Effect Size (Delta Log Followers)', fontsize=10)
    ax.set_title('Integer Threshold Effects Overview', fontsize=12, fontweight='bold')
    
    # Log X axis
    ax.set_xscale('log')
    
    # Format X axis labels
    ax.set_xticks([500, 1000, 5000, 10000, 50000, 100000])
    ax.set_xticklabels(['0.5K', '1K', '5K', '10K', '50K', '100K'])
    
    # Add grid
    ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.3)
    ax.set_axisbelow(True)
    
    # Remove top and right spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=NATURE_COLORS['red'], label='Significant (p<0.05)'),
        Patch(facecolor=NATURE_COLORS['blue'], label='Not Significant (p>=0.05)')
    ]
    ax.legend(handles=legend_elements, loc='upper right', 
             frameon=True, fancybox=True, framealpha=0.9, fontsize=8)
    
    # Adjust layout
    plt.tight_layout()
    
    # Create output directories
    output_dir = os.path.join(script_dir, 'output', 'figures')
    os.makedirs(os.path.join(output_dir, 'svg'), exist_ok=True)
    os.makedirs(os.path.join(output_dir, 'png'), exist_ok=True)
    
    # Save SVG and PNG
    print("\nSaving figure...")
    svg_path = os.path.join(output_dir, 'svg', 'fig1_threshold_overview.svg')
    png_path = os.path.join(output_dir, 'png', 'fig1_threshold_overview.png')
    
    plt.savefig(svg_path, format='svg', dpi=300, bbox_inches='tight')
    plt.savefig(png_path, format='png', dpi=300, bbox_inches='tight')
    
    print(f"  SVG: {svg_path}")
    print(f"  PNG: {png_path}")
    
    plt.close()
    
    # Print statistics
    print("\nStatistics:")
    print(f"  Total thresholds: {len(df_unique)}")
    print(f"  Significant: {df_unique['significant'].sum()}")
    print(f"  Not significant: {(~df_unique['significant']).sum()}")
    print(f"  Mean effect: {df_unique['effect'].mean():.4f}")
    print(f"  Max effect: {df_unique['effect'].abs().max():.4f} (threshold={df_unique.loc[df_unique['effect'].abs().idxmax(), 'threshold']})")
    
    print("\n" + "=" * 60)
    print("Figure 1 created successfully!")
    print("=" * 60)

if __name__ == '__main__':
    try:
        create_fig1()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
