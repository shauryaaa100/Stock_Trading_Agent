"""
Data Collection Module
Downloads historical stock data from Yahoo Finance
"""

import yfinance as yf
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Get the src directory path
src_dir = Path(__file__).parent.parent
sys.path.insert(0, str(src_dir))

# Import config from src directory
from config import (TICKER, START_DATE, END_DATE, RAW_DATA_DIR)


class DataCollector:
    """Collects and saves historical stock data"""
    
    def __init__(self, ticker=TICKER, start_date=START_DATE, end_date=END_DATE):
        self.ticker = ticker
        self.start_date = start_date
        self.end_date = end_date
        
    def download_data(self):
        """Download OHLCV data from Yahoo Finance"""
        print(f"📥 Downloading data for {self.ticker} from {self.start_date} to {self.end_date}...")
        
        try:
            data = yf.download(
                self.ticker,
                start=self.start_date,
                end=self.end_date,
                progress=False
            )
            
            if data.empty:
                raise ValueError(f"No data downloaded for {self.ticker}")
            
            # Flatten multi-level columns if present
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = [col[0] for col in data.columns]
            
            # Reset index to make Date a column
            data.reset_index(inplace=True)
            
            print(f"✓ Downloaded {len(data)} rows of data")
            print(f"✓ Date range: {data['Date'].min()} to {data['Date'].max()}")
            
            return data
            
        except Exception as e:
            print(f"❌ Error downloading data: {e}")
            raise
    
    def preprocess_data(self, data):
        """Basic preprocessing: handle missing values and data types"""
        print("🔧 Preprocessing data...")
        
        # Check for missing values
        missing_before = data.isnull().sum().sum()
        if missing_before > 0:
            print(f"⚠️  Found {missing_before} missing values")
            data = data.fillna(method='ffill').fillna(method='bfill')
            missing_after = data.isnull().sum().sum()
            print(f"✓ Missing values after filling: {missing_after}")
        
        # Ensure Date is datetime
        data['Date'] = pd.to_datetime(data['Date'])
        
        # Sort by date
        data = data.sort_values('Date').reset_index(drop=True)
        
        # Remove any duplicate dates
        duplicates = data.duplicated(subset=['Date']).sum()
        if duplicates > 0:
            print(f"⚠️  Removing {duplicates} duplicate dates")
            data = data.drop_duplicates(subset=['Date'], keep='first')
        
        return data
    
    def save_data(self, data, filename='raw_data.csv'):
        """Save data to CSV"""
        filepath = RAW_DATA_DIR / filename
        data.to_csv(filepath, index=False)
        print(f"💾 Data saved to {filepath}")
        return filepath
    
    def load_data(self, filename='raw_data.csv'):
        """Load data from CSV"""
        filepath = RAW_DATA_DIR / filename
        
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        data = pd.read_csv(filepath, parse_dates=['Date'])
        print(f"📂 Loaded {len(data)} rows from {filepath}")
        return data
    
    def run(self, force_download=False):
        """Main method to download, preprocess, and save data"""
        filename = f"{self.ticker}_raw_data.csv"
        filepath = RAW_DATA_DIR / filename
        
        # Check if data already exists
        if filepath.exists() and not force_download:
            print(f"✓ Data already exists at {filepath}")
            print("  Loading existing data. Use force_download=True to re-download.")
            return self.load_data(filename)
        
        # Download and process data
        data = self.download_data()
        data = self.preprocess_data(data)
        self.save_data(data, filename)
        
        return data


if __name__ == "__main__":
    collector = DataCollector()
    data = collector.run(force_download=True)
    print("\n" + "="*50)
    print("DATA COLLECTION COMPLETE")
    print("="*50)
    print(f"\nShape: {data.shape}")
    print(f"\nColumns: {list(data.columns)}")
    print(f"\nFirst 3 rows:\n{data.head(3)}")
