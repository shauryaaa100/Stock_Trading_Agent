"""
Flask Application for ML Trading Strategy
Main application file with routes and API endpoints
"""

import warnings
warnings.filterwarnings('ignore')

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
import json
import sys
from datetime import datetime
import traceback

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from src.data.data_collector import DataCollector
from src.features.feature_engineering import FeatureEngineer
import src.config as project_config
from train_enhanced import EnhancedModelTrainer
from src.backtesting.backtest_engine import Backtester

# Import project configuration constants
TICKER = project_config.TICKER
START_DATE = project_config.START_DATE
END_DATE = project_config.END_DATE
TRAIN_END_DATE = project_config.TRAIN_END_DATE
TEST_START_DATE = project_config.TEST_START_DATE
MODELS_DIR = project_config.MODELS_DIR
PROCESSED_DATA_DIR = project_config.PROCESSED_DATA_DIR
REPORTS_DIR = project_config.REPORTS_DIR
PLOTS_DIR = project_config.PLOTS_DIR

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
CORS(app)

# Global variables for caching
cached_data = None
cached_models = {}
cached_results = {}


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def load_models():
    """Load trained models from disk"""
    global cached_models
    
    try:
        if MODELS_DIR.exists():
            # Load enhanced models first
            for model_file in MODELS_DIR.glob('enhanced_*_model.pkl'):
                model_name = model_file.stem.replace('enhanced_', '').replace('_model', '')
                cached_models[model_name] = joblib.load(model_file)
                print(f"Loaded enhanced model: {model_name}")
            
            # Load enhanced scaler
            enhanced_scaler_path = MODELS_DIR / 'enhanced_scaler.pkl'
            if enhanced_scaler_path.exists():
                cached_models['scaler'] = joblib.load(enhanced_scaler_path)
                print(f"Loaded enhanced scaler")
            
            # Load feature selector
            selector_path = MODELS_DIR / 'feature_selector.pkl'
            if selector_path.exists():
                cached_models['feature_selector'] = joblib.load(selector_path)
                print(f"Loaded feature selector")
        
        print(f"Total models loaded: {len([k for k in cached_models.keys() if k not in ['scaler', 'feature_selector']])}")
        return True
    except Exception as e:
        print(f"Error loading models: {e}")
        return False


def get_latest_data():
    """Get the latest processed data"""
    global cached_data
    
    if cached_data is not None:
        return cached_data
    
    data_path = PROCESSED_DATA_DIR / f"{TICKER}_processed_data.csv"
    if data_path.exists():
        cached_data = pd.read_csv(data_path, parse_dates=['Date'])
        return cached_data
    
    return None


# ============================================================================
# WEB ROUTES
# ============================================================================

@app.route('/')
def index():
    """Main dashboard page"""
    data = get_latest_data()
    load_models()
    
    # Get basic statistics
    stats = {
        'data_available': data is not None,
        'models_trained': len(cached_models) > 0,
        'total_records': len(data) if data is not None else 0,
        'ticker': TICKER,
        'train_end': TRAIN_END_DATE,
        'test_start': TEST_START_DATE
    }
    
    return render_template('index.html', stats=stats)


@app.route('/dashboard')
def dashboard():
    """Interactive dashboard with charts and metrics"""
    data = get_latest_data()
    
    # Load model comparison results
    comparison_path = REPORTS_DIR / 'model_comparison.csv'
    model_metrics = None
    if comparison_path.exists():
        model_metrics = pd.read_csv(comparison_path, index_col=0)
    
    return render_template('dashboard.html', 
                         data_available=data is not None,
                         models_available=len(cached_models) > 0,
                         metrics=model_metrics)


@app.route('/train')
def train_page():
    """Model training page"""
    return render_template('train.html')


@app.route('/predict')
def predict_page():
    """Prediction page"""
    load_models()
    # Filter out scaler and feature_selector, only show actual models
    models_available = [name for name in cached_models.keys() 
                       if name not in ['scaler', 'feature_selector']]
    return render_template('predict.html', models=models_available)


@app.route('/backtest')
def backtest_page():
    """Backtesting page"""
    load_models()
    # Filter out scaler and feature_selector, only show actual models
    models_available = [name for name in cached_models.keys() 
                       if name not in ['scaler', 'feature_selector']]
    return render_template('backtest.html', models=models_available)


@app.route('/data')
def data_page():
    """Data collection and exploration page"""
    data = get_latest_data()
    return render_template('data.html', data_available=data is not None)


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/api/status')
def api_status():
    """Get application status"""
    data = get_latest_data()
    load_models()
    
    return jsonify({
        'status': 'running',
        'data_available': data is not None,
        'data_records': len(data) if data is not None else 0,
        'models_available': list(cached_models.keys()),
        'ticker': TICKER,
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/collect-data', methods=['POST'])
def api_collect_data():
    """Collect market data"""
    global cached_data
    
    try:
        data = request.get_json()
        ticker = data.get('ticker', TICKER)
        start_date = data.get('start_date', START_DATE)
        end_date = data.get('end_date', END_DATE)
        force_download = data.get('force_download', False)
        
        # Collect data
        collector = DataCollector(ticker=ticker, start_date=start_date, end_date=end_date)
        raw_data = collector.run(force_download=force_download)
        
        # Engineer features
        engineer = FeatureEngineer(raw_data)
        processed_data = engineer.run()
        engineer.save_features(f"{ticker}_processed_data.csv")
        
        # Update cache
        cached_data = processed_data
        
        return jsonify({
            'success': True,
            'message': 'Data collected and processed successfully',
            'records': len(processed_data),
            'features': processed_data.shape[1],
            'ticker': ticker
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/api/train-models', methods=['POST'])
def api_train_models():
    """Train ML models using enhanced trainer"""
    global cached_models, cached_results
    
    try:
        data = get_latest_data()
        if data is None:
            return jsonify({
                'success': False,
                'error': 'No data available. Please collect data first.'
            }), 400
        
        # Train models using enhanced trainer
        trainer = EnhancedModelTrainer(data)
        models, results = trainer.run()
        
        # Update cache
        cached_models = models
        load_models()  # Reload from disk
        
        # Prepare results
        metrics_summary = {}
        for model_name, result in results.items():
            metrics_summary[model_name] = result['metrics']
        
        return jsonify({
            'success': True,
            'message': 'Enhanced models trained successfully',
            'models': list(models.keys()),
            'metrics': metrics_summary
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/api/predict', methods=['POST'])
def api_predict():
    """Make predictions with a trained model"""
    try:
        data = request.get_json()
        model_name = data.get('model_name')
        
        if not model_name or model_name not in cached_models:
            return jsonify({
                'success': False,
                'error': f'Model {model_name} not found. Available models: {list(cached_models.keys())}'
            }), 400
        
        # Get test data
        df = get_latest_data()
        if df is None:
            return jsonify({
                'success': False,
                'error': 'No data available'
            }), 400
        
        # Prepare features
        exclude_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 
                       'Adj Close', 'Target', 'Next_Return']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        test_mask = df['Date'] >= pd.to_datetime(TEST_START_DATE)
        X_test = df.loc[test_mask, feature_cols]
        y_test = df.loc[test_mask, 'Target']
        dates = df.loc[test_mask, 'Date']
        prices = df.loc[test_mask, 'Close']
        
        # Scale features
        scaler = cached_models.get('scaler')
        feature_selector = cached_models.get('feature_selector')
        
        if scaler:
            X_test_scaled = scaler.transform(X_test)
            # Apply feature selection if available
            if feature_selector:
                X_test_scaled = feature_selector.transform(X_test_scaled)
        else:
            X_test_scaled = X_test.values
        
        # Make predictions
        model = cached_models[model_name]
        probabilities = model.predict_proba(X_test_scaled)[:, 1]
        
        # Load enhanced model comparison to get optimized thresholds
        enhanced_path = REPORTS_DIR / 'enhanced_model_comparison.csv'
        if enhanced_path.exists():
            comparison_df = pd.read_csv(enhanced_path, index_col=0)
            if model_name in comparison_df.index and 'threshold' in comparison_df.columns:
                threshold = comparison_df.loc[model_name, 'threshold']
                print(f"Using optimized threshold {threshold} for {model_name}")
            else:
                threshold = 0.5
                print(f"Using default threshold 0.5 for {model_name}")
        else:
            threshold = 0.5
        
        # Apply optimized threshold
        predictions = (probabilities >= threshold).astype(int)
        
        # Calculate metrics
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
        
        metrics = {
            'accuracy': float(accuracy_score(y_test, predictions)),
            'precision': float(precision_score(y_test, predictions, zero_division=0)),
            'recall': float(recall_score(y_test, predictions, zero_division=0)),
            'f1': float(f1_score(y_test, predictions, zero_division=0)),
            'roc_auc': float(roc_auc_score(y_test, probabilities)),
            'threshold': float(threshold)
        }
        
        # Prepare results
        results = {
            'dates': dates.dt.strftime('%Y-%m-%d').tolist(),
            'prices': prices.tolist(),
            'predictions': predictions.tolist(),
            'probabilities': probabilities.tolist(),
            'actual': y_test.tolist()
        }
        
        return jsonify({
            'success': True,
            'model': model_name,
            'metrics': metrics,
            'predictions': results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/api/metrics')
def api_metrics():
    """Get model comparison metrics"""
    try:
        # Try enhanced model comparison first
        enhanced_path = REPORTS_DIR / 'enhanced_model_comparison.csv'
        comparison_path = REPORTS_DIR / 'model_comparison.csv'
        
        if enhanced_path.exists():
            metrics_df = pd.read_csv(enhanced_path, index_col=0)
        elif comparison_path.exists():
            metrics_df = pd.read_csv(comparison_path, index_col=0)
        else:
            return jsonify({
                'success': False,
                'error': 'No model comparison data available. Train models first.'
            }), 404
        
        metrics_dict = metrics_df.to_dict('index')
        
        return jsonify({
            'success': True,
            'metrics': metrics_dict
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/data-stats')
def api_data_stats():
    """Get data statistics"""
    try:
        data = get_latest_data()
        if data is None:
            return jsonify({
                'success': False,
                'error': 'No data available'
            }), 404
        
        # Calculate statistics
        stats = {
            'total_records': int(len(data)),
            'features': int(data.shape[1]),
            'date_range': {
                'start': data['Date'].min().strftime('%Y-%m-%d'),
                'end': data['Date'].max().strftime('%Y-%m-%d')
            },
            'missing_values': int(data.isnull().sum().sum())
        }
        
        # Add target distribution if Target column exists
        if 'Target' in data.columns:
            stats['target_distribution'] = {int(k): int(v) for k, v in data['Target'].value_counts().to_dict().items()}
        else:
            stats['target_distribution'] = {}
        
        # Recent data - ensure columns exist
        available_cols = ['Date']
        for col in ['Close', 'Volume', 'Target']:
            if col in data.columns:
                available_cols.append(col)
        
        recent_data = data.tail(100)[available_cols].copy()
        recent_data['Date'] = recent_data['Date'].dt.strftime('%Y-%m-%d')
        
        return jsonify({
            'success': True,
            'stats': stats,
            'recent_data': recent_data.to_dict('records')
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/api/chart-data/<chart_type>')
def api_chart_data(chart_type):
    """Get data for various charts"""
    try:
        data = get_latest_data()
        if data is None:
            return jsonify({'success': False, 'error': 'No data available'}), 404
        
        if chart_type == 'price':
            # Price chart data
            chart_data = data[['Date', 'Close', 'Volume']].tail(500).copy()
            chart_data['Date'] = chart_data['Date'].dt.strftime('%Y-%m-%d')
            return jsonify({
                'success': True,
                'data': chart_data.to_dict('records')
            })
        
        elif chart_type == 'feature-importance':
            # Load feature importance from plots
            importance_files = list(PLOTS_DIR.glob('*feature_importance.png'))
            if importance_files:
                return jsonify({
                    'success': True,
                    'files': [f.name for f in importance_files]
                })
        
        return jsonify({'success': False, 'error': f'Unknown chart type: {chart_type}'}), 400
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/download-report/<report_type>')
def api_download_report(report_type):
    """Download reports"""
    try:
        if report_type == 'model-comparison':
            file_path = REPORTS_DIR / 'model_comparison.csv'
        else:
            return jsonify({'error': 'Unknown report type'}), 400
        
        if not file_path.exists():
            return jsonify({'error': 'Report not found'}), 404
        
        return send_file(file_path, as_attachment=True)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/backtest', methods=['POST'])
def api_backtest():
    """Run backtesting for a model"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'error': 'No JSON data received'
            }), 400
            
        model_name = data.get('model_name')
        initial_capital = float(data.get('initial_capital', 10000))
        commission = float(data.get('commission', 0.001))
        slippage = float(data.get('slippage', 0.0005))
        
        print(f"Backtest request: model={model_name}, capital={initial_capital}, commission={commission}, slippage={slippage}")
        
        if not model_name or model_name not in cached_models:
            available_models = [k for k in cached_models.keys() if k not in ['scaler', 'feature_selector']]
            return jsonify({
                'success': False,
                'error': f'Model {model_name} not found. Available: {available_models}'
            }), 400
        
        # Get data
        df = get_latest_data()
        if df is None:
            return jsonify({
                'success': False,
                'error': 'No data available. Please collect data first.'
            }), 400
        
        print(f"Data loaded: {len(df)} rows")
        
        # Prepare features
        exclude_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 
                       'Adj Close', 'Target', 'Next_Return']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        test_mask = df['Date'] >= pd.to_datetime(TEST_START_DATE)
        X_test = df.loc[test_mask, feature_cols]
        y_test = df.loc[test_mask, 'Target']
        test_data = df.loc[test_mask, ['Date', 'Close']].copy()
        test_data.reset_index(drop=True, inplace=True)
        prices = df.loc[test_mask, 'Close'].values
        
        print(f"Test data: {len(test_data)} samples")
        
        # Scale and select features
        scaler = cached_models.get('scaler')
        feature_selector = cached_models.get('feature_selector')
        
        if scaler:
            X_test_scaled = scaler.transform(X_test)
            if feature_selector:
                X_test_scaled = feature_selector.transform(X_test_scaled)
        else:
            X_test_scaled = X_test.values
        
        # Load threshold
        enhanced_path = REPORTS_DIR / 'enhanced_model_comparison.csv'
        threshold = 0.5
        if enhanced_path.exists():
            comparison_df = pd.read_csv(enhanced_path, index_col=0)
            if model_name in comparison_df.index and 'threshold' in comparison_df.columns:
                threshold = comparison_df.loc[model_name, 'threshold']
        
        print(f"Using threshold: {threshold}")
        
        # Make predictions
        model = cached_models[model_name]
        probabilities = model.predict_proba(X_test_scaled)[:, 1]
        predictions = (probabilities >= threshold).astype(int)
        
        print(f"Predictions made: {len(predictions)} samples")
        
        # Run backtest
        backtester = Backtester(
            initial_capital=initial_capital,
            commission=commission,
            slippage=slippage
        )
        
        print("Running backtest simulation...")
        results = backtester.run_backtest(test_data, predictions, probabilities, prices)
        print("Backtest complete")
        
        # Calculate buy-and-hold comparison
        buy_hold_return = ((prices[-1] - prices[0]) / prices[0]) * 100
        buy_hold_final = initial_capital * (1 + buy_hold_return / 100)
        
        results['buy_hold'] = {
            'return': float(buy_hold_return),
            'final_capital': float(buy_hold_final)
        }
        
        # Convert numpy types to native Python types for JSON serialization
        def convert_to_json_serializable(obj):
            """Recursively convert numpy types to Python types"""
            if isinstance(obj, dict):
                return {k: convert_to_json_serializable(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_json_serializable(item) for item in obj]
            elif isinstance(obj, (np.integer, np.int64, np.int32)):
                return int(obj)
            elif isinstance(obj, (np.floating, np.float64, np.float32)):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif pd.isna(obj):
                return None
            else:
                return obj
        
        results = convert_to_json_serializable(results)
        
        print(f"Backtest results: Return={results['total_return']:.2f}%, Trades={results['num_trades']}")
        
        return jsonify({
            'success': True,
            'model': model_name,
            'backtest_results': results
        })
        
    except Exception as e:
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"BACKTEST ERROR: {error_msg}")
        print(error_trace)
        return jsonify({
            'success': False,
            'error': error_msg,
            'traceback': error_trace
        }), 500


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500


# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*80)
    print("🚀 ML Trading Strategy - Flask Application")
    print("="*80)
    print(f"\n📊 Ticker: {TICKER}")
    print(f"🌐 Server starting on http://127.0.0.1:5000")
    print("\n" + "="*80)
    
    # Load existing models and data
    load_models()
    get_latest_data()
    
    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
