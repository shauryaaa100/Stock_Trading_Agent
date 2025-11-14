"""
Feature Engineering Module - Creates technical indicators with anti-overfitting measures
"""

import pandas as pd
import numpy as np
from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.volatility import BollingerBands, AverageTrueRange
from ta.volume import OnBalanceVolumeIndicator
from pathlib import Path
import sys

# Get the src directory path
src_dir = Path(__file__).parent.parent
sys.path.insert(0, str(src_dir))

# Import config from src directory
from config import (TARGET_THRESHOLD, TECHNICAL_INDICATORS, LAG_PERIODS, 
                    ROLLING_WINDOWS, PROCESSED_DATA_DIR, FEATURE_SELECTION)


class FeatureEngineer:
    """Creates features from raw OHLCV data with anti-overfitting measures"""
    
    def __init__(self, data):
        self.data = data.copy()
        
    def create_target(self, threshold=TARGET_THRESHOLD):
        """Create target variable: 1 if next day return > threshold, 0 otherwise"""
        print("🎯 Creating target variable...")
        
        # Calculate next day return (this is what we're trying to predict)
        self.data['Next_Return'] = self.data['Close'].pct_change().shift(-1)
        
        # Binary classification: 1 if up, 0 if down
        self.data['Target'] = (self.data['Next_Return'] > threshold).astype(int)
        
        # Remove last row (no target available)
        self.data = self.data[:-1]
        
        print(f"✓ Target distribution:\n{self.data['Target'].value_counts(normalize=True)}")
        return self.data
    
    def add_price_features(self):
        """Add basic price-based features"""
        print("💰 Adding price features...")
        
        # Returns (properly lagged to avoid lookahead bias)
        for lag in LAG_PERIODS:
            self.data[f'Return_Lag{lag}'] = self.data['Close'].pct_change(lag)
        
        # High-Low range
        self.data['HL_Range'] = (self.data['High'] - self.data['Low']) / self.data['Close']
        
        # Close position in daily range
        self.data['Close_Position'] = (self.data['Close'] - self.data['Low']) / (self.data['High'] - self.data['Low'] + 1e-10)
        
        return self.data
    
    def add_trend_indicators(self):
        """Add trend indicators (SMA, EMA, MACD)"""
        print("📈 Adding trend indicators...")
        
        # Simple Moving Averages
        for window in TECHNICAL_INDICATORS['sma_windows']:
            sma = SMAIndicator(close=self.data['Close'], window=window)
            self.data[f'SMA_{window}'] = sma.sma_indicator()
            self.data[f'Price_to_SMA_{window}'] = self.data['Close'] / self.data[f'SMA_{window}']
        
        # Exponential Moving Averages
        for window in TECHNICAL_INDICATORS['ema_windows']:
            ema = EMAIndicator(close=self.data['Close'], window=window)
            self.data[f'EMA_{window}'] = ema.ema_indicator()
        
        # MACD
        macd_params = TECHNICAL_INDICATORS['macd_params']
        macd = MACD(
            close=self.data['Close'],
            window_fast=macd_params['fast'],
            window_slow=macd_params['slow'],
            window_sign=macd_params['signal']
        )
        self.data['MACD'] = macd.macd()
        self.data['MACD_Signal'] = macd.macd_signal()
        self.data['MACD_Diff'] = macd.macd_diff()
        
        return self.data
    
    def add_momentum_indicators(self):
        """Add momentum indicators (RSI, Stochastic)"""
        print("⚡ Adding momentum indicators...")
        
        # RSI
        rsi = RSIIndicator(close=self.data['Close'], window=TECHNICAL_INDICATORS['rsi_period'])
        self.data['RSI'] = rsi.rsi()
        
        # Stochastic Oscillator
        stoch = StochasticOscillator(
            high=self.data['High'],
            low=self.data['Low'],
            close=self.data['Close'],
            window=TECHNICAL_INDICATORS['stoch_period']
        )
        self.data['Stoch_K'] = stoch.stoch()
        self.data['Stoch_D'] = stoch.stoch_signal()
        
        return self.data
    
    def add_volatility_indicators(self):
        """Add volatility indicators (Bollinger Bands, ATR)"""
        print("📊 Adding volatility indicators...")
        
        # Bollinger Bands
        bb = BollingerBands(
            close=self.data['Close'],
            window=TECHNICAL_INDICATORS['bb_period'],
            window_dev=TECHNICAL_INDICATORS['bb_std']
        )
        self.data['BB_High'] = bb.bollinger_hband()
        self.data['BB_Mid'] = bb.bollinger_mavg()
        self.data['BB_Low'] = bb.bollinger_lband()
        self.data['BB_Width'] = (self.data['BB_High'] - self.data['BB_Low']) / self.data['BB_Mid']
        self.data['BB_Position'] = (self.data['Close'] - self.data['BB_Low']) / (self.data['BB_High'] - self.data['BB_Low'] + 1e-10)
        
        # Average True Range
        atr = AverageTrueRange(
            high=self.data['High'],
            low=self.data['Low'],
            close=self.data['Close'],
            window=TECHNICAL_INDICATORS['atr_period']
        )
        self.data['ATR'] = atr.average_true_range()
        self.data['ATR_Ratio'] = self.data['ATR'] / self.data['Close']
        
        # Rolling volatility
        for window in ROLLING_WINDOWS:
            self.data[f'Volatility_{window}'] = self.data['Return_Lag1'].rolling(window).std()
        
        return self.data
    
    def add_volume_indicators(self):
        """Add volume-based indicators"""
        print("📦 Adding volume indicators...")
        
        # On-Balance Volume
        if TECHNICAL_INDICATORS['obv']:
            obv = OnBalanceVolumeIndicator(close=self.data['Close'], volume=self.data['Volume'])
            self.data['OBV'] = obv.on_balance_volume()
            self.data['OBV_Change'] = self.data['OBV'].pct_change()
        
        # Volume SMA
        volume_sma = TECHNICAL_INDICATORS['volume_sma']
        self.data['Volume_SMA'] = self.data['Volume'].rolling(volume_sma).mean()
        self.data['Volume_Ratio'] = self.data['Volume'] / self.data['Volume_SMA']
        
        return self.data
    
    def add_rolling_features(self):
        """Add rolling statistical features"""
        print("🔄 Adding rolling features...")
        
        for window in ROLLING_WINDOWS:
            self.data[f'Rolling_Return_{window}'] = self.data['Close'].pct_change(window)
            self.data[f'Rolling_High_{window}'] = self.data['High'].rolling(window).max()
            self.data[f'Rolling_Low_{window}'] = self.data['Low'].rolling(window).min()
        
        return self.data
    
    def remove_correlated_features(self, threshold=0.95):
        """Remove highly correlated features to prevent overfitting"""
        if not FEATURE_SELECTION['enabled']:
            return self.data
        
        print(f"🔍 Removing features with correlation > {threshold}...")
        
        exclude_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Adj Close', 'Target', 'Next_Return']
        feature_cols = [col for col in self.data.columns if col not in exclude_cols]
        
        corr_matrix = self.data[feature_cols].corr().abs()
        upper_triangle = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
        to_drop = [col for col in upper_triangle.columns if any(upper_triangle[col] > threshold)]
        
        if to_drop:
            print(f"✓ Dropping {len(to_drop)} highly correlated features")
            self.data = self.data.drop(columns=to_drop)
        
        return self.data
    
    def clean_features(self):
        """Clean data: remove NaN, inf values"""
        print("🧹 Cleaning features...")
        
        self.data = self.data.replace([np.inf, -np.inf], np.nan)
        
        nan_counts = self.data.isnull().sum()
        if nan_counts.sum() > 0:
            print(f"✓ Found {nan_counts.sum()} NaN values, dropping rows")
            self.data = self.data.dropna()
        
        print(f"✓ Final dataset shape: {self.data.shape}")
        return self.data
    
    def run(self):
        """Execute full feature engineering pipeline"""
        print("\n" + "="*60)
        print("FEATURE ENGINEERING PIPELINE")
        print("="*60 + "\n")
        
        self.create_target()
        self.add_price_features()
        self.add_trend_indicators()
        self.add_momentum_indicators()
        self.add_volatility_indicators()
        self.add_volume_indicators()
        self.add_rolling_features()
        self.remove_correlated_features(FEATURE_SELECTION['correlation_threshold'])
        self.clean_features()
        
        n_features = len([col for col in self.data.columns if col not in ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Adj Close', 'Target', 'Next_Return']])
        print(f"\n✅ Total features created: {n_features}")
        
        return self.data
    
    def save_features(self, filename='processed_data.csv'):
        """Save processed data with features"""
        filepath = PROCESSED_DATA_DIR / filename
        self.data.to_csv(filepath, index=False)
        print(f"💾 Processed data saved to {filepath}")
        return filepath
