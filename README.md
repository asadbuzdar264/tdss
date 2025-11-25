# Antigravity Trading System

A modular, high-performance algorithmic trading system designed for crypto markets.

## Features
- **Multi-Exchange Support**: Integrated with CCXT for broad exchange coverage (Binance, etc.).
- **Real-time Data Pipeline**: WebSocket integration for live market data.
- **Advanced Analysis**: Custom technical indicators, pattern recognition, and market regime detection.
- **Fusion Engine**: Multi-signal aggregation with conflict resolution and confidence scoring.
- **Risk Management**: Comprehensive risk engine with position sizing, stop-loss, and drawdown protection.
- **Explainable AI (XAI)**: Human-readable explanations for every trading decision.
- **Interactive Dashboard**: Streamlit-based dashboard for monitoring and backtesting.

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd ddss
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install the package in editable mode:**
   ```bash
   pip install -e .
   ```

## Configuration

The system uses a `config.ini` file (or similar configuration mechanism). Ensure you have your API keys set up if you plan to trade live.

## Usage

### Running the Trading Bot
To start the main trading engine:
```bash
python main.py
```

### Running the Dashboard
To launch the interactive dashboard:
```bash
streamlit run dashboard/app.py
```

### Running Tests
To run the full test suite:
```bash
python tests/run_all.py
```

## Structure
- `core/`: Core logic (Indicators, Patterns, TimeSeries, Regime).
- `data/`: Data fetching, validation, and storage.
- `engine/`: Main engines (Fusion, Risk, Backtest, XAI).
- `strategy/`: Trading strategies and rulesets.
- `exchange/`: Exchange connectors.
- `dashboard/`: Streamlit UI.
- `tests/`: Unit and integration tests.

## License
[License Name]
