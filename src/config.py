"""
Configuration file for ML Trading Strategy
Contains all hyperparameters and settings to prevent overfitting
"""

import os
from pathlib import Path

# Project Paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
RESULTS_DIR = PROJECT_ROOT / "results"
MODELS_DIR = RESULTS_DIR / "models"
PLOTS_DIR = RESULTS_DIR / "plots"
REPORTS_DIR = RESULTS_DIR / "reports"

# Create directories if they don't exist
for directory in [RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR, PLOTS_DIR, REPORTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Data Collection Settings
TICKER = "SPY"  # S&P 500 ETF (you can change this)
START_DATE = "2010-01-01"
END_DATE = "2024-12-31"
TRAIN_END_DATE = "2018-12-31"
TEST_START_DATE = "2019-01-01"

# Feature Engineering Settings
TECHNICAL_INDICATORS = {
    'sma_windows': [5, 10, 20, 50, 200],
    'ema_windows': [12, 26],
    'rsi_period': 14,
    'macd_params': {'fast': 12, 'slow': 26, 'signal': 9},
    'bb_period': 20,
    'bb_std': 2,
    'atr_period': 14,
    'stoch_period': 14,
    'obv': True,
    'volume_sma': 20
}

# Lag features to prevent lookahead bias
LAG_PERIODS = [1, 2, 3, 5, 10]
ROLLING_WINDOWS = [5, 10, 20]

# Target Variable
TARGET_THRESHOLD = 0.0  # Percentage threshold for classification (0% = up/down)

# Model Training Settings - ANTI-OVERFITTING MEASURES
MODEL_CONFIGS = {
    'logistic_regression': {
        'C': [0.001, 0.01, 0.1, 1.0, 10.0],
        'penalty': ['l1', 'l2'],
        'solver': ['liblinear', 'saga'],
        'max_iter': 1000,
        'class_weight': 'balanced'  # Handle imbalanced data
    },
    'random_forest': {
        'n_estimators': [100, 200, 300],
        'max_depth': [5, 10, 15, 20],  # Limit depth to prevent overfitting
        'min_samples_split': [10, 20, 50],  # Require more samples to split
        'min_samples_leaf': [5, 10, 20],  # Require more samples in leaf
        'max_features': ['sqrt', 'log2'],  # Limit features per tree
        'class_weight': 'balanced',
        'bootstrap': True,
        'oob_score': True  # Out-of-bag score for validation
    },
    'xgboost': {
        'n_estimators': [100, 200, 300],
        'max_depth': [3, 5, 7],  # Shallow trees prevent overfitting
        'learning_rate': [0.01, 0.05, 0.1],  # Lower learning rate
        'subsample': [0.6, 0.8, 1.0],  # Row subsampling
        'colsample_bytree': [0.6, 0.8, 1.0],  # Column subsampling
        'min_child_weight': [3, 5, 7],  # Minimum sum of weights in child
        'gamma': [0, 0.1, 0.2],  # Minimum loss reduction for split
        'reg_alpha': [0, 0.1, 0.5],  # L1 regularization
        'reg_lambda': [1, 2, 5],  # L2 regularization
        'scale_pos_weight': None,  # Will be calculated based on class imbalance
        'eval_metric': 'logloss'
    }
}

# Cross-Validation Settings - WALK-FORWARD VALIDATION
CV_SETTINGS = {
    'n_splits': 5,
    'test_size': 252,  # ~1 year of trading days
    'gap': 0  # No gap between train and test (can add if needed)
}

# Early Stopping for XGBoost (prevent overfitting)
EARLY_STOPPING_ROUNDS = 50
VALIDATION_FRACTION = 0.2

# Feature Selection - Reduce dimensionality
FEATURE_SELECTION = {
    'enabled': True,
    'method': 'importance',  # 'importance', 'correlation', or 'recursive'
    'max_features': 30,  # Limit number of features
    'correlation_threshold': 0.95  # Remove highly correlated features
}

# Trading Strategy Settings
TRADING_CONFIG = {
    'initial_capital': 10000,
    'commission': 0.001,  # 0.1% per trade
    'slippage': 0.0005,  # 0.05% slippage
    'position_size': 1.0,  # Fraction of capital per trade
    'stop_loss': None,  # Optional stop loss
    'take_profit': None  # Optional take profit
}

# Evaluation Metrics
METRICS = [
    'accuracy',
    'precision',
    'recall',
    'f1',
    'roc_auc',
    'log_loss'
]

# Random Seed for Reproducibility
RANDOM_STATE = 42

# Logging
LOG_LEVEL = "INFO"
