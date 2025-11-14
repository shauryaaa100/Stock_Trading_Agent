"""
Backtesting Module
Provides backtesting functionality for trading strategies
"""
from .backtest_engine import Backtester, run_model_backtest

__all__ = ['Backtester', 'run_model_backtest']
