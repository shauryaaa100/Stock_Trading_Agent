"""
Backtesting Engine for ML Trading Strategy
Simulates trading based on model predictions and calculates performance metrics
"""
import pandas as pd
import numpy as np
from pathlib import Path
import joblib
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class Backtester:
    """Backtesting engine for trading strategies"""
    
    def __init__(self, initial_capital=10000, commission=0.001, slippage=0.0005):
        """
        Initialize backtester
        
        Args:
            initial_capital: Starting capital in dollars
            commission: Commission rate (0.001 = 0.1%)
            slippage: Slippage rate (0.0005 = 0.05%)
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage
        self.trades = []
        self.portfolio_values = []
        self.results = {}
        
    def run_backtest(self, data, predictions, probabilities, prices):
        """
        Run backtest simulation
        
        Args:
            data: DataFrame with dates and features
            predictions: Array of model predictions (1=buy, 0=hold/sell)
            probabilities: Array of prediction probabilities
            prices: Array of actual prices
            
        Returns:
            Dictionary with backtest results
        """
        capital = self.initial_capital
        position = 0  # Number of shares held
        entry_price = 0
        
        for i in range(len(predictions)):
            current_price = prices[i]
            prediction = predictions[i]
            prob = probabilities[i]
            
            # Buy signal: Prediction is UP (1) and not currently holding
            if prediction == 1 and position == 0:
                # Calculate shares to buy (invest all capital)
                effective_price = current_price * (1 + self.slippage)
                shares_to_buy = capital / effective_price
                commission_cost = capital * self.commission
                
                position = shares_to_buy
                entry_price = current_price
                capital = 0
                
                self.trades.append({
                    'date': data.iloc[i]['Date'] if 'Date' in data.columns else i,
                    'action': 'BUY',
                    'price': current_price,
                    'shares': shares_to_buy,
                    'commission': commission_cost,
                    'probability': prob
                })
            
            # Sell signal: Prediction is DOWN (0) and currently holding
            elif prediction == 0 and position > 0:
                # Sell all shares
                effective_price = current_price * (1 - self.slippage)
                sale_value = position * effective_price
                commission_cost = sale_value * self.commission
                
                capital = sale_value - commission_cost
                profit_loss = (current_price - entry_price) * position
                
                self.trades.append({
                    'date': data.iloc[i]['Date'] if 'Date' in data.columns else i,
                    'action': 'SELL',
                    'price': current_price,
                    'shares': position,
                    'commission': commission_cost,
                    'profit_loss': profit_loss,
                    'probability': prob
                })
                
                position = 0
                entry_price = 0
            
            # Calculate current portfolio value
            if position > 0:
                portfolio_value = position * current_price
            else:
                portfolio_value = capital
            
            self.portfolio_values.append({
                'date': data.iloc[i]['Date'] if 'Date' in data.columns else i,
                'value': portfolio_value,
                'capital': capital,
                'position': position,
                'price': current_price
            })
        
        # Close any remaining position at last price
        if position > 0:
            final_price = prices[-1]
            effective_price = final_price * (1 - self.slippage)
            sale_value = position * effective_price
            commission_cost = sale_value * self.commission
            capital = sale_value - commission_cost
            
            self.trades.append({
                'date': data.iloc[-1]['Date'] if 'Date' in data.columns else len(predictions)-1,
                'action': 'SELL (CLOSE)',
                'price': final_price,
                'shares': position,
                'commission': commission_cost,
                'profit_loss': (final_price - entry_price) * position
            })
        
        # Calculate performance metrics
        self._calculate_metrics(capital)
        
        return self.results
    
    def _calculate_metrics(self, final_capital):
        """Calculate performance metrics"""
        portfolio_df = pd.DataFrame(self.portfolio_values)
        trades_df = pd.DataFrame(self.trades)
        
        # Basic metrics
        total_return = ((final_capital - self.initial_capital) / self.initial_capital) * 100
        
        # Trade statistics
        num_trades = len(trades_df[trades_df['action'].str.contains('BUY')])
        
        if 'profit_loss' in trades_df.columns:
            winning_trades = trades_df[trades_df['profit_loss'] > 0]
            losing_trades = trades_df[trades_df['profit_loss'] < 0]
            
            win_rate = (len(winning_trades) / num_trades * 100) if num_trades > 0 else 0
            avg_win = winning_trades['profit_loss'].mean() if len(winning_trades) > 0 else 0
            avg_loss = losing_trades['profit_loss'].mean() if len(losing_trades) > 0 else 0
            total_profit = trades_df['profit_loss'].sum() if 'profit_loss' in trades_df.columns else 0
        else:
            win_rate = 0
            avg_win = 0
            avg_loss = 0
            total_profit = 0
        
        # Portfolio volatility and Sharpe ratio
        if len(portfolio_df) > 1:
            portfolio_df['returns'] = portfolio_df['value'].pct_change()
            volatility = portfolio_df['returns'].std() * np.sqrt(252)  # Annualized
            sharpe_ratio = (total_return / 100) / volatility if volatility > 0 else 0
            
            # Maximum drawdown
            portfolio_df['cummax'] = portfolio_df['value'].cummax()
            portfolio_df['drawdown'] = (portfolio_df['value'] - portfolio_df['cummax']) / portfolio_df['cummax']
            max_drawdown = portfolio_df['drawdown'].min() * 100
        else:
            volatility = 0
            sharpe_ratio = 0
            max_drawdown = 0
        
        # Store results
        self.results = {
            'initial_capital': self.initial_capital,
            'final_capital': final_capital,
            'total_return': total_return,
            'total_profit': total_profit,
            'num_trades': num_trades,
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'volatility': volatility * 100,  # Convert to percentage
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'trades': trades_df.to_dict('records') if len(trades_df) > 0 else [],
            'portfolio_history': portfolio_df.to_dict('records')
        }
    
    def get_summary(self):
        """Get formatted summary of backtest results"""
        if not self.results:
            return "No backtest results available. Run backtest first."
        
        summary = f"""
{'='*60}
BACKTEST SUMMARY
{'='*60}

💰 CAPITAL METRICS:
   Initial Capital:    ${self.results['initial_capital']:,.2f}
   Final Capital:      ${self.results['final_capital']:,.2f}
   Total Return:       {self.results['total_return']:.2f}%
   Total Profit/Loss:  ${self.results['total_profit']:,.2f}

📊 TRADE STATISTICS:
   Number of Trades:   {self.results['num_trades']}
   Win Rate:           {self.results['win_rate']:.2f}%
   Average Win:        ${self.results['avg_win']:,.2f}
   Average Loss:       ${self.results['avg_loss']:,.2f}

📈 RISK METRICS:
   Volatility:         {self.results['volatility']:.2f}%
   Sharpe Ratio:       {self.results['sharpe_ratio']:.3f}
   Max Drawdown:       {self.results['max_drawdown']:.2f}%

{'='*60}
        """
        return summary
    
    def compare_to_buy_hold(self, prices):
        """Compare strategy to buy-and-hold"""
        if not self.results:
            return "Run backtest first."
        
        # Calculate buy-and-hold return
        buy_hold_return = ((prices[-1] - prices[0]) / prices[0]) * 100
        buy_hold_final = self.initial_capital * (1 + buy_hold_return / 100)
        
        strategy_return = self.results['total_return']
        outperformance = strategy_return - buy_hold_return
        
        comparison = f"""
{'='*60}
STRATEGY vs BUY-AND-HOLD COMPARISON
{'='*60}

📈 Buy-and-Hold Strategy:
   Return:             {buy_hold_return:.2f}%
   Final Value:        ${buy_hold_final:,.2f}

🤖 ML Trading Strategy:
   Return:             {strategy_return:.2f}%
   Final Value:        ${self.results['final_capital']:,.2f}

{'🏆 WINNER: ML Strategy' if outperformance > 0 else '🏆 WINNER: Buy-and-Hold'}
   Outperformance:     {outperformance:.2f}%

{'='*60}
        """
        return comparison


def run_model_backtest(model_name, data_path, models_dir, test_start_date):
    """
    Run backtest for a specific model
    
    Args:
        model_name: Name of the model to backtest
        data_path: Path to processed data
        models_dir: Path to models directory
        test_start_date: Start date for test period
        
    Returns:
        Backtester object with results
    """
    # Load data
    df = pd.read_csv(data_path)
    df['Date'] = pd.to_datetime(df['Date'])
    
    # Load model and preprocessing objects
    model_path = models_dir / f'enhanced_{model_name}_model.pkl'
    scaler_path = models_dir / 'enhanced_scaler.pkl'
    selector_path = models_dir / 'feature_selector.pkl'
    
    if not model_path.exists():
        raise FileNotFoundError(f"Model not found: {model_path}")
    
    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path) if scaler_path.exists() else None
    feature_selector = joblib.load(selector_path) if selector_path.exists() else None
    
    # Prepare test data
    exclude_cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 
                   'Adj Close', 'Target', 'Next_Return']
    feature_cols = [col for col in df.columns if col not in exclude_cols]
    
    test_mask = df['Date'] >= pd.to_datetime(test_start_date)
    X_test = df.loc[test_mask, feature_cols]
    y_test = df.loc[test_mask, 'Target']
    test_data = df.loc[test_mask, ['Date', 'Close']].reset_index(drop=True)
    prices = df.loc[test_mask, 'Close'].values
    
    # Scale and select features
    if scaler:
        X_test_scaled = scaler.transform(X_test)
        if feature_selector:
            X_test_scaled = feature_selector.transform(X_test_scaled)
    else:
        X_test_scaled = X_test.values
    
    # Load threshold from comparison file
    comparison_path = models_dir.parent / 'reports' / 'enhanced_model_comparison.csv'
    threshold = 0.5
    if comparison_path.exists():
        comparison_df = pd.read_csv(comparison_path, index_col=0)
        if model_name in comparison_df.index and 'threshold' in comparison_df.columns:
            threshold = comparison_df.loc[model_name, 'threshold']
    
    # Make predictions
    probabilities = model.predict_proba(X_test_scaled)[:, 1]
    predictions = (probabilities >= threshold).astype(int)
    
    # Run backtest
    backtester = Backtester(initial_capital=10000, commission=0.001, slippage=0.0005)
    results = backtester.run_backtest(test_data, predictions, probabilities, prices)
    
    return backtester


if __name__ == "__main__":
    # Example usage
    from pathlib import Path
    
    project_root = Path(__file__).parent.parent.parent
    data_path = project_root / 'data' / 'processed' / 'SPY_processed_data.csv'
    models_dir = project_root / 'results' / 'models'
    
    print("Running backtest for Logistic Regression model...")
    backtester = run_model_backtest('logistic_regression', data_path, models_dir, '2023-01-01')
    
    print(backtester.get_summary())
    
    # Compare to buy-and-hold
    df = pd.read_csv(data_path)
    df['Date'] = pd.to_datetime(df['Date'])
    test_prices = df[df['Date'] >= '2023-01-01']['Close'].values
    print(backtester.compare_to_buy_hold(test_prices))
