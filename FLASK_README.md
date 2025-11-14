# ML Trading Strategy Flask Application

## Overview
A full-fledged Flask web application for machine learning-based stock trading strategy. Train multiple ML models (Logistic Regression, Random Forest, XGBoost), make predictions, and visualize results through an interactive web dashboard.

## Features

### 🤖 Machine Learning Models
- **Logistic Regression** - Linear classifier with L2 regularization
- **Random Forest** - Ensemble method with anti-overfitting measures
- **XGBoost** - Gradient boosting with early stopping

### 📊 Web Interface
- **Dashboard** - Real-time performance metrics and visualizations
- **Data Collection** - Download and process market data
- **Model Training** - Train models with progress tracking
- **Predictions** - Generate and analyze predictions
- **Interactive Charts** - Price history, metrics comparison, feature importance

### 🛡️ Anti-Overfitting Measures
- Time-series cross-validation
- L1/L2 regularization
- Feature importance analysis
- Walk-forward validation
- Out-of-bag scoring (Random Forest)
- Early stopping (XGBoost)

### 🔧 Technical Features
- RESTful API endpoints
- Real-time training logs
- Model performance comparison
- Data visualization with Chart.js
- Responsive Bootstrap UI
- CSV export functionality

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone or navigate to the project directory**
   ```bash
   cd "ml project"
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv e1
   source e1/bin/activate  # On Linux/Mac
   # or
   e1\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables (optional)**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

## Usage

### Quick Start

**Option 1: Using the start script (Linux/Mac)**
```bash
chmod +x start.sh
./start.sh
```

**Option 2: Manual start**
```bash
python app.py
```

The application will be available at `http://127.0.0.1:5000`

### Step-by-Step Workflow

1. **Collect Data**
   - Navigate to the "Data" page
   - Enter ticker symbol (e.g., SPY, AAPL, MSFT)
   - Set date range
   - Click "Collect Data"

2. **Train Models**
   - Go to "Train Models" page
   - Click "Start Training"
   - Wait for training to complete
   - View metrics and performance

3. **Make Predictions**
   - Visit "Predictions" page
   - Select a trained model
   - Click "Generate Predictions"
   - Analyze results and charts

4. **View Dashboard**
   - Check "Dashboard" for overview
   - View all metrics in one place
   - Compare model performance

### API Endpoints

#### Status
- `GET /api/status` - Get application status

#### Data Collection
- `POST /api/collect-data` - Collect market data
  ```json
  {
    "ticker": "SPY",
    "start_date": "2010-01-01",
    "end_date": "2024-12-31",
    "force_download": false
  }
  ```

#### Model Training
- `POST /api/train-models` - Train all models

#### Predictions
- `POST /api/predict` - Make predictions
  ```json
  {
    "model_name": "xgboost"
  }
  ```

#### Metrics & Data
- `GET /api/metrics` - Get model comparison metrics
- `GET /api/data-stats` - Get data statistics
- `GET /api/chart-data/<chart_type>` - Get chart data

#### Reports
- `GET /api/download-report/<report_type>` - Download reports

## Project Structure

```
ml project/
├── app.py                      # Main Flask application
├── config.py                   # Flask configuration
├── requirements.txt            # Python dependencies
├── start.sh                    # Start script (Linux/Mac)
├── .env.example               # Environment variables template
│
├── src/                       # Source code
│   ├── config.py             # Project configuration
│   ├── data/
│   │   └── data_collector.py # Data collection module
│   └── features/
│       └── feature_engineering.py
│
├── templates/                 # HTML templates
│   ├── base.html             # Base template
│   ├── index.html            # Home page
│   ├── dashboard.html        # Dashboard page
│   ├── train.html            # Training page
│   ├── predict.html          # Predictions page
│   ├── data.html             # Data page
│   ├── 404.html              # 404 error page
│   └── 500.html              # 500 error page
│
├── static/                    # Static assets
│   ├── css/
│   │   └── style.css         # Custom styles
│   └── js/
│       └── main.js           # JavaScript utilities
│
├── data/                      # Data storage
│   ├── raw/                  # Raw market data
│   └── processed/            # Processed features
│
└── results/                   # Model outputs
    ├── models/               # Trained models
    ├── plots/                # Visualizations
    └── reports/              # Performance reports
```

## Configuration

### Application Settings (`src/config.py`)

- **Data Settings**: Ticker symbol, date ranges
- **Model Settings**: Hyperparameters for each model
- **Feature Engineering**: Technical indicators, lag periods
- **Cross-Validation**: Time-series split settings

### Flask Settings (`config.py`)

- **Debug Mode**: Development/production settings
- **Secret Key**: Session encryption
- **CORS**: Cross-origin resource sharing
- **Cache**: Response caching settings

## Models

### Logistic Regression
- L2 regularization (C=1.0)
- Balanced class weights
- liblinear solver
- Fast training, interpretable

### Random Forest
- 200 estimators
- Max depth: 10
- Min samples split: 20
- Out-of-bag scoring
- Feature importance

### XGBoost
- 200 estimators
- Max depth: 5
- Learning rate: 0.05
- L1/L2 regularization
- Early stopping
- Feature subsampling

## Technical Indicators

- **Moving Averages**: SMA (5, 10, 20, 50, 200), EMA (12, 26)
- **Momentum**: RSI (14), Stochastic Oscillator
- **Volatility**: Bollinger Bands, ATR
- **Trend**: MACD (12, 26, 9)
- **Volume**: OBV, Volume SMA

## Performance Metrics

- Accuracy
- Precision
- Recall
- F1 Score
- ROC-AUC

## Production Deployment

### Using Gunicorn (Linux/Mac)
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Environment Variables
Set these in production:
```bash
export FLASK_ENV=production
export SECRET_KEY=your-production-secret-key
```

### Security Considerations
1. Change `SECRET_KEY` in production
2. Enable HTTPS
3. Set `SESSION_COOKIE_SECURE=True`
4. Configure proper CORS origins
5. Use environment variables for sensitive data

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 5000
lsof -i :5000
# Kill the process
kill -9 <PID>
```

### Module Not Found
```bash
# Ensure virtual environment is activated
source e1/bin/activate
# Reinstall dependencies
pip install -r requirements.txt
```

### No Data Available
1. Navigate to Data page
2. Click "Collect Data"
3. Wait for download to complete
4. Then train models

## Contributing

Suggestions for improvements:
- Additional ML models (LSTM, Prophet)
- Real-time data streaming
- Backtesting engine
- Portfolio optimization
- More technical indicators
- Email notifications
- User authentication

## License

This project is for educational purposes.

## Acknowledgments

- **yfinance** for market data
- **scikit-learn** for ML models
- **XGBoost** for gradient boosting
- **Flask** for web framework
- **Chart.js** for visualizations
- **Bootstrap** for UI components

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Examine browser console for errors
4. Check Flask logs for server errors

---

**Built with ❤️ using Python, Flask, and Machine Learning**
