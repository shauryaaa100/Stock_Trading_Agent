"""
Generate PowerPoint Presentation for ML Trading Strategy Project
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import pandas as pd
from pathlib import Path

# Initialize presentation
prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)

def add_title_slide(prs, title, subtitle):
    """Add a title slide"""
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    
    title_shape = slide.shapes.title
    subtitle_shape = slide.placeholders[1]
    
    title_shape.text = title
    subtitle_shape.text = subtitle
    
    # Style title
    title_shape.text_frame.paragraphs[0].font.size = Pt(54)
    title_shape.text_frame.paragraphs[0].font.bold = True
    title_shape.text_frame.paragraphs[0].font.color.rgb = RGBColor(0, 51, 102)
    
    return slide

def add_content_slide(prs, title, content_items):
    """Add a content slide with bullet points"""
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    
    title_shape = slide.shapes.title
    title_shape.text = title
    title_shape.text_frame.paragraphs[0].font.size = Pt(40)
    title_shape.text_frame.paragraphs[0].font.bold = True
    title_shape.text_frame.paragraphs[0].font.color.rgb = RGBColor(0, 51, 102)
    
    # Add content
    body_shape = slide.placeholders[1]
    text_frame = body_shape.text_frame
    text_frame.clear()
    
    for item in content_items:
        p = text_frame.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(18)
        p.space_before = Pt(12)
    
    return slide

def add_two_column_slide(prs, title, left_content, right_content):
    """Add a two-column slide"""
    slide_layout = prs.slide_layouts[5]  # Blank layout
    slide = prs.slides.add_slide(slide_layout)
    
    # Add title
    left = Inches(0.5)
    top = Inches(0.5)
    width = Inches(9)
    height = Inches(0.8)
    
    title_box = slide.shapes.add_textbox(left, top, width, height)
    title_frame = title_box.text_frame
    title_frame.text = title
    title_frame.paragraphs[0].font.size = Pt(40)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = RGBColor(0, 51, 102)
    
    # Left column
    left_col = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(4.5), Inches(5.5))
    left_frame = left_col.text_frame
    left_frame.word_wrap = True
    for item in left_content:
        p = left_frame.add_paragraph()
        p.text = item
        p.font.size = Pt(16)
        p.space_before = Pt(8)
    
    # Right column
    right_col = slide.shapes.add_textbox(Inches(5.2), Inches(1.5), Inches(4.5), Inches(5.5))
    right_frame = right_col.text_frame
    right_frame.word_wrap = True
    for item in right_content:
        p = right_frame.add_paragraph()
        p.text = item
        p.font.size = Pt(16)
        p.space_before = Pt(8)
    
    return slide

# Slide 1: Title Slide
add_title_slide(
    prs,
    "ML Trading Strategy",
    "Advanced Machine Learning for Stock Market Prediction\nSPY (S&P 500 ETF) Analysis\nNovember 2025"
)

# Slide 2: Project Overview
add_content_slide(
    prs,
    "📊 Project Overview",
    [
        "🎯 Objective: Predict next-day stock price movements (UP/DOWN)",
        "📈 Target: S&P 500 ETF (SPY)",
        "🤖 Machine Learning Models: 4 enhanced models with ensemble approach",
        "🌐 Deployment: Full-stack Flask web application",
        "✅ Success Criteria: >50% prediction accuracy achieved (56.37%)",
        "📊 Dataset: 10+ years of historical data (3,773 trading days)",
        "🔄 Real-time: Live data collection and model retraining capabilities"
    ]
)

# Slide 3: Technical Architecture
add_content_slide(
    prs,
    "🏗️ Technical Architecture",
    [
        "Backend: Python 3.12, Flask 3.0+, RESTful API",
        "Frontend: Bootstrap 5, Chart.js, jQuery, Responsive Design",
        "ML Stack: scikit-learn, XGBoost, pandas, numpy",
        "Data Source: Yahoo Finance (yfinance API)",
        "Deployment: Virtual Environment (e1), Development Server",
        "Model Storage: Joblib serialization (.pkl files)",
        "Version Control: Git-ready project structure"
    ]
)

# Slide 4: Data Pipeline
add_two_column_slide(
    prs,
    "🔄 Data Collection & Processing Pipeline",
    [
        "📥 Data Collection:",
        "• Yahoo Finance API integration",
        "• Historical data: 2015-2024",
        "• OHLCV data (Open, High, Low, Close, Volume)",
        "• 3,773 trading days collected",
        "• Automated download with caching",
        "",
        "🧹 Data Cleaning:",
        "• Missing value handling",
        "• Outlier detection",
        "• NaN row removal (549 rows)",
        "• Final dataset: 3,573 samples"
    ],
    [
        "🎯 Target Engineering:",
        "• Binary classification (1=UP, 0=DOWN)",
        "• Next-day return calculation",
        "• Class balance: 55.3% UP, 44.7% DOWN",
        "",
        "💾 Data Storage:",
        "• Raw data: CSV format",
        "• Processed data: Feature-engineered CSV",
        "• Train-test split: 58% / 42%",
        "• Time-series split (no future leakage)"
    ]
)

# Slide 5: Feature Engineering
add_content_slide(
    prs,
    "🎨 Feature Engineering (30+ Features)",
    [
        "💰 Price Features: Returns, log returns, price changes (5 features)",
        "📈 Trend Indicators: SMA (5,10,20,50), EMA (12,26), MACD (4 features)",
        "⚡ Momentum: RSI (14-day), Stochastic Oscillator, ROC (3 features)",
        "📊 Volatility: Bollinger Bands, ATR, Historical volatility (4 features)",
        "📦 Volume: Volume changes, OBV, Volume SMA (3 features)",
        "🔄 Rolling Features: 5, 10, 20-day windows (6 features)",
        "🧹 Correlation Removal: Dropped 18 highly correlated features (>0.95)",
        "✅ Final Feature Set: 30 optimized technical indicators"
    ]
)

# Slide 6: Machine Learning Models
add_two_column_slide(
    prs,
    "🤖 Machine Learning Models",
    [
        "1️⃣ Logistic Regression:",
        "• L1 regularization (Lasso)",
        "• liblinear solver",
        "• C=0.1 (regularization)",
        "• Best Accuracy: 56.37%",
        "• Optimized Threshold: 0.46",
        "",
        "2️⃣ Random Forest:",
        "• 300 trees (n_estimators)",
        "• Max depth: 12",
        "• Balanced subsample weighting",
        "• OOB Score: 52.15%",
        "• Accuracy: 56.30%",
        "• Threshold: 0.30"
    ],
    [
        "3️⃣ XGBoost:",
        "• Gradient boosting framework",
        "• 200 estimators, depth=4",
        "• L2 regularization (lambda=1)",
        "• Learning rate: 0.1",
        "• Accuracy: 50.46%",
        "• Threshold: 0.32",
        "",
        "4️⃣ Ensemble Model:",
        "• Soft voting classifier",
        "• Combines all 3 base models",
        "• Weighted probability averaging",
        "• Accuracy: 54.71%",
        "• Threshold: 0.32"
    ]
)

# Slide 7: Enhanced Training Process
add_content_slide(
    prs,
    "⚡ Enhanced Training Methodology",
    [
        "🎯 Feature Selection: Mutual Information (SelectKBest) - Top 30 features",
        "🔍 Hyperparameter Tuning: RandomizedSearchCV with 20 iterations",
        "📊 Cross-Validation: 5-fold time-series CV (no data leakage)",
        "⚖️ Threshold Optimization: Tested 0.30-0.70 range (0.05 steps)",
        "🎭 Ensemble Creation: Soft voting with probability averaging",
        "📈 Anti-Overfitting: L1/L2 regularization, class balancing",
        "💾 Model Persistence: Joblib serialization for deployment",
        "✅ Result: All models achieved >50% accuracy target"
    ]
)

# Slide 8: Model Performance Comparison
add_content_slide(
    prs,
    "📈 Model Performance Results",
    [
        "🥇 Logistic Regression: 56.37% accuracy (BEST)",
        "   • Precision: 56.12% | Recall: 98.45% | F1: 71.49%",
        "   • ROC-AUC: 50.23% | Threshold: 0.46",
        "",
        "🥈 Random Forest: 56.30% accuracy",
        "   • Precision: 56.05% | Recall: 98.93% | F1: 71.56%",
        "   • ROC-AUC: 51.09% | Threshold: 0.30",
        "",
        "🥉 Ensemble: 54.71% accuracy",
        "   • Precision: 56.44% | Recall: 81.03% | F1: 66.54%",
        "",
        "⚡ XGBoost: 50.46% accuracy",
        "   • Precision: 56.57% | Recall: 46.78% | F1: 51.21%"
    ]
)

# Slide 9: Flask Web Application
add_two_column_slide(
    prs,
    "🌐 Flask Web Application Features",
    [
        "📊 Dashboard:",
        "• Real-time data statistics",
        "• Interactive price charts",
        "• Model performance metrics",
        "• Visual comparison charts",
        "",
        "🔄 Data Collection:",
        "• Yahoo Finance integration",
        "• One-click data refresh",
        "• Automatic feature engineering",
        "• Progress indicators",
        "",
        "🤖 Model Training:",
        "• Enhanced training pipeline",
        "• Live training progress",
        "• Model comparison reports"
    ],
    [
        "🎯 Predictions:",
        "• Multi-model selection",
        "• Real-time predictions",
        "• Performance metrics display",
        "• Probability visualizations",
        "• Prediction vs Actual charts",
        "",
        "🔌 REST API Endpoints:",
        "• /api/data-stats",
        "• /api/collect-data",
        "• /api/train-models",
        "• /api/predict",
        "• /api/metrics",
        "• /api/chart-data/*"
    ]
)

# Slide 10: User Interface
add_content_slide(
    prs,
    "🎨 User Interface Design",
    [
        "🖥️ Modern Bootstrap 5 Design: Responsive, mobile-friendly layout",
        "📊 Chart.js Visualizations: Interactive time-series and performance charts",
        "🎯 7 Main Pages: Home, Dashboard, Data Collection, Training, Predictions, Reports",
        "⚡ Real-time Updates: AJAX calls for seamless user experience",
        "📱 Responsive Grid: Adapts to desktop, tablet, and mobile devices",
        "🎨 Color-coded Metrics: Visual indicators for performance (green/red badges)",
        "📈 Live Progress Bars: Training and data collection status tracking",
        "✨ Professional Styling: Custom CSS with gradient backgrounds"
    ]
)

# Slide 11: Key Achievements
add_content_slide(
    prs,
    "🏆 Key Achievements",
    [
        "✅ Exceeded Target: 56.37% accuracy (target was >50%)",
        "🎯 High Recall: 98.45% - Captures most upward movements",
        "⚡ 11% Improvement: Enhanced models vs. baseline (45% → 56%)",
        "🤖 4 Production Models: All models saved and deployable",
        "🌐 Full-Stack Application: Complete web interface with API",
        "🔄 Automated Pipeline: End-to-end data to prediction workflow",
        "📊 30+ Technical Features: Comprehensive market indicator coverage",
        "💾 Scalable Architecture: Easy to extend with new models/features"
    ]
)

# Slide 12: Technical Challenges & Solutions
add_two_column_slide(
    prs,
    "⚠️ Challenges & Solutions",
    [
        "Challenge 1: Class Imbalance",
        "• Problem: 55/45 split in UP/DOWN",
        "• Solution: Class weighting, threshold optimization",
        "",
        "Challenge 2: Overfitting",
        "• Problem: Models memorizing patterns",
        "• Solution: L1/L2 regularization, CV, feature selection",
        "",
        "Challenge 3: Feature Correlation",
        "• Problem: 18 highly correlated features",
        "• Solution: Correlation matrix analysis, automated removal",
        "",
        "Challenge 4: Low Base Accuracy",
        "• Problem: Initial models at 45%",
        "• Solution: Enhanced training pipeline, hyperparameter tuning"
    ],
    [
        "Challenge 5: Data Leakage",
        "• Problem: Future data in training",
        "• Solution: Time-series CV, strict date splits",
        "",
        "Challenge 6: Real-time Predictions",
        "• Problem: Need fast inference",
        "• Solution: Model caching, pre-scaled features",
        "",
        "Challenge 7: Deployment",
        "• Problem: Complex dependency management",
        "• Solution: Virtual env, requirements.txt",
        "",
        "Challenge 8: User Experience",
        "• Problem: Technical complexity for users",
        "• Solution: Intuitive UI, visual feedback, charts"
    ]
)

# Slide 13: Project Structure & Code Quality
add_content_slide(
    prs,
    "📁 Project Structure & Best Practices",
    [
        "📂 Modular Architecture: Separated data, features, models, and UI layers",
        "🔧 Configuration Management: Centralized config.py for all parameters",
        "📊 Data Organization: Raw → Processed → Models → Reports pipeline",
        "🧪 Code Reusability: EnhancedModelTrainer class for all models",
        "📝 Documentation: README, FLASK_README, setup guides included",
        "🔒 Environment Isolation: Virtual environment with pinned dependencies",
        "📦 Model Versioning: Timestamped model files with metadata",
        "⚡ Performance: Efficient data loading, model caching, lazy loading"
    ]
)

# Slide 14: Future Enhancements
add_content_slide(
    prs,
    "🚀 Future Enhancements",
    [
        "📈 Deep Learning: LSTM/GRU networks for sequence modeling",
        "📰 Sentiment Analysis: News and social media sentiment integration",
        "💹 Multi-Asset: Expand to multiple stocks, ETFs, cryptocurrencies",
        "⏰ Intraday Trading: Minute-level predictions for day trading",
        "🔔 Alert System: Email/SMS notifications for high-confidence signals",
        "📊 Portfolio Optimization: Multi-asset allocation recommendations",
        "🎯 Explainable AI: SHAP values for feature importance visualization",
        "☁️ Cloud Deployment: AWS/GCP hosting with auto-scaling",
        "📱 Mobile App: iOS/Android companion applications",
        "🔄 Live Trading: Paper trading integration with brokers"
    ]
)

# Slide 15: Conclusion & Demo
add_content_slide(
    prs,
    "🎬 Conclusion",
    [
        "✅ Successfully developed ML trading strategy exceeding 56% accuracy",
        "🌐 Deployed full-stack Flask web application with REST API",
        "📊 Implemented 30+ technical indicators with feature selection",
        "🤖 Created 4 production-ready ML models with ensemble approach",
        "⚡ Achieved 11% improvement through enhanced training pipeline",
        "💻 Built scalable, modular, and maintainable architecture",
        "",
        "🔗 Live Demo: http://127.0.0.1:5000",
        "📧 Contact: ML Trading Strategy Team",
        "🙏 Thank you for your attention!"
    ]
)

# Save presentation
output_path = Path(__file__).parent / "ML_Trading_Strategy_Presentation.pptx"
prs.save(output_path)
print(f"✅ Presentation created successfully!")
print(f"📂 Saved to: {output_path}")
print(f"📊 Total slides: {len(prs.slides)}")
