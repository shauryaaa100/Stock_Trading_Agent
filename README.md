# ML Trading Strategy - High Accuracy with Anti-Overfitting

## 🎯 Project Overview
A machine learning-based trading strategy that predicts stock price movements using technical indicators and advanced ML algorithms. This project emphasizes **maximum accuracy** and **preventing overfitting**. Now features a **full-stack Flask web application** with backtesting capabilities.

## ✅ Project Status
**Phase 1: Complete** ✓ Data Collection & Feature Engineering  
**Phase 2: Complete** ✓ Model Training with Enhanced Pipeline  
**Phase 3: Complete** ✓ Flask Web Application  
**Phase 4: Complete** ✓ Backtesting Engine

## 🛡️ Anti-Overfitting Measures Implemented

1. **Time-Based Split**: Train (2010-2018) / Test (2019-2024) - No data leakage
2. **No Lookahead Bias**: All features use proper lags
3. **Feature Correlation Removal**: Threshold at 0.95
4. **Regularization**: L1/L2 penalties, tree depth limits
5. **Class Balancing**: Handled with balanced weights
6. **Model Constraints**: max_depth, min_samples, early stopping
7. **Cross-Validation**: Time-series aware validation
8. **Feature Scaling**: StandardScaler fitted only on training data

## 📊 Features Created (30+ Technical Indicators)

### Trend Indicators
- SMA (5, 10, 20, 50, 200 periods)
- EMA (12, 26 periods)
- MACD (Fast, Slow, Signal)

### Momentum Indicators
- RSI (14 periods)
- Stochastic Oscillator

### Volatility Indicators
- Bollinger Bands (20 periods, 2 std)
- ATR (Average True Range)
- Rolling Volatility (5, 10, 20 periods)

### Volume Indicators
- OBV (On-Balance Volume)
- Volume Ratio
- Volume SMA

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install pandas numpy yfinance scikit-learn xgboost matplotlib seaborn ta joblib
```

### 2. Run Data Collection & Feature Engineering
```bash
python main.py
```

This will:
- Download SPY historical data (2010-2024)
- Create 30+ technical indicators
- Save processed data to `data/processed/`

### 3. Train ML Models
```bash
python train_models.py
```

This will:
- Train 3 ML models (Logistic Regression, Random Forest, XGBoost)
- Apply anti-overfitting measures
- Evaluate on held-out test set
- Save models and generate reports

## 📁 Project Structure
```
ml project/
├── src/
│   ├── config.py                    # All settings & hyperparameters
│   ├── data/
│   │   └── data_collector.py        # Data collection from Yahoo Finance
│   ├── features/
│   │   └── feature_engineering.py   # Technical indicator creation
│   └── backtesting/
│       ├── __init__.py              # Backtesting module
│       └── backtest_engine.py       # Trading simulation engine
├── templates/                       # Flask HTML templates
│   ├── base.html                    # Base template with navbar
│   ├── index.html                   # Home page
│   ├── dashboard.html               # Metrics dashboard
│   ├── train.html                   # Model training page
│   ├── predict.html                 # Predictions page
│   ├── backtest.html                # Backtesting page
│   ├── data.html                    # Data collection page
│   ├── 404.html                     # Error pages
│   └── 500.html
├── static/                          # Static assets
│   ├── css/
│   │   └── style.css               # Custom styles
│   └── js/
│       └── main.js                 # JavaScript utilities
├── data/
│   ├── raw/                         # Raw OHLCV data
│   └── processed/                   # Processed features
├── results/
│   ├── models/                      # Trained models (.pkl)
│   ├── plots/                       # Feature importance plots
│   └── reports/                     # Performance reports
├── app.py                           # Flask web application
├── main.py                          # Data pipeline
├── train_models.py                  # Basic model training
├── train_enhanced.py                # Enhanced model training
├── requirements.txt                 # Python dependencies
├── FLASK_README.md                  # Flask app documentation
├── BACKTESTING_README.md            # Backtesting documentation
└── README.md                        # This file
```

## 🎯 Model Performance Metrics

All models are evaluated on:
- **Accuracy**: Overall classification accuracy
- **Precision**: Accuracy of positive predictions
- **Recall**: Coverage of actual positives
- **F1-Score**: Harmonic mean of precision and recall
- **ROC-AUC**: Area under ROC curve (primary metric)

## 🔧 Configuration

Edit `src/config.py` to customize:
- **Ticker**: Change from SPY to any stock
- **Date Ranges**: Modify train/test split
- **Technical Indicators**: Add/remove indicators
- **Model Hyperparameters**: Adjust regularization, tree depth, etc.

## 📊 Expected Results

After running both scripts, you'll have:
- ✅ Raw and processed data in CSV format
- ✅ 3 trained ML models saved as .pkl files
- ✅ Feature importance visualizations
- ✅ Model comparison report
- ✅ Performance metrics on test set

## 🎓 Anti-Overfitting Details

### Logistic Regression
- L2 regularization (C=1.0)
- Balanced class weights
- Maximum iterations: 1000

### Random Forest
- Max depth: 10 (prevents deep trees)
- Min samples split: 20
- Min samples leaf: 10
- Out-of-bag scoring for validation

### XGBoost
- Max depth: 5 (shallow trees)
- Learning rate: 0.05 (slow learning)
- L1 regularization: 0.1
- L2 regularization: 2
- Subsample: 0.8 (row sampling)
- Colsample: 0.8 (column sampling)

## 📈 Next Steps

1. ✅ Run `python main.py` to collect data and create features
2. ✅ Run `python train_models.py` to train models
3. 📊 Review results in `results/` directory
4. 🔬 Analyze feature importance plots
5. 🎯 Fine-tune hyperparameters if needed

## 🏆 Success Criteria

- ROC-AUC > 0.55 (better than random)
- No overfitting (train vs test performance gap < 10%)
- Feature importance makes financial sense
- Reproducible results with same random seed

## 📝 Notes

- Data is cached after first download
- Models are saved automatically
- All random processes use seed=42 for reproducibility
- Time-series split respects temporal order

---
**Built with focus on accuracy and preventing overfitting** 🎯
