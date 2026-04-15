import os
import matplotlib
matplotlib.use('Agg')  # MUST be before pyplot import
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from django.conf import settings


def load_and_clean_data():
    """Load CSV dataset and clean it. Returns empty DataFrame on failure."""
    dataset_path = os.path.join(settings.BASE_DIR, 'dataset', 'sample_data_GSTR_1_3b_comparison.csv')
    try:
        df = pd.read_csv(dataset_path)
    except FileNotFoundError:
        return pd.DataFrame()

    # Clean missing numeric values
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
    df[numeric_cols] = df[numeric_cols].fillna(0)

    # Process date columns
    if 'Filing_Month' in df.columns:
        df['Filing_Month_dt'] = pd.to_datetime(df['Filing_Month'], errors='coerce')

    return df


def generate_insights(df):
    """Generate key metrics, anomalies list, and correlation value."""
    if df.empty:
        return {"avg_delay": 0, "anomalies": [], "correlation": 0, "late_pct": 0,
                "worst_sector": "N/A", "total_records": 0}

    total_records = len(df)

    # Average Delay
    avg_delay = 0
    if 'Filing_Delay_Days' in df.columns:
        late_df = df[df['Filing_Delay_Days'] > 0]
        avg_delay = round(late_df['Filing_Delay_Days'].mean(), 2) if len(late_df) > 0 else 0
        if pd.isna(avg_delay):
            avg_delay = 0

    # Late filing percentage
    late_pct = 0
    if 'Filing_Status' in df.columns:
        late_count = len(df[df['Filing_Status'] == 'Late'])
        late_pct = round((late_count / total_records) * 100, 2)

    # Worst sector by delay
    worst_sector = "N/A"
    if 'Sector' in df.columns and 'Filing_Delay_Days' in df.columns:
        sector_delay = df.groupby('Sector')['Filing_Delay_Days'].mean().sort_values(ascending=False)
        if len(sector_delay) > 0:
            worst_sector = sector_delay.index[0]

    # Anomalies: turnover mismatch between GSTR1 and GSTR3B
    anomalies = []
    if all(col in df.columns for col in ['GSTR1_Turnover', 'GSTR3B_Turnover']):
        df_copy = df.copy()
        df_copy['Turnover_Mismatch_Pct'] = (
            abs(df_copy['GSTR1_Turnover'] - df_copy['GSTR3B_Turnover'])
            / df_copy['GSTR1_Turnover'].replace(0, 1) * 100
        )
        mismatch_df = df_copy[df_copy['Turnover_Mismatch_Pct'] > 10].copy()
        mismatch_df['Anomaly_Type'] = 'Turnover Mismatch'

        # Also flag high delay
        if 'Filing_Delay_Days' in df.columns:
            high_delay = df_copy[(df_copy['Filing_Delay_Days'] > 20) & (df_copy['Turnover_Mismatch_Pct'] <= 10)].copy()
            high_delay['Anomaly_Type'] = 'High Delay'
            mismatch_df = pd.concat([mismatch_df, high_delay])

        anomalies = mismatch_df.sort_values('Turnover_Mismatch_Pct', ascending=False).head(15).to_dict('records')

    # Correlation
    correlation = 0
    if all(col in df.columns for col in ['GSTR3B_Turnover', 'GSTR3B_Tax_Paid']):
        correlation = round(df['GSTR3B_Turnover'].corr(df['GSTR3B_Tax_Paid']), 4)
        if pd.isna(correlation):
            correlation = 0

    return {
        "avg_delay": avg_delay,
        "anomalies": anomalies,
        "correlation": correlation,
        "late_pct": late_pct,
        "worst_sector": worst_sector,
        "total_records": total_records,
    }


def generate_charts(df):
    """Generate matplotlib charts and save as PNG files to static/charts/."""
    if df.empty:
        return {}

    charts_dir = os.path.join(settings.BASE_DIR, 'analysis', 'static', 'charts')
    os.makedirs(charts_dir, exist_ok=True)

    chart_paths = {}

    # Use a dark style
    plt.style.use('dark_background')
    palette = ['#6c5ce7', '#00cec9', '#00b894', '#fdcb6e', '#d63031', '#e17055']

    # --- 1. Delay Distribution Histogram ---
    if 'Filing_Delay_Days' in df.columns:
        try:
            fig, ax = plt.subplots(figsize=(7, 4))
            delays = df[df['Filing_Delay_Days'] > 0]['Filing_Delay_Days']
            ax.hist(delays, bins=25, color='#6c5ce7', edgecolor='#444', alpha=0.85)
            ax.set_title('Filing Delay Distribution', fontsize=14, fontweight='bold', pad=10)
            ax.set_xlabel('Days Late')
            ax.set_ylabel('Number of Filings')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            fig.tight_layout()
            path = os.path.join(charts_dir, 'delay_dist.png')
            fig.savefig(path, dpi=120, transparent=True)
            plt.close(fig)
            chart_paths['delay_chart'] = 'charts/delay_dist.png'
        except Exception:
            pass

    # --- 2. Average Tax Paid by Sector (Bar) ---
    if 'Sector' in df.columns and 'GSTR3B_Tax_Paid' in df.columns:
        try:
            fig, ax = plt.subplots(figsize=(7, 4))
            sector_tax = df.groupby('Sector')['GSTR3B_Tax_Paid'].mean().sort_values()
            bars = ax.barh(sector_tax.index, sector_tax.values, color=palette[:len(sector_tax)], edgecolor='#333')
            ax.set_title('Avg Tax Paid by Sector', fontsize=14, fontweight='bold', pad=10)
            ax.set_xlabel('Average Tax Paid (INR)')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            fig.tight_layout()
            path = os.path.join(charts_dir, 'sector_tax.png')
            fig.savefig(path, dpi=120, transparent=True)
            plt.close(fig)
            chart_paths['sector_chart'] = 'charts/sector_tax.png'
        except Exception:
            pass

    # --- 3. Monthly Filing Trends (Line) ---
    if 'Filing_Month' in df.columns and 'GSTR3B_Tax_Paid' in df.columns:
        try:
            fig, ax = plt.subplots(figsize=(10, 4))
            monthly = df.groupby('Filing_Month')['GSTR3B_Tax_Paid'].sum().sort_index()
            ax.plot(monthly.index, monthly.values, marker='o', color='#00b894', linewidth=2, markersize=5)
            ax.fill_between(monthly.index, monthly.values, alpha=0.15, color='#00b894')
            ax.set_title('Monthly Tax Collection Trend', fontsize=14, fontweight='bold', pad=10)
            ax.set_xlabel('Month')
            ax.set_ylabel('Total Tax Paid (INR)')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            plt.xticks(rotation=45)
            fig.tight_layout()
            path = os.path.join(charts_dir, 'monthly_trends.png')
            fig.savefig(path, dpi=120, transparent=True)
            plt.close(fig)
            chart_paths['monthly_chart'] = 'charts/monthly_trends.png'
        except Exception:
            pass

    # --- 4. Filing Status Pie Chart ---
    if 'Filing_Status' in df.columns:
        try:
            fig, ax = plt.subplots(figsize=(5, 4))
            status_counts = df['Filing_Status'].value_counts()
            colors_pie = ['#00b894', '#d63031']
            ax.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%',
                   colors=colors_pie, startangle=90, textprops={'color': 'white', 'fontsize': 11})
            ax.set_title('Filing Status Split', fontsize=14, fontweight='bold', pad=10)
            fig.tight_layout()
            path = os.path.join(charts_dir, 'filing_status.png')
            fig.savefig(path, dpi=120, transparent=True)
            plt.close(fig)
            chart_paths['status_chart'] = 'charts/filing_status.png'
        except Exception:
            pass

    # --- 5. Region-wise Average Delay ---
    if 'Region' in df.columns and 'Filing_Delay_Days' in df.columns:
        try:
            fig, ax = plt.subplots(figsize=(7, 4))
            region_delay = df.groupby('Region')['Filing_Delay_Days'].mean().sort_values(ascending=False)
            ax.bar(region_delay.index, region_delay.values, color='#fdcb6e', edgecolor='#333')
            ax.set_title('Average Delay by Region', fontsize=14, fontweight='bold', pad=10)
            ax.set_ylabel('Average Delay (Days)')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            fig.tight_layout()
            path = os.path.join(charts_dir, 'region_delay.png')
            fig.savefig(path, dpi=120, transparent=True)
            plt.close(fig)
            chart_paths['region_chart'] = 'charts/region_delay.png'
        except Exception:
            pass

    return chart_paths
