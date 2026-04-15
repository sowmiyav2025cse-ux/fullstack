from django.shortcuts import render
from .utils import load_and_clean_data, generate_insights, generate_charts


def dashboard(request):
    df = load_and_clean_data()
    insights = generate_insights(df)
    charts = generate_charts(df)

    context = {
        # KPIs
        'avg_delay': insights['avg_delay'],
        'late_pct': insights['late_pct'],
        'correlation': insights['correlation'],
        'worst_sector': insights['worst_sector'],
        'total_records': insights['total_records'],
        # Anomalies table
        'anomalies': insights['anomalies'],
        # Chart paths
        'delay_chart': charts.get('delay_chart', ''),
        'sector_chart': charts.get('sector_chart', ''),
        'monthly_chart': charts.get('monthly_chart', ''),
        'status_chart': charts.get('status_chart', ''),
        'region_chart': charts.get('region_chart', ''),
        # Data present flag
        'has_data': not df.empty,
    }

    return render(request, 'dashboard.html', context)
