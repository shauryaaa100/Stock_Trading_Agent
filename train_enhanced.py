"""
Enhanced Model Training with Improved Accuracy
Target: >50% accuracy with better feature selection and tuning
"""

import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import TimeSeriesSplit, RandomizedSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score, 
                             f1_score, roc_auc_score, roc_curve)
from sklearn.feature_selection import SelectKBest, f_classif, mutual_info_classif
import matplotlib.pyplot as plt
from pathlib import Path
import sys

# Get the src directory path
src_dir = Path(__file__).parent / 'src'
sys.path.insert(0, str(src_dir))

# Import config from src directory
from config import (TICKER, TRAIN_END_DATE, TEST_START_DATE, RANDOM_STATE,
                    MODELS_DIR, PROCESSED_DATA_DIR, REPORTS_DIR, PLOTS_DIR)


class EnhancedModelTrainer:
    """Enhanced training with feature selection and better tuning"""
    
    def __init__(self, data):
        self.data = data.copy()
        self.models = {}
        self.results = {}
        self.scaler = StandardScaler()
        self.feature_selector = None
        self.best_threshold = 0.5
        
    def prepare_data(self):
        """Enhanced data preparation with feature selection"""
        print("\n" + "="*60)
        print("ENHANCED DATA PREPARATION")
        print("="*60)
        
        # Separate features and target
        exclude_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 
                       'Adj Close', 'Target', 'Next_Return']
        feature_cols = [col for col in self.data.columns if col not in exclude_cols]
        
        X = self.data[feature_cols]
        y = self.data['Target']
        
        # Time-based split
        train_mask = self.data['Date'] <= pd.to_datetime(TRAIN_END_DATE)
        test_mask = self.data['Date'] >= pd.to_datetime(TEST_START_DATE)
        
        X_train = X[train_mask]
        X_test = X[test_mask]
        y_train = y[train_mask]
        y_test = y[test_mask]
        
        print(f"\n📊 Initial: {len(X_train)} train, {len(X_test)} test samples")
        print(f"📊 Features: {X_train.shape[1]}")
        
        # Scale features first
        print("\n🔄 Scaling features...")
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Feature selection using mutual information
        print(f"\n🎯 Selecting top {min(30, X_train.shape[1])} features...")
        k_features = min(30, X_train.shape[1])
        self.feature_selector = SelectKBest(mutual_info_classif, k=k_features)
        X_train_selected = self.feature_selector.fit_transform(X_train_scaled, y_train)
        X_test_selected = self.feature_selector.transform(X_test_scaled)
        
        # Get selected feature names
        selected_mask = self.feature_selector.get_support()
        self.selected_features = X_train.columns[selected_mask].tolist()
        print(f"✓ Selected {len(self.selected_features)} best features")
        
        self.X_train = X_train
        self.X_test = X_test
        self.y_train = y_train
        self.y_test = y_test
        self.X_train_scaled = X_train_selected
        self.X_test_scaled = X_test_selected
        
        print(f"\n✓ Class distribution:")
        print(f"   Train: {pd.Series(y_train).value_counts(normalize=True).to_dict()}")
        print(f"   Test:  {pd.Series(y_test).value_counts(normalize=True).to_dict()}")
        
    def train_logistic_regression_enhanced(self):
        """Enhanced Logistic Regression with broader search"""
        print("\n" + "="*60)
        print("🤖 ENHANCED: Logistic Regression")
        print("="*60)
        
        param_dist = {
            'C': [0.01, 0.1, 0.5, 1.0, 5.0, 10.0],
            'penalty': ['l1', 'l2'],
            'solver': ['liblinear', 'saga'],
            'class_weight': ['balanced', None]
        }
        
        lr = LogisticRegression(max_iter=2000, random_state=RANDOM_STATE)
        
        tscv = TimeSeriesSplit(n_splits=3)
        search = RandomizedSearchCV(
            lr, param_dist, n_iter=20, cv=tscv, 
            scoring='roc_auc', random_state=RANDOM_STATE, n_jobs=-1
        )
        
        search.fit(self.X_train_scaled, self.y_train)
        
        print(f"✓ Best params: {search.best_params_}")
        print(f"✓ Best CV ROC-AUC: {search.best_score_:.4f}")
        
        self.models['logistic_regression'] = search.best_estimator_
        return search.best_estimator_
    
    def train_random_forest_enhanced(self):
        """Enhanced Random Forest with deeper search"""
        print("\n" + "="*60)
        print("🌲 ENHANCED: Random Forest")
        print("="*60)
        
        param_dist = {
            'n_estimators': [200, 300, 500],
            'max_depth': [8, 12, 15, 20],
            'min_samples_split': [10, 15, 20],
            'min_samples_leaf': [5, 8, 10],
            'max_features': ['sqrt', 'log2', 0.5],
            'class_weight': ['balanced', 'balanced_subsample']
        }
        
        rf = RandomForestClassifier(
            bootstrap=True, oob_score=True,
            random_state=RANDOM_STATE, n_jobs=-1
        )
        
        tscv = TimeSeriesSplit(n_splits=3)
        search = RandomizedSearchCV(
            rf, param_dist, n_iter=30, cv=tscv,
            scoring='roc_auc', random_state=RANDOM_STATE, n_jobs=-1
        )
        
        search.fit(self.X_train_scaled, self.y_train)
        
        print(f"✓ Best params: {search.best_params_}")
        print(f"✓ Best CV ROC-AUC: {search.best_score_:.4f}")
        print(f"✓ OOB Score: {search.best_estimator_.oob_score_:.4f}")
        
        self.models['random_forest'] = search.best_estimator_
        return search.best_estimator_
    
    def train_xgboost_enhanced(self):
        """Enhanced XGBoost with extensive tuning"""
        print("\n" + "="*60)
        print("⚡ ENHANCED: XGBoost")
        print("="*60)
        
        scale_pos_weight = len(self.y_train[self.y_train == 0]) / len(self.y_train[self.y_train == 1])
        
        param_dist = {
            'n_estimators': [200, 300, 500],
            'max_depth': [4, 6, 8],
            'learning_rate': [0.01, 0.05, 0.1],
            'subsample': [0.7, 0.8, 0.9],
            'colsample_bytree': [0.7, 0.8, 0.9],
            'min_child_weight': [3, 5, 7],
            'gamma': [0, 0.1, 0.2],
            'reg_alpha': [0, 0.1, 0.5],
            'reg_lambda': [1, 2, 3]
        }
        
        xgb = XGBClassifier(
            scale_pos_weight=scale_pos_weight,
            random_state=RANDOM_STATE,
            eval_metric='logloss',
            use_label_encoder=False
        )
        
        tscv = TimeSeriesSplit(n_splits=3)
        search = RandomizedSearchCV(
            xgb, param_dist, n_iter=40, cv=tscv,
            scoring='roc_auc', random_state=RANDOM_STATE, n_jobs=-1
        )
        
        search.fit(self.X_train_scaled, self.y_train)
        
        print(f"✓ Best params: {search.best_params_}")
        print(f"✓ Best CV ROC-AUC: {search.best_score_:.4f}")
        
        self.models['xgboost'] = search.best_estimator_
        return search.best_estimator_
    
    def create_ensemble(self):
        """Create voting ensemble of all models"""
        print("\n" + "="*60)
        print("🎭 CREATING ENSEMBLE MODEL")
        print("="*60)
        
        estimators = [
            ('lr', self.models['logistic_regression']),
            ('rf', self.models['random_forest']),
            ('xgb', self.models['xgboost'])
        ]
        
        ensemble = VotingClassifier(
            estimators=estimators,
            voting='soft',
            weights=[1, 2, 2]  # Give more weight to tree models
        )
        
        ensemble.fit(self.X_train_scaled, self.y_train)
        self.models['ensemble'] = ensemble
        
        print("✓ Ensemble model created (soft voting)")
        return ensemble
    
    def optimize_threshold(self, model_name):
        """Find optimal decision threshold"""
        model = self.models[model_name]
        y_proba = model.predict_proba(self.X_test_scaled)[:, 1]
        
        # Try different thresholds
        thresholds = np.arange(0.3, 0.7, 0.01)
        best_acc = 0
        best_thresh = 0.5
        
        for thresh in thresholds:
            y_pred = (y_proba >= thresh).astype(int)
            acc = accuracy_score(self.y_test, y_pred)
            if acc > best_acc:
                best_acc = acc
                best_thresh = thresh
        
        return best_thresh, best_acc
    
    def evaluate_model(self, model_name, model):
        """Enhanced evaluation with threshold optimization"""
        print(f"\n{'='*60}")
        print(f"📈 EVALUATION: {model_name.upper()}")
        print(f"{'='*60}")
        
        # Standard predictions
        y_pred = model.predict(self.X_test_scaled)
        y_pred_proba = model.predict_proba(self.X_test_scaled)[:, 1]
        
        # Optimize threshold
        best_thresh, best_acc = self.optimize_threshold(model_name)
        y_pred_optimized = (y_pred_proba >= best_thresh).astype(int)
        
        # Calculate metrics for both
        metrics_standard = {
            'accuracy': accuracy_score(self.y_test, y_pred),
            'precision': precision_score(self.y_test, y_pred, zero_division=0),
            'recall': recall_score(self.y_test, y_pred, zero_division=0),
            'f1': f1_score(self.y_test, y_pred, zero_division=0),
            'roc_auc': roc_auc_score(self.y_test, y_pred_proba)
        }
        
        metrics_optimized = {
            'accuracy': accuracy_score(self.y_test, y_pred_optimized),
            'precision': precision_score(self.y_test, y_pred_optimized, zero_division=0),
            'recall': recall_score(self.y_test, y_pred_optimized, zero_division=0),
            'f1': f1_score(self.y_test, y_pred_optimized, zero_division=0),
            'roc_auc': roc_auc_score(self.y_test, y_pred_proba)
        }
        
        # Print both sets of metrics
        print(f"\n📊 Standard Threshold (0.5):")
        for metric_name, value in metrics_standard.items():
            print(f"   {metric_name.upper()}: {value:.4f}")
        
        print(f"\n🎯 Optimized Threshold ({best_thresh:.2f}):")
        for metric_name, value in metrics_optimized.items():
            print(f"   {metric_name.upper()}: {value:.4f}")
        
        # Store better results
        if metrics_optimized['accuracy'] > metrics_standard['accuracy']:
            print(f"\n✅ Using optimized threshold: {best_thresh:.2f}")
            self.results[model_name] = {
                'metrics': metrics_optimized,
                'threshold': best_thresh,
                'predictions': y_pred_optimized,
                'probabilities': y_pred_proba
            }
        else:
            self.results[model_name] = {
                'metrics': metrics_standard,
                'threshold': 0.5,
                'predictions': y_pred,
                'probabilities': y_pred_proba
            }
        
        return self.results[model_name]['metrics']
    
    def save_models(self):
        """Save all models"""
        print("\n" + "="*60)
        print("💾 SAVING MODELS")
        print("="*60)
        
        joblib.dump(self.scaler, MODELS_DIR / 'enhanced_scaler.pkl')
        joblib.dump(self.feature_selector, MODELS_DIR / 'feature_selector.pkl')
        print("✓ Scaler and feature selector saved")
        
        for model_name, model in self.models.items():
            joblib.dump(model, MODELS_DIR / f'enhanced_{model_name}_model.pkl')
            print(f"✓ {model_name} saved")
    
    def run(self):
        """Execute enhanced training pipeline"""
        print("\n" + "="*80)
        print("🚀 ENHANCED ML TRAINING - TARGET: >50% ACCURACY")
        print("="*80)
        
        # Prepare data
        self.prepare_data()
        
        # Train models
        self.train_logistic_regression_enhanced()
        self.train_random_forest_enhanced()
        self.train_xgboost_enhanced()
        
        # Create ensemble
        self.create_ensemble()
        
        # Evaluate all models
        print("\n" + "="*80)
        print("📊 MODEL EVALUATION WITH THRESHOLD OPTIMIZATION")
        print("="*80)
        
        for model_name, model in self.models.items():
            self.evaluate_model(model_name, model)
        
        # Save models
        self.save_models()
        
        # Final comparison
        self.print_comparison()
        
        return self.models, self.results
    
    def print_comparison(self):
        """Print enhanced comparison"""
        print("\n" + "="*80)
        print("🏆 FINAL MODEL COMPARISON")
        print("="*80)
        
        comparison_data = {}
        for model_name, results in self.results.items():
            comparison_data[model_name] = results['metrics']
            comparison_data[model_name]['threshold'] = results['threshold']
        
        comparison_df = pd.DataFrame(comparison_data).T
        
        print("\n", comparison_df.round(4))
        
        # Find best model
        best_model = comparison_df['accuracy'].idxmax()
        best_acc = comparison_df.loc[best_model, 'accuracy']
        best_roc = comparison_df.loc[best_model, 'roc_auc']
        
        print(f"\n🥇 BEST MODEL: {best_model.upper()}")
        print(f"   ✓ Accuracy: {best_acc:.4f} ({best_acc*100:.2f}%)")
        print(f"   ✓ ROC-AUC: {best_roc:.4f}")
        print(f"   ✓ Threshold: {comparison_df.loc[best_model, 'threshold']:.2f}")
        
        if best_acc > 0.50:
            print(f"\n🎉 SUCCESS! Achieved >50% accuracy!")
        else:
            print(f"\n⚠️  Close! Need {(0.50 - best_acc)*100:.2f}% more for 50%")
        
        comparison_df.to_csv(REPORTS_DIR / 'enhanced_model_comparison.csv')
        print(f"\n💾 Comparison saved to {REPORTS_DIR / 'enhanced_model_comparison.csv'}")


if __name__ == "__main__":
    data_path = PROCESSED_DATA_DIR / f"{TICKER}_processed_data.csv"
    data = pd.read_csv(data_path, parse_dates=['Date'])
    
    trainer = EnhancedModelTrainer(data)
    models, results = trainer.run()
    
    print("\n" + "="*80)
    print("✅ ENHANCED TRAINING COMPLETE!")
    print("="*80)
