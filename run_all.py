#!/usr/bin/env python3
"""
Quick Start Script - Run Everything
This script runs the complete ML trading strategy pipeline
"""

import sys
import subprocess

def run_command(cmd, description):
    """Run a command and show progress"""
    print("\n" + "="*80)
    print(f"🚀 {description}")
    print("="*80)
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(result.stdout)
        print(f"✅ {description} - SUCCESS")
        return True
    else:
        print(result.stderr)
        print(f"❌ {description} - FAILED")
        return False

def main():
    print("\n" + "="*80)
    print("🎯 ML TRADING STRATEGY - COMPLETE PIPELINE")
    print("="*80)
    
    # Step 1: Data Collection & Feature Engineering
    if not run_command("python3 main.py", "Step 1: Data Collection & Feature Engineering"):
        return
    
    # Step 2: Model Training
    if not run_command("python3 train_models.py", "Step 2: Model Training"):
        return
    
    print("\n" + "="*80)
    print("🎉 COMPLETE PIPELINE FINISHED SUCCESSFULLY!")
    print("="*80)
    print("\n📁 Check these directories for results:")
    print("   - data/raw/ - Raw stock data")
    print("   - data/processed/ - Features with technical indicators")
    print("   - results/models/ - Trained ML models")
    print("   - results/plots/ - Feature importance plots")
    print("   - results/reports/ - Performance comparison")

if __name__ == "__main__":
    main()
