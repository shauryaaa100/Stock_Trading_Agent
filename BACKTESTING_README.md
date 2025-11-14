# Backtesting Feature Documentation

## Overview
The backtesting module simulates trading strategies based on ML model predictions and provides comprehensive performance metrics. This allows you to evaluate the profitability and risk characteristics of your trading strategies before deploying them with real capital.

## Features

### 🎯 Core Functionality
- **Realistic Trading Simulation**: Includes commission costs and slippage
- **Multiple Model Support**: Backtest any trained model (Logistic Regression, Random Forest, XGBoost, Ensemble)
- **Configurable Parameters**: Customize initial capital, commission rates, and slippage
- **Trade History Tracking**: Complete log of all buy/sell transactions
- **Portfolio Value Tracking**: Monitor portfolio value over time

### 📊 Performance Metrics

#### Capital Metrics
- **Initial Capital**: Starting investment amount
- **Final Capital**: Ending portfolio value
- **Total Return**: Overall return percentage
- **Total Profit/Loss**: Absolute dollar profit or loss

#### Trade Statistics
- **Number of Trades**: Total buy/sell transactions executed
- **Win Rate**: Percentage of profitable trades
- **Average Win**: Mean profit of winning trades
- **Average Loss**: Mean loss of losing trades

#### Risk Metrics
- **Volatility**: Annualized portfolio volatility
- **Sharpe Ratio**: Risk-adjusted return metric
- **Maximum Drawdown**: Largest peak-to-trough decline

### 🏆 Strategy Comparison
- **Buy-and-Hold Baseline**: Compare against simple buy-and-hold strategy
- **Outperformance**: Calculate excess returns over passive investing
- **Visual Comparison**: Side-by-side performance display

## How It Works

### Trading Logic
1. **Buy Signal**: When model predicts UP (1) and not currently holding
   - Invest all available capital
   - Account for slippage (price moves against you)
   - Deduct commission costs

2. **Sell Signal**: When model predicts DOWN (0) and currently holding
   - Sell all shares
   - Account for slippage
   - Deduct commission costs

3. **Position Sizing**: Full capital allocation (100% in or out)

### Cost Structure
- **Commission**: 0.1% per trade (default)
  - Applied to both buy and sell transactions
  - Typical broker commission rate
  
- **Slippage**: 0.05% per trade (default)
  - Price impact when entering/exiting positions
  - Buys executed at slightly higher price
  - Sells executed at slightly lower price

### Threshold Application
The backtester uses the **optimized threshold** for each model (loaded from `enhanced_model_comparison.csv`):
- Logistic Regression: 0.46
- Random Forest: 0.30
- XGBoost: 0.32
- Ensemble: 0.32

## Usage

### Web Interface
1. Navigate to `/backtest` page
2. Select a trained model
3. Configure parameters:
   - Initial Capital (default: $10,000)
   - Commission Rate (default: 0.1%)
   - Slippage Rate (default: 0.05%)
4. Click "Run Backtest"
5. View results, charts, and trade history

### API Endpoint
```bash
POST /api/backtest
Content-Type: application/json

{
  "model_name": "logistic_regression",
  "initial_capital": 10000,
  "commission": 0.001,
  "slippage": 0.0005
}
```

### Python Module
```python
from src.backtesting.backtest_engine import Backtester, run_model_backtest
from pathlib import Path

# Run backtest for a specific model
backtester = run_model_backtest(
    model_name='logistic_regression',
    data_path=Path('data/processed/SPY_processed_data.csv'),
    models_dir=Path('results/models'),
    test_start_date='2023-01-01'
)

# Print summary
print(backtester.get_summary())

# Compare to buy-and-hold
df = pd.read_csv('data/processed/SPY_processed_data.csv')
test_prices = df[df['Date'] >= '2023-01-01']['Close'].values
print(backtester.compare_to_buy_hold(test_prices))
```

## Example Results

### Sample Backtest Output
```
================================================================
BACKTEST SUMMARY
================================================================

💰 CAPITAL METRICS:
   Initial Capital:    $10,000.00
   Final Capital:      $11,234.56
   Total Return:       12.35%
   Total Profit/Loss:  $1,234.56

📊 TRADE STATISTICS:
   Number of Trades:   45
   Win Rate:           55.56%
   Average Win:        $156.78
   Average Loss:       $-89.23

📈 RISK METRICS:
   Volatility:         18.45%
   Sharpe Ratio:       0.669
   Max Drawdown:       -8.23%

================================================================
```

## Interpretation Guide

### Good Performance Indicators
✅ **Positive Total Return**: Strategy makes money  
✅ **Win Rate > 50%**: More winning trades than losing  
✅ **Sharpe Ratio > 0.5**: Decent risk-adjusted returns  
✅ **Outperformance > 0%**: Beats buy-and-hold  
✅ **Max Drawdown < 20%**: Controlled losses  

### Warning Signs
⚠️ **High Volatility (>30%)**: Very risky strategy  
⚠️ **Low Win Rate (<40%)**: Lots of losing trades  
⚠️ **Negative Sharpe Ratio**: Poor risk/reward  
⚠️ **Large Drawdown (>30%)**: Significant losses  

## Visualizations

### Portfolio Value Chart
- Line chart showing portfolio value over time
- Identifies growth trends and drawdown periods
- X-axis: Date, Y-axis: Portfolio Value ($)

### Cumulative Returns Chart
- Shows percentage gains/losses over time
- Easier to compare with other strategies
- X-axis: Date, Y-axis: Return (%)

### Trade History Table
- Complete transaction log
- Columns: Date, Action, Price, Shares, Commission, Probability, P/L
- Color-coded for quick identification

## Limitations & Considerations

### Important Notes
1. **Past Performance ≠ Future Results**: Historical backtests don't guarantee future profits
2. **Overfitting Risk**: Model may perform differently on new data
3. **Market Conditions**: Assumes normal market operation (no extreme events)
4. **Execution Assumptions**: Instant fills at market price + slippage
5. **No Partial Positions**: Full in or full out (100% allocation)
6. **Single Asset**: Only trades one security (SPY)

### Not Included
- **Short Selling**: Only long positions
- **Leverage**: No margin trading
- **Dividends**: Not accounting for dividend payments
- **Tax Implications**: Pre-tax returns
- **Market Hours**: Assumes continuous trading
- **Order Types**: Only market orders

## Best Practices

### Realistic Assumptions
- Use conservative commission rates (0.1-0.25%)
- Include slippage (0.05-0.1%)
- Start with reasonable capital ($10,000-$100,000)
- Account for trading psychology (not modeled)

### Validation
- Compare multiple models
- Check consistency across time periods
- Verify trade count is reasonable
- Assess win rate and profit factor
- Calculate risk metrics (Sharpe, drawdown)

### Production Readiness
Before live trading:
1. Run out-of-sample backtests
2. Paper trade for 1-3 months
3. Start with small capital
4. Monitor live performance vs backtest
5. Adjust strategy based on real results

## Technical Implementation

### File Structure
```
src/backtesting/
├── __init__.py           # Module exports
└── backtest_engine.py    # Core backtesting logic
```

### Key Classes
- **Backtester**: Main backtesting engine
  - `run_backtest()`: Execute simulation
  - `_calculate_metrics()`: Compute performance stats
  - `get_summary()`: Format results
  - `compare_to_buy_hold()`: Benchmark comparison

### Integration
- Integrated with Flask web application
- REST API endpoint: `/api/backtest`
- Web UI: `/backtest` route
- Standalone Python module

## Future Enhancements

### Planned Features
- [ ] Position sizing strategies (Kelly Criterion, fixed fractional)
- [ ] Stop-loss and take-profit orders
- [ ] Multiple asset backtesting
- [ ] Transaction cost analysis
- [ ] Monte Carlo simulation
- [ ] Walk-forward optimization
- [ ] Real-time paper trading integration
- [ ] Strategy parameter optimization
- [ ] Performance attribution analysis
- [ ] Export detailed reports (PDF, Excel)

## Support & Resources

### Documentation
- API Reference: See `app.py` - `/api/backtest` endpoint
- Code Examples: `src/backtesting/backtest_engine.py` main block
- Web UI: Navigate to `/backtest` for interactive interface

### Troubleshooting
**Error: "Model not found"**
- Ensure models are trained first
- Check model name matches available models
- Run training via `/train` page

**Error: "No data available"**
- Collect data first via `/data` page
- Verify processed data exists

**Poor Performance**
- Try different models
- Adjust commission/slippage parameters
- Check model prediction accuracy
- Consider feature engineering improvements

## License & Disclaimer

**Educational Purpose Only**: This backtesting tool is for educational and research purposes. It is not financial advice. Always consult with a qualified financial advisor before making investment decisions.

**No Warranty**: Results are simulated and may not reflect real trading conditions. Past performance does not guarantee future results.

---

**Questions or Issues?** Check the main project README or review the code in `src/backtesting/backtest_engine.py`
