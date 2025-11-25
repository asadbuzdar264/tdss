# Antigravity Trading System - API Reference

This document provides a comprehensive reference for the core components of the Antigravity Trading System.

## Table of Contents
1. [Data Layer](#data-layer)
2. [Core Layer](#core-layer)
3. [Engine Layer](#engine-layer)
4. [Strategy Layer](#strategy-layer)

---

## Data Layer

### `DataFetcher`
**Path**: `data.fetcher`

Responsible for retrieving market data from external sources (exchanges).

- **`__init__(self, exchange_connector: ExchangeConnector)`**
    - Initializes the fetcher with a connector instance.
- **`fetch_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[List[float]]`**
    - Fetches OHLCV data for the specified symbol and timeframe.
    - Returns a list of candles: `[timestamp, open, high, low, close, volume]`.

### `DataStorage`
**Path**: `data.storage`

Handles local persistence of market data using SQLite.

- **`__init__(self, db_path: str = "data/market_data.db")`**
    - Initializes the database connection.
- **`save_data(self, symbol: str, timeframe: str, data: List[List[float]])`**
    - Saves a batch of candles to the database. Handles duplicates via `INSERT OR REPLACE`.
- **`load_data(self, symbol: str, timeframe: str, limit: int = 100, start_ts: int = None, end_ts: int = None) -> List[List[float]]`**
    - Retrieves stored candles, optionally filtered by time range.
- **`get_latest_timestamp(self, symbol: str, timeframe: str) -> Optional[int]`**
    - Returns the timestamp of the most recent candle stored for the given symbol/timeframe.

### `DataValidator`
**Path**: `data.validator`

Ensures data integrity by checking for anomalies and gaps.

- **`validate_data(self, data: List[List[float]]) -> List[List[float]]`**
    - Validates a list of candles. Removes invalid entries (e.g., negative prices).
- **`check_gaps(self, data: List[List[float]], timeframe: str) -> List[Tuple[int, int]]`**
    - Identifies time gaps in the data sequence based on the expected timeframe interval.
- **`fill_gaps(self, data: List[List[float]], timeframe: str) -> List[List[float]]`**
    - Fills identified gaps with synthetic candles (forward-fill close price) to maintain continuity.

---

## Core Layer

### `TimeSeries`
**Path**: `core.timeseries`

Wrapper around pandas DataFrame for easier OHLCV manipulation.

- **`__init__(self, data: List[List[float]] = None)`**
    - Initializes with optional raw data.
- **`add_candle(self, candle: List[float])`**
    - Appends a single candle to the series.
- **`get_dataframe(self) -> pd.DataFrame`**
    - Returns the underlying pandas DataFrame.

### `IndicatorManager`
**Path**: `core.indicators`

Manages technical indicator calculations.

- **`add_indicator(self, name: str, indicator: Indicator)`**
    - Registers an indicator instance (e.g., `SMA(14)`).
- **`calculate_all(self, data: pd.DataFrame) -> Dict[str, Any]`**
    - Computes all registered indicators on the provided data.

### `PatternManager`
**Path**: `core.patterns`

Manages candlestick pattern detection.

- **`add_detector(self, name: str, detector: PatternDetector)`**
    - Registers a pattern detector (e.g., `Doji()`).
- **`detect_all(self, data: pd.DataFrame) -> List[Dict[str, Any]]`**
    - Runs all detectors and returns a list of detected patterns with metadata (timestamp, confidence, side).

### `RegimeEngine`
**Path**: `core.regime`

Analyzes market conditions to classify the current regime.

- **`detect_regime(self, data: pd.DataFrame) -> Dict[str, Any]`**
    - Returns a dictionary containing:
        - `primary_regime`: 'uptrend', 'downtrend', 'ranging'
        - `volatility`: 'low', 'normal', 'high'
        - `confidence`: 0.0 to 1.0 score

---

## Engine Layer

### `MasterEngine`
**Path**: `main` (or `engine.master`)

The central orchestrator that coordinates data fetching, analysis, and execution.

- **`start(self)`**
    - Starts the main event loop and background tasks.
- **`stop(self)`**
    - Gracefully shuts down the engine and releases resources.
- **`run_symbol_loop(self, symbol: str)`**
    - Asynchronous loop that processes data and signals for a specific symbol.

### `FusionEngine`
**Path**: `engine.fusion`

Aggregates signals from multiple sources into a single confidence score.

- **`get_fusion_summary(self, data, indicators, patterns, higher_tf_scores) -> Dict[str, Any]`**
    - Combines inputs to produce a `final_score` (0-100) and detailed analysis.

### `RiskEngine`
**Path**: `engine.risk`

Enforces risk management rules and calculates position sizes.

- **`check_risk_limits(self, current_drawdown: float) -> bool`**
    - Returns `True` if trading is allowed, `False` if limits (e.g., max drawdown) are breached.
- **`calculate_position_size(self, account_balance, entry_price, stop_loss) -> float`**
    - Calculates the safe position size based on risk percentage and stop loss distance.

### `BacktestingEngine`
**Path**: `engine.backtest`

Simulates strategy performance on historical data.

- **`run_backtest(self, symbol: str, timeframe: str) -> Dict[str, Any]`**
    - Executes the backtest and returns performance metrics (ROI, Win Rate, Drawdown).

### `XAIEngine`
**Path**: `engine.xai`

Provides explainable AI insights for trading decisions.

- **`generate_explanation(self, fusion_summary: Dict) -> Dict[str, str]`**
    - Returns natural language explanations for the fusion score.
- **`calculate_feature_importance(self, fusion_summary: Dict) -> Dict[str, float]`**
    - Returns the contribution of each factor (RSI, MACD, etc.) to the final score.

---

## Strategy Layer

### `StrategyRuleSet`
**Path**: `strategy.ruleset`

Defines the logic for generating trading signals.

- **`analyze_candle(self, candle, indicators, patterns, regime) -> Dict[str, Any]`**
    - Evaluates the current market state against defined rules.
    - Returns a signal dictionary: `{'signal': 'buy'/'sell'/'hold', 'reason': str, ...}`.
