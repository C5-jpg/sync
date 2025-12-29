#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Figure 2: Distribution of Effects by Threshold Type
Uses boxplots and violin plots to show effects for 6 threshold types
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import configuration
from font_config import setup_nature_style
from nature_colors import NATURE_COLORS, NATURE_PALETTE

def create_fig2():
    """
    Create Figure 2: Distribution of Effects by Threshold Type
    """
    
    print("=" * 60)
    print("Creating Figure 2: Distribution of Effects by Threshold Type")
    print("=" * 60)
    
    # Set Nature style
    setup_nature_style()
    
    # Read data (use absolute path)
    print("\nReading data...")
    script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_file = os.path.join(script_dir, 'output', 'mechanism9_integer_threshold_results.csv')
    print(f"  Data file: {data_file}")
    df = pd.read_csv(data_file)
    print(f"  Loaded {len(df)} threshold results")
    
    # Rename columns to match expected names
    df['effect'] = df['coefficient']
    
    # Create figure
    print("\nCreating figure...")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    
    # Type order
    type_order = ['symbolic_integer', 'decimal_integer', 'hundred_integer', 
                 'thousand_integer', 'ten_thousand_integer', 'random_non_integer']
    type_labels = ['Symbolic\nInteger', 'Decimal\nInteger', 'Hundred\nInteger',
                  'Thousand\nInteger', 'Ten Thousand\nInteger', 'Random\nNon-Integer']
    
    # Color mapping
    type_colors = {
        'symbolic_integer': NATURE_COLORS['red'],
        'decimal_integer': NATURE_COLORS['blue'],
        'hundred_integer': NATURE_COLORS['green'],
        'thousand_integer': NATURE_COLORS['purple'],
        'ten_thousand_integer': NATURE_COLORS['orange'],
        'random_non_integer': NATURE_COLORS['gray']
    }
    
    # Subplot 1: Boxplot
    ax1 = axes[0]
    boxplot = sns.boxplot(data=df, x='type', y='effect', 
                         order=type_order,
                         palette=[type_colors[t] for t in type_order],
                         width=0.6,
                         ax=ax1)
    
    ax1.set_xlabel('Threshold Type', fontsize=10)
    ax1.set_ylabel('Effect Size (Delta Log Followers)', fontsize=10)
    ax1.set_title('A. Box Plot', fontsize=11, fontweight='bold', pad=10)
    ax1.set_xticklabels(type_labels, fontsize=8)
    ax1.axhline(0, color='black', linestyle='--', linewidth=0.8, alpha=0.7)
    ax1.grid(True, alpha=0.3, axis='y', linestyle='--', linewidth=0.3)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    ax1.set_axisbelow(True)
    
    # Subplot 2: Violin plot
    ax2 = axes[1]
    violinplot = sns.violinplot(data=df, x='type', y='effect',
                               order=type_order,
                               palette=[type_colors[t] for t in type_order],
                               width=0.8,
                               cut=0,
                               inner='box',
                               ax=ax2)
    
    ax2.set_xlabel('Threshold Type', fontsize=10)
    ax2.set_title('B. Violin Plot', fontsize=11, fontweight='bold', pad=10)
    ax2.set_xticklabels(type_labels, fontsize=8)
    ax2.axhline(0, color='black', linestyle='--', linewidth=0.8, alpha=0.7)
    ax2.grid(True, alpha=0.3, axis='y', linestyle='--', linewidth=0.3)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.set_axisbelow(True)
    
    # Adjust layout
    plt.tight_layout()
    
    # Create output directories
    output_dir = os.path.join(script_dir, 'output', 'figures')
    os.makedirs(os.path.join(output_dir, 'svg'), exist_ok=True)
    os.makedirs(os.path.join(output_dir, 'png'), exist_ok=True)
    
    # Save SVG and PNG
    print("\nSaving figure...")
    svg_path = os.path.join(output_dir, 'svg', 'fig2_type_distribution.svg')
    png_path = os.path.join(output_dir, 'png', 'fig2_type_distribution.png')
    
    plt.savefig(svg_path, format='svg', dpi=300, bbox_inches='tight')
    plt.savefig(png_path, format='png', dpi=300, bbox_inches='tight')
    
    print(f"  SVG: {svg_path}")
    print(f"  PNG: {png_path}")
    
    plt.close()
    
    # Print statistics
    print("\nStatistics:")
    for t in type_order:
        type_data = df[df['type'] == t]
        print(f"  {t:25s}: n={len(type_data):2d}, "
              f"mean={type_data['effect'].mean():.4f}, "
              f"median={type_data['effect'].median():.4f}, "
              f"std={type_data['effect'].std():.4f}")
    
    print("\n" + "=" * 60)
    print("Figure 2 created successfully!")
    print("=" * 60)

if __name__ == '__main__':
    try:
        create_fig2()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
