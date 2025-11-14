"""
Main Pipeline - Quick Start ML Trading Strategy
Runs data collection and feature engineering
"""

import warnings
warnings.filterwarnings('ignore')

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent / 'src'))

from src.data.data_collector import DataCollector
from src.features.feature_engineering import FeatureEngineer
from src.config import *


def main():
    """Run the ML trading strategy pipeline"""
    
    print("\n" + "="*80)
    print("🚀 ML TRADING STRATEGY - FULL PIPELINE")
    print("High Accuracy & Anti-Overfitting Focus")
    print("="*80)
    print(f"\n📊 Ticker: {TICKER}")
    print(f"📅 Date Range: {START_DATE} to {END_DATE}")
    print(f"🎓 Train Period: {START_DATE} to {TRAIN_END_DATE}")
    print(f"🧪 Test Period: {TEST_START_DATE} to {END_DATE}")
    
    # Step 1: Data Collection
    print("\n" + "="*80)
    print("STEP 1: DATA COLLECTION")
    print("="*80)
    collector = DataCollector(ticker=TICKER, start_date=START_DATE, end_date=END_DATE)
    raw_data = collector.run(force_download=False)
    
    # Step 2: Feature Engineering
    print("\n" + "="*80)
    print("STEP 2: FEATURE ENGINEERING")
    print("="*80)
    engineer = FeatureEngineer(raw_data)
    processed_data = engineer.run()
    engineer.save_features(f"{TICKER}_processed_data.csv")
    
    # Final Summary
    print("\n" + "="*80)
    print("✅ DATA PIPELINE COMPLETE!")
    print("="*80)
    print(f"\n✓ Data collected: {len(raw_data)} rows")
    print(f"✓ Features engineered: {processed_data.shape[1]} total columns")
    print(f"✓ Training samples: {len(processed_data[processed_data['Date'] <= TRAIN_END_DATE])}")
    print(f"✓ Testing samples: {len(processed_data[processed_data['Date'] >= TEST_START_DATE])}")
    
    print(f"\n📁 Output files:")
    print(f"   - Raw data: {RAW_DATA_DIR / f'{TICKER}_raw_data.csv'}")
    print(f"   - Processed data: {PROCESSED_DATA_DIR / f'{TICKER}_processed_data.csv'}")
    
    print("\n🎯 Next step: Run model training with 'python train_models.py'")
    
    return processed_data


if __name__ == "__main__":
    try:
        data = main()
        print("\n" + "="*80)
        print("🎉 SUCCESS! Pipeline completed successfully.")
        print("="*80)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
