"""
Model Training Module with Anti-Overfitting Measures
Trains ML models with extensive validation
"""

import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score, 
                             f1_score, roc_auc_score, classification_report)
import matplotlib.pyplot as plt
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent / 'src'))
from src.config import *


class ModelTrainer:
    """Train ML models with anti-overfitting measures"""
    
    def __init__(self, data):
        self.data = data.copy()
        self.models = {}
        self.results = {}
        self.scaler = StandardScaler()
        
    def prepare_data(self):
        """Split data into train/test with time-based split"""
        print("\n" + "="*60)
        print("DATA PREPARATION")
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
        
        self.X_train = X[train_mask]
        self.X_test = X[test_mask]
        self.y_train = y[train_mask]
        self.y_test = y[test_mask]
        
        print(f"\n📊 Train set: {len(self.X_train)} samples, {self.X_train.shape[1]} features")
        print(f"📊 Test set: {len(self.X_test)} samples")
        print(f"\nTrain target distribution:\n{self.y_train.value_counts(normalize=True)}")
        
        # Scale features
        print("\n🔄 Scaling features...")
        self.X_train_scaled = self.scaler.fit_transform(self.X_train)
        self.X_test_scaled = self.scaler.transform(self.X_test)
        
        return feature_cols
    
    def train_logistic_regression(self):
        """Train Logistic Regression with regularization"""
        print("\n" + "="*60)
        print("🤖 TRAINING: Logistic Regression")
        print("="*60)
        
        lr = LogisticRegression(
            C=1.0,
            penalty='l2',
            solver='liblinear',
            max_iter=1000,
            class_weight='balanced',
            random_state=RANDOM_STATE
        )
        
        lr.fit(self.X_train_scaled, self.y_train)
        self.models['logistic_regression'] = lr
        
        print(f"✓ Logistic Regression trained")
        return lr
    
    def train_random_forest(self):
        """Train Random Forest with constraints"""
        print("\n" + "="*60)
        print("🌲 TRAINING: Random Forest")
        print("="*60)
        
        rf = RandomForestClassifier(
            n_estimators=200,
            max_depth=10,
            min_samples_split=20,
            min_samples_leaf=10,
            max_features='sqrt',
            class_weight='balanced',
            bootstrap=True,
            oob_score=True,
            random_state=RANDOM_STATE,
            n_jobs=-1
        )
        
        rf.fit(self.X_train_scaled, self.y_train)
        self.models['random_forest'] = rf
        
        print(f"✓ Random Forest trained")
        print(f"✓ OOB Score: {rf.oob_score_:.4f}")
        return rf
    
    def train_xgboost(self):
        """Train XGBoost with regularization"""
        print("\n" + "="*60)
        print("⚡ TRAINING: XGBoost")
        print("="*60)
        
        scale_pos_weight = len(self.y_train[self.y_train == 0]) / len(self.y_train[self.y_train == 1])
        
        xgb = XGBClassifier(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            min_child_weight=5,
            gamma=0.1,
            reg_alpha=0.1,
            reg_lambda=2,
            scale_pos_weight=scale_pos_weight,
            random_state=RANDOM_STATE,
            eval_metric='logloss',
            use_label_encoder=False
        )
        
        xgb.fit(self.X_train_scaled, self.y_train)
        self.models['xgboost'] = xgb
        
        print(f"✓ XGBoost trained")
        return xgb
    
    def evaluate_model(self, model_name, model):
        """Evaluate model on test set"""
        print(f"\n{'='*60}")
        print(f"📈 EVALUATION: {model_name.upper()}")
        print(f"{'='*60}")
        
        # Predictions
        y_pred = model.predict(self.X_test_scaled)
        y_pred_proba = model.predict_proba(self.X_test_scaled)[:, 1]
        
        # Calculate metrics
        metrics = {
            'accuracy': accuracy_score(self.y_test, y_pred),
            'precision': precision_score(self.y_test, y_pred, zero_division=0),
            'recall': recall_score(self.y_test, y_pred, zero_division=0),
            'f1': f1_score(self.y_test, y_pred, zero_division=0),
            'roc_auc': roc_auc_score(self.y_test, y_pred_proba)
        }
        
        # Print metrics
        print("\n📊 Test Set Performance:")
        for metric_name, value in metrics.items():
            print(f"   {metric_name.upper()}: {value:.4f}")
        
        # Store results
        self.results[model_name] = {
            'metrics': metrics,
            'predictions': y_pred,
            'probabilities': y_pred_proba
        }
        
        return metrics
    
    def plot_feature_importance(self, model_name, top_n=15):
        """Plot feature importance for tree-based models"""
        if model_name not in ['random_forest', 'xgboost']:
            return
        
        model = self.models[model_name]
        importance = model.feature_importances_
        feature_names = self.X_train.columns
        
        importance_df = pd.DataFrame({
            'Feature': feature_names,
            'Importance': importance
        }).sort_values('Importance', ascending=False)
        
        plt.figure(figsize=(10, 8))
        plt.barh(range(top_n), importance_df['Importance'].head(top_n))
        plt.yticks(range(top_n), importance_df['Feature'].head(top_n))
        plt.xlabel('Importance')
        plt.title(f'{model_name.upper()} - Top {top_n} Features')
        plt.gca().invert_yaxis()
        plt.tight_layout()
        
        plt.savefig(PLOTS_DIR / f'{model_name}_feature_importance.png', dpi=300, bbox_inches='tight')
        print(f"\n📊 Feature importance plot saved")
        plt.close()
        
        return importance_df
    
    def save_models(self):
        """Save trained models"""
        print("\n" + "="*60)
        print("💾 SAVING MODELS")
        print("="*60)
        
        joblib.dump(self.scaler, MODELS_DIR / 'scaler.pkl')
        print("✓ Scaler saved")
        
        for model_name, model in self.models.items():
            joblib.dump(model, MODELS_DIR / f'{model_name}_model.pkl')
            print(f"✓ {model_name} saved")
    
    def run(self):
        """Execute full training pipeline"""
        print("\n" + "="*80)
        print("🤖 ML MODEL TRAINING - ANTI-OVERFITTING MODE")
        print("="*80)
        
        # Prepare data
        feature_cols = self.prepare_data()
        
        # Train models
        self.train_logistic_regression()
        self.train_random_forest()
        self.train_xgboost()
        
        # Evaluate all models
        print("\n" + "="*80)
        print("📊 MODEL EVALUATION ON TEST SET")
        print("="*80)
        
        for model_name, model in self.models.items():
            self.evaluate_model(model_name, model)
            
            if model_name in ['random_forest', 'xgboost']:
                self.plot_feature_importance(model_name)
        
        # Save models
        self.save_models()
        
        # Comparison
        self.print_comparison()
        
        return self.models, self.results
    
    def print_comparison(self):
        """Print comparison of all models"""
        print("\n" + "="*80)
        print("🏆 MODEL COMPARISON")
        print("="*80)
        
        comparison_df = pd.DataFrame({
            model_name: results['metrics']
            for model_name, results in self.results.items()
        }).T
        
        print("\n", comparison_df.round(4))
        
        # Find best model
        best_model = comparison_df['roc_auc'].idxmax()
        best_score = comparison_df.loc[best_model, 'roc_auc']
        
        print(f"\n🥇 BEST MODEL: {best_model.upper()}")
        print(f"   ROC-AUC: {best_score:.4f}")
        print(f"   Accuracy: {comparison_df.loc[best_model, 'accuracy']:.4f}")
        
        comparison_df.to_csv(REPORTS_DIR / 'model_comparison.csv')
        print(f"\n💾 Comparison saved to {REPORTS_DIR / 'model_comparison.csv'}")


if __name__ == "__main__":
    data_path = PROCESSED_DATA_DIR / f"{TICKER}_processed_data.csv"
    data = pd.read_csv(data_path, parse_dates=['Date'])
    
    trainer = ModelTrainer(data)
    models, results = trainer.run()
    
    print("\n" + "="*80)
    print("✅ MODEL TRAINING COMPLETE!")
    print("="*80)
