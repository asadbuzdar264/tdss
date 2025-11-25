import streamlit as st
import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

def main():
    st.set_page_config(
        page_title="Antigravity Trading",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.title("🚀 Antigravity Trading System")

    # Sidebar Navigation
    st.sidebar.title("Navigation")
    
    # Sidebar Header
    st.sidebar.markdown("### 🧭 Menu")
    
    page = st.sidebar.radio(
        "Go to",
        ["Live Market", "Signal Fusion", "Analysis", "Backtesting", "Risk & Performance", "Alerts", "Data", "Settings"],
        label_visibility="collapsed"
    )

    st.sidebar.markdown("---")
    st.sidebar.info("System Status: **Online** 🟢")

    # Routing
    # Routing
    if page == "Live Market":
        render_live_market()
    elif page == "Signal Fusion":
        render_xai_fusion()
    elif page == "Analysis":
        render_analysis()
    elif page == "Backtesting":
        render_backtesting()
    elif page == "Risk & Performance":
        render_risk_performance()
    elif page == "Alerts":
        render_alerts()
    elif page == "Data":
        render_data()
    elif page == "Settings":
        render_settings()

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import datetime
import random
from core.indicators import SMA, EMA, BollingerBands, RSI
from core.patterns import PatternManager, Doji, Hammer, Pinbar, Engulfing
from alerts.manager import AlertManager

@st.cache_data(ttl=60)
def get_mock_data(symbol, timeframe, limit=100):
    """Generate mock OHLCV data for visualization."""
    freq_map = {'1m': '1min', '5m': '5min', '15m': '15min', '1h': '1h', '4h': '4h', '1d': '1D'}
    freq = freq_map.get(timeframe, '1h')
    
    dates = pd.date_range(end=datetime.datetime.now(), periods=limit, freq=freq)
    data = []
    price = 50000.0 if symbol.startswith('BTC') else 3000.0
    
    for date in dates:
        change = (random.random() - 0.5) * 0.02
        open_p = price
        close_p = price * (1 + change)
        high_p = max(open_p, close_p) * (1 + random.random() * 0.005)
        low_p = min(open_p, close_p) * (1 - random.random() * 0.005)
        volume = random.random() * 1000
        data.append([date, open_p, high_p, low_p, close_p, volume])
        price = close_p
        
    return pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])

@st.cache_data
def calculate_indicators(df, indicators):
    """Calculate technical indicators with caching."""
    df_result = df.copy()
    if "SMA 20" in indicators:
        df_result['SMA_20'] = SMA(20).calculate(df_result)
    if "EMA 50" in indicators:
        df_result['EMA_50'] = EMA(50).calculate(df_result)
    if "BB 20" in indicators:
        bb = BollingerBands(20).calculate(df_result)
        df_result = pd.concat([df_result, bb], axis=1)
    if "RSI 14" in indicators:
        df_result['RSI_14'] = RSI(14).calculate(df_result)
    return df_result

@st.cache_data
def detect_patterns(df, pattern_names):
    """Detect patterns with caching."""
    if not pattern_names:
        return []
        
    pm = PatternManager()
    if "Doji" in pattern_names:
        pm.add_detector("Doji", Doji())
    if "Hammer" in pattern_names:
        pm.add_detector("Hammer", Hammer())
    if "Pinbar" in pattern_names:
        pm.add_detector("Pinbar", Pinbar())
    if "Engulfing" in pattern_names:
        pm.add_detector("Engulfing", Engulfing())
        
    return pm.detect_all(df)

def render_data():
    st.header("Data Management")
    st.caption("Fetch, analyze, and export historical market data.")
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        symbol = st.selectbox("Symbol", ["BTC/USDT", "ETH/USDT", "SOL/USDT"], key="data_symbol")
    with col2:
        timeframe = st.selectbox("Timeframe", ["1m", "5m", "15m", "1h", "4h", "1d"], key="data_timeframe")
    with col3:
        limit = st.number_input("Limit (Candles)", value=100, min_value=10, max_value=1000, step=10)
        
    st.subheader("Include Indicators")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        inc_sma = st.checkbox("SMA 20")
    with c2:
        inc_ema = st.checkbox("EMA 50")
    with c3:
        inc_rsi = st.checkbox("RSI 14")
    with c4:
        inc_bb = st.checkbox("Bollinger Bands")
        
    if st.button("Fetch Data"):
        # Fetch
        df = get_mock_data(symbol, timeframe, limit=limit)
        
        # Process Indicators
        indicators = []
        if inc_sma: indicators.append("SMA 20")
        if inc_ema: indicators.append("EMA 50")
        if inc_rsi: indicators.append("RSI 14")
        if inc_bb: indicators.append("BB 20")
        
        df = calculate_indicators(df, indicators)
            
        st.success(f"Fetched {len(df)} rows for {symbol} ({timeframe})")
        
        # Preview
        with st.expander("Data Preview", expanded=True):
            st.dataframe(df.sort_values('timestamp', ascending=False), width="stretch")
            
        # Export
        st.subheader("Export Options")
        
        csv = df.to_csv(index=False).encode('utf-8')
        json_str = df.to_json(orient='records', date_format='iso')
        
        d1, d2 = st.columns(2)
        with d1:
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name=f"{symbol.replace('/', '_')}_{timeframe}_data.csv",
                mime='text/csv',
            )
        with d2:
            st.download_button(
                label="Download JSON",
                data=json_str,
                file_name=f"{symbol.replace('/', '_')}_{timeframe}_data.json",
                mime='application/json',
            )

def render_alerts():
    st.header("Alert Management")
    st.caption("Monitor system alerts and configure notification channels.")
    st.markdown("---")
    
    # Initialize Manager
    config = {'alerts': {'log_file': 'logs/alerts.csv'}}
    manager = AlertManager(config)
    
    tab1, tab2 = st.tabs(["Alert History", "Configuration"])
    
    with tab1:
        st.subheader("Recent Alerts")
        
        # Refresh button
        if st.button("Refresh History"):
            st.rerun()
            
        history = manager.get_alert_history(limit=50)
        
        if not history.empty:
            st.dataframe(
                history.sort_values('timestamp', ascending=False),
                width="stretch"
            )
        else:
            st.info("No alerts recorded yet.")
            
    with tab2:
        st.subheader("Notification Channels")
        
        c1, c2, c3 = st.columns(3)
        with c1:
            st.toggle("Telegram", value=True)
            st.text_input("Bot Token", type="password", placeholder="Enter Bot Token")
            st.text_input("Chat ID", placeholder="Enter Chat ID")
        with c2:
            st.toggle("Email", value=False)
            st.text_input("SMTP Server", placeholder="smtp.gmail.com")
            st.text_input("Email Address", placeholder="user@example.com")
        with c3:
            st.toggle("Desktop Notifications", value=True)
            
        st.markdown("---")
        st.subheader("Test Notification")
        if st.button("Send Test Alert"):
            manager.log_alert(datetime.datetime.now(), "Test Alert", "This is a test notification from the dashboard.", "INFO")
            st.success("Test alert logged and dispatched (simulated).")

def render_live_market():
    st.header("Live Market Overview")
    st.caption("Real-time price action, technical indicators, and pattern detection.")
    st.markdown("---")
    
    # Controls
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        symbol = st.selectbox("Symbol", ["BTC/USDT", "ETH/USDT", "SOL/USDT"])
    with col2:
        timeframe = st.selectbox("Timeframe", ["1m", "5m", "15m", "1h", "4h", "1d"])
    with col3:
        indicators = st.multiselect("Indicators", ["SMA 20", "EMA 50", "BB 20", "RSI 14"])
    with col4:
        patterns = st.multiselect("Patterns", ["Doji", "Hammer", "Pinbar", "Engulfing"])
        
    if st.button("Refresh Data"):
        st.rerun()

    # Fetch Data (Mock for now)
    df = get_mock_data(symbol, timeframe)
    
    # Calculate Indicators
    df = calculate_indicators(df, indicators)

    # Detect Patterns
    detected_patterns = detect_patterns(df, patterns)

    # Create Chart with Subplots
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                        vertical_spacing=0.03, 
                        subplot_titles=(f"{symbol} Price", "Indicators"), 
                        row_heights=[0.7, 0.3])

    # Candlestick
    fig.add_trace(go.Candlestick(
        x=df['timestamp'],
        open=df['open'],
        high=df['high'],
        low=df['low'],
        close=df['close'],
        name=symbol
    ), row=1, col=1)
    
    # Overlays
    if "SMA 20" in indicators:
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['SMA_20'], name="SMA 20", line=dict(color='orange')), row=1, col=1)
    if "EMA 50" in indicators:
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['EMA_50'], name="EMA 50", line=dict(color='blue')), row=1, col=1)
    if "BB 20" in indicators:
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['upper'], name="BB Upper", line=dict(color='gray', dash='dash')), row=1, col=1)
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['lower'], name="BB Lower", line=dict(color='gray', dash='dash'), fill='tonexty'), row=1, col=1)

    # Pattern Markers
    for pattern in detected_patterns:
        ts = pattern['timestamp']
        name = pattern['pattern']
        side = pattern.get('side', 'neutral')
        
        # Find price for marker
        row = df[df['timestamp'] == ts].iloc[0]
        if side == 'bullish':
            price = row['low'] * 0.995
            symbol_marker = 'triangle-up'
            color = 'green'
        elif side == 'bearish':
            price = row['high'] * 1.005
            symbol_marker = 'triangle-down'
            color = 'red'
        else:
            price = row['high'] * 1.005
            symbol_marker = 'circle'
            color = 'yellow'
            
        fig.add_trace(go.Scatter(
            x=[ts], 
            y=[price], 
            mode='markers',
            marker=dict(symbol=symbol_marker, size=10, color=color),
            name=f"{name} ({side})",
            hoverinfo='text',
            hovertext=f"{name} ({side}) - Conf: {pattern.get('confidence', 0):.2f}"
        ), row=1, col=1)

    # Subplots (RSI)
    if "RSI 14" in indicators:
        fig.add_trace(go.Scatter(x=df['timestamp'], y=df['RSI_14'], name="RSI 14", line=dict(color='purple')), row=2, col=1)
        # Add RSI levels
        fig.add_hline(y=70, line_dash="dot", row=2, col=1, line_color="red")
        fig.add_hline(y=30, line_dash="dot", row=2, col=1, line_color="green")

    fig.update_layout(
        yaxis_title="Price (USDT)",
        xaxis_title="Time",
        template="plotly_dark",
        height=800,
        xaxis_rangeslider_visible=False
    )
    
    st.plotly_chart(fig, width="stretch")
    
    # Display Data Table
    with st.expander("View Raw Data"):
        st.dataframe(df.sort_values('timestamp', ascending=False))

from core.regime import RegimeEngine

def render_analysis():
    st.header("Deep Analysis & Market Regime")
    st.caption("Analyze market conditions, volatility, and regime classification.")
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    with col1:
        symbol = st.selectbox("Symbol", ["BTC/USDT", "ETH/USDT", "SOL/USDT"], key="analysis_symbol")
    with col2:
        timeframe = st.selectbox("Timeframe", ["1h", "4h", "1d"], key="analysis_timeframe")
        
    if st.button("Analyze Regime"):
        # Fetch Data
        df = get_mock_data(symbol, timeframe, limit=200)
        
        # Detect Regime
        @st.cache_resource
        def get_regime_engine():
            return RegimeEngine()
            
        @st.cache_data
        def detect_regime_cached(df):
            engine = get_regime_engine()
            return engine.detect_regime(df)
            
        regime = detect_regime_cached(df)
        
        # Display Metrics
        m1, m2, m3 = st.columns(3)
        with m1:
            st.metric("Primary Regime", regime['primary_regime'].replace('_', ' ').title())
        with m2:
            st.metric("Volatility", regime['volatility'].replace('_', ' ').title())
        with m3:
            st.metric("Confidence", f"{regime['confidence']:.2f}")
            
        # Gauge Chart for Confidence
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = regime['confidence'] * 100,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Regime Confidence Score"},
            gauge = {
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "white"},
                'bar': {'color': "#00cc96"},
                'bgcolor': "white",
                'borderwidth': 2,
                'bordercolor': "gray",
                'steps': [
                    {'range': [0, 30], 'color': "#ff6b6b"},
                    {'range': [30, 70], 'color': "#feca57"},
                    {'range': [70, 100], 'color': "#1dd1a1"}],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90}}))
        
        fig.update_layout(height=400, margin=dict(l=20, r=20, t=50, b=20), template="plotly_dark")
        st.plotly_chart(fig, width="stretch")
        
        # Detailed Breakdown
        with st.expander("Regime Details"):
            st.json(regime)

from engine.backtest import BacktestingEngine

# Mock Classes for Backtesting Demo
class MockDataStorage:
    def load_data(self, symbol, timeframe, start_date=None, end_date=None):
        return get_mock_data(symbol, timeframe, limit=500)

class MockStrategyEngine:
    def analyze_candle(self, candle, indicators, patterns, regime):
        # Simple random strategy for demo purposes
        import random
        action = random.choices(['buy', 'sell', 'hold'], weights=[0.1, 0.1, 0.8])[0]
        return {
            'signal': action,
            'reason': 'Random Mock Strategy',
            'stop_loss': candle['close'] * 0.95 if action == 'buy' else candle['close'] * 1.05,
            'take_profit': candle['close'] * 1.10 if action == 'buy' else candle['close'] * 0.90
        }

def render_backtesting():
    st.header("Backtesting Engine")
    st.caption("Simulate trading strategies against historical data to evaluate performance.")
    st.markdown("---")
    
    # Configuration
    with st.expander("Backtest Configuration", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            symbol = st.selectbox("Symbol", ["BTC/USDT", "ETH/USDT", "SOL/USDT"], key="bt_symbol")
        with c2:
            timeframe = st.selectbox("Timeframe", ["1h", "4h", "1d"], key="bt_timeframe")
        with c3:
            initial_balance = st.number_input("Initial Balance", value=10000.0, step=1000.0)
        with c4:
            strategy = st.selectbox("Strategy", ["Trend Following (Mock)", "Mean Reversion (Mock)"])
            
        run_btn = st.button("Run Backtest", type="primary")
        
    if run_btn:
        with st.spinner("Running simulation..."):
            # Run
            @st.cache_data
            def run_backtest_cached(symbol, timeframe, initial_balance, strategy_name):
                # Setup Engines inside cached function to ensure isolation
                config = {
                    'backtest': {'initial_balance': initial_balance, 'commission': 0.001},
                    'risk': {'risk_per_trade': 0.02}
                }
                data_storage = MockDataStorage()
                strategy_engine = MockStrategyEngine()
                risk_engine = RiskEngine(config)
                
                engine = BacktestingEngine(config, data_storage, strategy_engine, risk_engine)
                metrics = engine.run_backtest(symbol, timeframe)
                return metrics, engine.trade_history

            metrics, trade_history = run_backtest_cached(symbol, timeframe, initial_balance, strategy)
            
            # Reconstruct engine state for display (optional, or just pass data)
            # For display we just need metrics and trade_history
            
            # Display Results
            
            # Display Results
            st.success("Backtest Completed!")
            
            # Metrics Row
            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.metric("Total Return", f"{metrics['total_return']:.2%}", 
                         delta=f"${metrics['total_pnl']:,.2f}")
            with m2:
                st.metric("Win Rate", f"{metrics['win_rate']:.2%}")
            with m3:
                st.metric("Max Drawdown", f"{metrics['max_drawdown']:.2%}", delta_color="inverse")
            with m4:
                st.metric("Profit Factor", f"{metrics['profit_factor']:.2f}")
                
            # Equity Curve
            if trade_history:
                trades_df = pd.DataFrame(trade_history)
                
                # Construct Equity Curve
                # Start with initial balance
                equity = [{'timestamp': trades_df['timestamp'].iloc[0], 'balance': initial_balance}]
                for _, trade in trades_df.iterrows():
                    equity.append({'timestamp': trade['timestamp'], 'balance': trade['balance_after']})
                
                equity_df = pd.DataFrame(equity)
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=equity_df['timestamp'], 
                    y=equity_df['balance'],
                    mode='lines',
                    name='Equity',
                    line=dict(color='#00cc96', width=2),
                    fill='tozeroy',
                    fillcolor='rgba(0, 204, 150, 0.1)'
                ))
                
                fig.update_layout(
                    title="Account Equity Curve",
                    xaxis_title="Date",
                    yaxis_title="Balance ($)",
                    template="plotly_dark",
                    height=400
                )
                st.plotly_chart(fig, width="stretch")
                
                # Trade History Table
                st.subheader("Trade History")
                st.dataframe(
                    trades_df[['timestamp', 'symbol', 'side', 'price', 'amount', 'pnl', 'reason']],
                    width="stretch"
                )
            else:
                st.warning("No trades executed during this period.")

from engine.risk import RiskEngine

def render_risk_performance():
    st.header("Risk Management & Performance")
    st.caption("Calculate position sizes and monitor portfolio health.")
    st.markdown("---")
    
    # Initialize Risk Engine
    risk_config = {'risk': {'max_risk_per_trade': 0.01, 'max_drawdown_limit': 0.10}}
    risk_engine = RiskEngine(risk_config)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Position Size Calculator")
        
        with st.form("risk_calc_form"):
            account_balance = st.number_input("Account Balance ($)", value=10000.0, step=100.0)
            risk_pct = st.number_input("Risk per Trade (%)", value=1.0, step=0.1, min_value=0.1, max_value=5.0)
            
            c1, c2 = st.columns(2)
            with c1:
                entry_price = st.number_input("Entry Price", value=0.0, step=0.01)
            with c2:
                stop_loss = st.number_input("Stop Loss", value=0.0, step=0.01)
                
            submitted = st.form_submit_button("Calculate Position")
            
            if submitted:
                if entry_price > 0 and stop_loss > 0:
                    # Update config temporarily for calculation
                    risk_engine.update_risk_parameters(max_risk_per_trade=risk_pct/100)
                    
                    size = risk_engine.calculate_position_size(account_balance, entry_price, stop_loss)
                    risk_amount = abs(entry_price - stop_loss) * size
                    total_value = size * entry_price
                    
                    st.success(f"Recommended Position Size: **{size:.4f} units**")
                    st.info(f"Total Position Value: **${total_value:,.2f}**")
                    st.warning(f"Risk Amount: **${risk_amount:,.2f}** ({risk_pct}%)")
                else:
                    st.error("Please enter valid Entry Price and Stop Loss.")

    with col2:
        st.subheader("Portfolio Overview")
        # Mock Portfolio Data
        labels = ['BTC', 'ETH', 'USDT', 'SOL']
        values = [4500, 2500, 2000, 1000]
        
        fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=.3)])
        fig.update_layout(title_text="Asset Allocation", template="plotly_dark", height=350)
        st.plotly_chart(fig, width="stretch")
        
        st.metric("Current Drawdown", "2.5%", delta="-0.5%")
        st.metric("Sharpe Ratio", "1.85")

from engine.fusion import FusionEngine
from engine.xai import XAIEngine

def render_xai_fusion():
    st.header("XAI & Signal Fusion")
    st.caption("AI-powered signal aggregation and explainable trading insights.")
    st.markdown("---")
    
    if st.button("Generate Signal Analysis"):
        # Mock Data & Engines
        # In a real scenario, this would come from the live bot loop
        # Import required engines
        from core.regime import RegimeEngine
        
        regime_engine = RegimeEngine()
        fusion_engine = FusionEngine(regime_engine)
        xai_engine = XAIEngine()
        
        # Mock Fusion Summary (Simulating a Buy Signal)
        mock_summary = {
            'final_score': 78.5,
            'regime': {
                'primary_regime': 'uptrend',
                'volatility': 'normal',
                'confidence': 0.85
            },
            'signals': {
                'indicators': {'rsi': 0.6, 'macd': 0.8, 'ema': 1.0},
                'patterns': [{'name': 'engulfing', 'score': 1.0, 'weight': 0.3}]
            },
            'weights': {
                'indicators': {'rsi': 0.3, 'macd': 0.3, 'ema': 0.4}
            },
            'analysis': {
                'conflict_penalty_applied': False,
                'no_trade_zone': False
            },
            'multi_timeframe': {
                'higher_tf_scores': {'4h': 65.0}
            }
        }
        
        # Generate Explanations
        @st.cache_resource
        def get_xai_engine():
            return XAIEngine()
            
        @st.cache_data
        def generate_xai_analysis(summary):
            engine = get_xai_engine()
            explanation = engine.generate_explanation(summary)
            importance = engine.calculate_feature_importance(summary)
            counterfactuals = engine.generate_counterfactuals(summary)
            return explanation, importance, counterfactuals

        explanation, importance, cf = generate_xai_analysis(mock_summary)
        
        # 1. Signal Overview
        c1, c2 = st.columns([1, 2])
        with c1:
            st.subheader("Fused Signal")
            score = mock_summary['final_score']
            color = "green" if score > 60 else "red" if score < 40 else "gray"
            st.markdown(f"<h1 style='color:{color}'>{score:.1f}/100</h1>", unsafe_allow_html=True)
            st.caption(explanation['headline'])
            
        with c2:
            st.subheader("Context")
            st.info(explanation['context'])
            st.write(f"**Key Drivers:** {explanation['drivers']}")
            if explanation['risks'] != "No major risks detected.":
                st.warning(f"**Risks:** {explanation['risks']}")
        
        # 2. Feature Importance Chart
        st.subheader("Feature Importance")
        
        # Sort importance for better visualization
        sorted_imp = dict(sorted(importance.items(), key=lambda item: abs(item[1]), reverse=True))
        
        fig = go.Figure(go.Bar(
            x=list(sorted_imp.values()),
            y=list(sorted_imp.keys()),
            orientation='h',
            marker=dict(
                color=['green' if x > 0 else 'red' for x in sorted_imp.values()]
            )
        ))
        
        fig.update_layout(
            title="Signal Drivers (Impact on Score)",
            xaxis_title="Contribution",
            yaxis_title="Feature",
            template="plotly_dark",
            height=400
        )
        st.plotly_chart(fig, width="stretch")
        
        # 3. Counterfactuals
        with st.expander("What if? (Counterfactual Analysis)"):
            if cf:
                for item in cf:
                    st.write(f"- {item}")
            else:
                st.write("No specific counterfactual scenarios generated.")

def render_settings():
    st.header("System Settings")
    st.caption("Configure API keys, risk parameters, and system preferences.")
    st.markdown("---")
    
    # Create tabs for different settings categories
    tab1, tab2, tab3 = st.tabs(["API Configuration", "Risk Management", "System Preferences"])
    
    with tab1:
        st.subheader("Exchange API Keys")
        st.info("Keys are stored securely in environment variables (simulated).")
        
        col1, col2 = st.columns(2)
        with col1:
            st.text_input("Binance API Key", type="password", placeholder="Enter API Key")
            st.text_input("Binance Secret Key", type="password", placeholder="Enter Secret Key")
        with col2:
            st.text_input("Coinbase API Key", type="password", placeholder="Enter API Key")
            st.text_input("Coinbase Secret Key", type="password", placeholder="Enter Secret Key")
            
        st.toggle("Enable Test Mode (Paper Trading)", value=True)
        
    with tab2:
        st.subheader("Risk Parameters")
        st.warning("These settings act as hard limits for the risk engine.")
        
        c1, c2, c3 = st.columns(3)
        with c1:
            st.number_input("Max Risk Per Trade (%)", value=1.0, min_value=0.1, max_value=5.0, step=0.1)
        with c2:
            st.number_input("Max Drawdown Limit (%)", value=10.0, min_value=1.0, max_value=50.0, step=0.5)
        with c3:
            st.number_input("Daily Loss Limit ($)", value=500.0, step=50.0)
            
    with tab3:
        st.subheader("System Preferences")
        
        c1, c2 = st.columns(2)
        with c1:
            st.selectbox("Logging Level", ["INFO", "DEBUG", "WARNING", "ERROR"], index=0)
            st.toggle("Enable Desktop Notifications", value=True)
        with c2:
            st.selectbox("Theme Override", ["System Default", "Dark Mode", "Light Mode"])
            st.toggle("Auto-Refresh Dashboard", value=False)
            
    st.markdown("---")
    if st.button("Save Configuration", type="primary"):
        # In a real app, this would write to config.json or .env
        st.success("Configuration saved successfully!")
        st.toast("Settings updated", icon="✅")

if __name__ == "__main__":
    main()
