import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import numpy as np
from src.data_loader import DataLoader
from src.utils import setup_plotting_style, save_figure

def plot_refined_traffic_trend(df):
    """
    绘制精细化的全平台流量趋势图。
    要求：标注周几，0点和12点，使用不同颜色点表示。
    """
    print("Generating Refined Traffic Trend Plot...")
    
    # Resample to hourly frequency
    traffic = df.set_index('impression_time').resample('h').size()
    
    # Create DataFrame for plotting
    plot_df = traffic.reset_index(name='impressions')
    plot_df['weekday'] = plot_df['impression_time'].dt.day_name()
    plot_df['hour'] = plot_df['impression_time'].dt.hour
    
    fig, ax = plt.subplots(figsize=(15, 8))
    
    # 1. Plot the main line
    sns.lineplot(data=plot_df, x='impression_time', y='impressions', 
                 ax=ax, color='#333333', linewidth=1.5, alpha=0.8, label='每小时流量 (Hourly Traffic)')
    
    # 2. Add Background Colors for Days
    # Get unique days
    days = plot_df['impression_time'].dt.date.unique()
    colors = ['#f0f0f0', '#ffffff'] # Alternating colors
    
    for i, day in enumerate(days):
        start_time = pd.Timestamp(day)
        end_time = start_time + pd.Timedelta(days=1)
        ax.axvspan(start_time, end_time, color=colors[i % 2], alpha=0.5, zorder=0)
        
        # Add Weekday Label at the top
        mid_time = start_time + pd.Timedelta(hours=12)
        weekday_name = start_time.strftime('%A') # e.g., Monday
        # Translate to Chinese for better local support if needed, but keeping English as per 'publication' style often implies English.
        # However, user asked for Chinese display consideration.
        weekday_map = {
            'Monday': '周一', 'Tuesday': '周二', 'Wednesday': '周三',
            'Thursday': '周四', 'Friday': '周五', 'Saturday': '周六', 'Sunday': '周日'
        }
        label_text = f"{weekday_map.get(weekday_name, weekday_name)}\n({start_time.strftime('%m-%d')})"
        
        ax.text(mid_time, ax.get_ylim()[1], label_text, ha='center', va='bottom', fontsize=10, fontweight='bold', color='#555555')

    # 3. Highlight 00:00 and 12:00
    # Filter points
    points_00 = plot_df[plot_df['hour'] == 0]
    points_12 = plot_df[plot_df['hour'] == 12]
    
    # Plot points
    ax.scatter(points_00['impression_time'], points_00['impressions'], 
               color='#1f77b4', s=30, zorder=3, label='00:00 (Midnight)', marker='o')
    ax.scatter(points_12['impression_time'], points_12['impressions'], 
               color='#ff7f0e', s=30, zorder=3, label='12:00 (Noon)', marker='^')
    
    # 4. Formatting
    ax.set_title('平台全时段流量精细趋势 (Refined Traffic Trend)', fontsize=16, pad=30)
    ax.set_xlabel('时间 (Time)', fontsize=12)
    ax.set_ylabel('曝光量 (Impressions)', fontsize=12)
    
    # Format X-axis
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
    ax.xaxis.set_major_locator(mdates.HourLocator(interval=6)) # Tick every 6 hours
    plt.xticks(rotation=45)
    
    ax.legend(loc='upper right', frameon=True)
    ax.grid(True, linestyle=':', alpha=0.4)
    
    # Adjust layout to make room for top labels
    plt.tight_layout()
    
    save_figure(fig, '4_traffic_trend_refined.png')
    plt.close(fig)

def main():
    setup_plotting_style()
    loader = DataLoader()
    
    try:
        # Loading all data might be slow, but needed for full trend
        df_imp = loader.load_impressions()
        plot_refined_traffic_trend(df_imp)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
