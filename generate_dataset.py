import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta

def build_dataset():
    np.random.seed(42)
    random.seed(42)

    rows = 2000
    sectors = ['IT', 'Manufacturing', 'Retail', 'Logistics', 'Hospitality', 'Healthcare']
    regions = ['North', 'South', 'East', 'West', 'Central']
    
    data = []
    base_date = datetime(2023, 1, 1)

    for i in range(rows):
        business_id = f"GSTIN_{i:04d}"
        
        gstr1_turnover = round(np.random.uniform(500000, 10000000), 2)
        
        # 3B turnover might have discrepancies
        diff_flag = random.random()
        if diff_flag < 0.1: # 10% anomaly mismatch between 1 and 3B
            gstr3b_turnover = round(gstr1_turnover * random.choice([0.5, 1.5]), 2)
        else:
            gstr3b_turnover = gstr1_turnover
            
        # Tax paid typically 18% of GSTR 3B
        tax_paid = round(gstr3b_turnover * 0.18, 2)
        
        # Add pure missing anomalies
        if random.random() < 0.05:
            tax_paid = np.nan
        
        sector = random.choice(sectors)
        region = random.choice(regions)
        
        filing_month = base_date + timedelta(days=random.randint(0, 365))
        filing_month_str = filing_month.strftime('%Y-%m')
        
        # Delay
        if random.random() < 0.7:
            delay = 0
            filing_status = "On-time"
        else:
            delay = int(np.random.exponential(12)) # avg 12 days late, long tail
            filing_status = "Late"
            
        data.append([
            business_id, gstr1_turnover, gstr3b_turnover, tax_paid, 
            sector, region, filing_month_str, delay, filing_status
        ])
        
    df = pd.DataFrame(data, columns=[
        'Business_ID', 'GSTR1_Turnover', 'GSTR3B_Turnover', 'GSTR3B_Tax_Paid',
        'Sector', 'Region', 'Filing_Month', 'Filing_Delay_Days', 'Filing_Status'
    ])
    
    file_path = os.path.join(os.path.dirname(__file__), 'dataset', 'sample_data_GSTR_1_3b_comparison.csv')
    df.to_csv(file_path, index=False)
    print(f"Generated dataset successfully at {file_path}")

if __name__ == "__main__":
    build_dataset()
