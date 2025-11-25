# Antigravity Trading System - Quick Reference

## 🚀 Quick Start Commands

### Paper Trading (Beginner)
```bash
python paper_trading.py
```
- No real trades
- Real market data
- Learn the system

### Semi-Automated (Intermediate)
```bash
python semi_auto_trading.py
```
- Signals generated automatically
- You approve each trade
- Dashboard required for approval

### Fully Automated (Advanced)
```bash
python auto_trading.py
```
- ⚠️ **CAUTION**: Executes trades automatically
- Requires safety confirmation
- Monitor closely

### Dashboard
```bash
streamlit run dashboard/app.py
```
- Visual interface
- All features accessible
- Real-time monitoring

### Demo
```bash
python demo.py
```
- Quick demonstration
- Synthetic data
- See all features

### Tests
```bash
python tests/run_all.py
```
- Verify system health
- Check all components
- Should show 22/22 passing

---

## 📊 Trading Modes Comparison

| Feature | Paper | Semi-Auto | Auto | Manual |
|---------|-------|-----------|------|--------|
| Real Money | ❌ | ✅ | ✅ | ✅ |
| Auto Signals | ✅ | ✅ | ✅ | ❌ |
| Auto Execute | ❌ | ❌ | ✅ | ❌ |
| Approval Required | ❌ | ✅ | ❌ | ✅ |
| Best For | Learning | Building confidence | 24/7 trading | Full control |

---

## ⚙️ Configuration Files

### `.env` - API Keys
```env
BINANCE_API_KEY=your_key_here
BINANCE_API_SECRET=your_secret_here
```

### `config.py` - Trading Settings
```python
CONFIG = {
    'risk': {
        'max_drawdown': 0.10,      # 10%
        'risk_per_trade': 0.02,    # 2%
    },
    'strategy': {
        'min_confidence': 0.70,    # 70%
    }
}
```

---

## 🔐 Safety Features

### Circuit Breaker
```python
from enterprise.features import get_scb
scb = get_scb()
scb.trigger("Emergency stop")  # Manual trigger
```

### Risk Limits
- Max drawdown: 10%
- Max risk per trade: 2%
- Max daily loss: 5%
- Auto-enforced

### Audit Trail
```python
from core.audit_logger import get_audit_logger
audit = get_audit_logger()
# All trades logged automatically
```

---

## 📈 Key Indicators

| Indicator | Range | Buy Signal | Sell Signal |
|-----------|-------|------------|-------------|
| RSI | 0-100 | < 30 (oversold) | > 70 (overbought) |
| SMA | Price | Price > SMA | Price < SMA |
| Regime | - | Uptrend | Downtrend |

---

## 🎯 Signal Confidence

- **0.0-0.5**: Weak signal (ignore)
- **0.5-0.7**: Moderate signal (caution)
- **0.7-0.85**: Strong signal (good)
- **0.85-1.0**: Very strong signal (excellent)

---

## 📁 Important Files

| File | Purpose |
|------|---------|
| `USER_GUIDE.md` | Full documentation |
| `README.md` | Project overview |
| `QUICKSTART.md` | Quick setup guide |
| `PYCHARM_GUIDE.md` | PyCharm setup |
| `REAL_MARKET_GUIDE.md` | Live trading guide |
| `RELEASE_NOTES.md` | Version history |

---

## 🆘 Troubleshooting

### "API Key Invalid"
- Check `.env` file exists
- Verify keys are correct
- No extra spaces

### "No Data"
- Check internet connection
- Verify exchange accessible
- Try different symbol

### "Tests Failing"
```bash
pip install -r requirements.txt --force-reinstall
python tests/run_all.py
```

---

## 📞 Getting Help

1. Read `USER_GUIDE.md`
2. Check logs in `logs/` directory
3. Review audit trail: `data/audit_trail.db`
4. Check dashboard system status

---

## ⚡ Pro Tips

### For Beginners
1. Start with paper trading
2. Run for 1+ week
3. Understand each signal
4. Learn risk management

### For Intermediate
1. Use semi-auto mode
2. Backtest thoroughly
3. Start with small capital
4. Monitor daily

### For Advanced
1. Customize strategies
2. Use advanced features
3. Optimize parameters
4. Scale gradually

---

## 🎓 Learning Path

**Week 1**: Paper trading + Dashboard  
**Week 2**: Backtesting + Strategy tuning  
**Week 3**: Semi-auto with small capital  
**Week 4**: Increase capital gradually  
**Month 2+**: Consider full automation  

---

## ✅ Pre-Live Checklist

- [ ] Paper trading for 1+ week
- [ ] Backtested 6+ months
- [ ] Risk limits configured
- [ ] API keys secured
- [ ] Monitoring enabled
- [ ] Alerts configured
- [ ] Backup strategy ready
- [ ] Emergency stop known
- [ ] Small capital start
- [ ] All signals understood

---

**Version**: 2.0.0  
**Last Updated**: November 2025

**Disclaimer**: Trading involves risk. Use at your own risk.
