# Deployment Guide - Antigravity Trading System v2.0

## 🚀 Quick Deployment Options

### Option 1: PythonAnywhere (Free Tier)
### Option 2: Docker (Local or Cloud)
### Option 3: Railway.app (Free Tier)
### Option 4: Render.com (Free Tier)

---

## 📦 Option 1: PythonAnywhere Deployment

**Best for**: 24/7 automated trading with free hosting

### Step 1: Create Account
1. Go to https://www.pythonanywhere.com
2. Sign up for FREE account
3. Verify email

### Step 2: Upload Code
```bash
# On PythonAnywhere Bash console
git clone <your-repo-url>
cd ddss
```

Or upload ZIP file via Files tab

### Step 3: Install Dependencies
```bash
pip3.11 install --user -r requirements.txt
```

### Step 4: Configure Environment
```bash
# Create .env file
nano .env
```

Paste your API keys:
```env
BINANCE_API_KEY=your_testnet_key
BINANCE_API_SECRET=your_testnet_secret
```

### Step 5: Run Auto Trading
```bash
# Test first
python3.11 auto_trading.py

# Run in background (24/7)
nohup python3.11 auto_trading.py > logs/trading.log 2>&1 &
```

### Step 6: Monitor
```bash
# Check if running
ps aux | grep auto_trading

# View logs
tail -f logs/trading.log

# Check audit trail
sqlite3 data/audit_trail.db "SELECT * FROM audit_events ORDER BY timestamp DESC LIMIT 10;"
```

---

## 🐳 Option 2: Docker Deployment

**Best for**: Consistent deployment anywhere

### Step 1: Install Docker
- Windows: https://docs.docker.com/desktop/install/windows-install/
- Linux: `curl -fsSL https://get.docker.com | sh`

### Step 2: Build Image
```bash
cd ddss
docker build -t antigravity-trading:v2.0 .
```

### Step 3: Run Container
```bash
# Run auto trading
docker run -d \
  --name trading-bot \
  --restart unless-stopped \
  --env-file .env \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  antigravity-trading:v2.0

# Or use Docker Compose
docker-compose up -d
```

### Step 4: Monitor
```bash
# View logs
docker logs -f trading-bot

# Check status
docker ps

# Stop
docker stop trading-bot

# Restart
docker restart trading-bot
```

---

## 🚂 Option 3: Railway.app Deployment

**Best for**: Easy cloud deployment with free tier

### Step 1: Prepare
1. Push code to GitHub
2. Go to https://railway.app
3. Sign up with GitHub

### Step 2: Deploy
1. Click "New Project"
2. Select "Deploy from GitHub repo"
3. Choose your repository
4. Railway auto-detects Dockerfile

### Step 3: Configure
1. Go to Variables tab
2. Add environment variables:
   - `BINANCE_API_KEY`
   - `BINANCE_API_SECRET`

### Step 4: Deploy
1. Click "Deploy"
2. Wait for build
3. Bot starts automatically

### Step 5: Monitor
1. View logs in Railway dashboard
2. Check metrics
3. Set up alerts

---

## 🎨 Option 4: Render.com Deployment

**Best for**: Free hosting with persistent storage

### Step 1: Setup
1. Go to https://render.com
2. Sign up with GitHub
3. Connect repository

### Step 2: Create Service
1. Click "New +"
2. Select "Background Worker"
3. Choose repository
4. Set build command: `pip install -r requirements.txt`
5. Set start command: `python auto_trading.py`

### Step 3: Configure
1. Add environment variables
2. Set up persistent disk for data/
3. Enable auto-deploy

---

## 📊 24-Hour Testing Plan

### Before Starting
- [ ] Testnet API keys configured
- [ ] Risk limits set (max 2% per trade)
- [ ] Monitoring enabled
- [ ] Alerts configured

### During 24 Hours
**Every 6 Hours:**
- Check logs
- Review trades
- Monitor P&L
- Check system health

**Metrics to Track:**
- Total trades executed
- Win rate
- Total P&L
- Max drawdown
- System uptime
- Error count

### After 24 Hours
**Review:**
1. Audit trail: `data/audit_trail.db`
2. Trading logs: `logs/trading.log`
3. Performance metrics
4. Error patterns

**Export Reports:**
```python
from core.audit_query import AuditQuery
from core.audit_storage import AuditStorage

storage = AuditStorage("data/audit_trail.db")
query = AuditQuery(storage)

# Export all trades
query.export_to_csv("24h_trades.csv", limit=1000)

# Get statistics
stats = query.get_statistics()
print(stats)
```

---

## 🔍 Monitoring Commands

### Check System Status
```bash
# View running processes
ps aux | grep python

# Check logs
tail -f logs/trading.log

# Monitor in real-time
watch -n 5 'tail -20 logs/trading.log'
```

### Query Audit Trail
```bash
# Recent trades
sqlite3 data/audit_trail.db "SELECT * FROM audit_events WHERE event_type='trade_executed' ORDER BY timestamp DESC LIMIT 10;"

# Count trades
sqlite3 data/audit_trail.db "SELECT COUNT(*) FROM audit_events WHERE event_type='trade_executed';"

# Errors
sqlite3 data/audit_trail.db "SELECT * FROM audit_events WHERE event_type='system_error' ORDER BY timestamp DESC LIMIT 10;"
```

### Performance Metrics
```python
# Run this script
python -c "
from core.audit_logger import get_audit_logger
from core.audit_query import AuditQuery

audit = get_audit_logger()
query = AuditQuery(audit.storage)

# Get stats
stats = query.get_statistics()
print('Total Events:', stats['total_events'])
print('Event Types:', stats['events_by_type'])

# Get recent trades
trades = query.query_trades(limit=10)
print(f'Recent Trades: {len(trades)}')
"
```

---

## 🛡️ Safety Checklist

Before 24-hour run:
- [ ] Using TESTNET (not live)
- [ ] Risk limits configured
- [ ] Circuit breaker enabled
- [ ] Monitoring setup
- [ ] Alerts configured
- [ ] Backup strategy ready
- [ ] Emergency stop procedure known

---

## 📱 Monitoring Dashboard

### Access Dashboard Remotely

**If using Docker:**
```bash
# Dashboard accessible at http://your-ip:8501
docker-compose up -d dashboard
```

**If using PythonAnywhere:**
- Use Web tab to set up web app
- Point to `dashboard/app.py`
- Access at `yourusername.pythonanywhere.com`

---

## 🆘 Emergency Procedures

### Stop Trading Immediately
```bash
# Find process
ps aux | grep auto_trading

# Kill process
kill <PID>

# Or if using Docker
docker stop trading-bot
```

### Trigger Circuit Breaker
```python
from enterprise.features import get_scb
scb = get_scb()
scb.trigger("Manual emergency stop")
```

### Review What Happened
```bash
# Check logs
tail -100 logs/trading.log

# Check audit trail
sqlite3 data/audit_trail.db "SELECT * FROM audit_events ORDER BY timestamp DESC LIMIT 50;"
```

---

## 📈 Expected Results (24 Hours)

**Realistic Expectations:**
- Trades: 5-20 (depending on market volatility)
- Win Rate: 50-65%
- P&L: -2% to +5% (highly variable)
- Uptime: 99%+
- Errors: < 5

**Red Flags:**
- Win rate < 40%
- P&L < -10%
- Frequent errors (> 20)
- System crashes
- Circuit breaker triggers

---

## 🎯 Post-24h Analysis

### Generate Report
```bash
# Export trades
python -c "
from core.audit_query import AuditQuery
from core.audit_storage import AuditStorage

storage = AuditStorage('data/audit_trail.db')
query = AuditQuery(storage)

# Export
query.export_to_csv('24h_report.csv', limit=1000)
query.export_to_json('24h_report.json', limit=1000)

# Stats
stats = query.get_statistics()
print('=== 24-Hour Report ===')
print(f'Total Events: {stats[\"total_events\"]}')
print(f'Event Types: {stats[\"events_by_type\"]}')
"
```

### Review Checklist
- [ ] All trades logged
- [ ] No critical errors
- [ ] Risk limits respected
- [ ] Circuit breaker functional
- [ ] Audit trail complete
- [ ] Performance acceptable

---

## 🔄 Continuous Deployment

### Auto-Restart on Crash
```bash
# Using systemd (Linux)
sudo nano /etc/systemd/system/antigravity.service
```

```ini
[Unit]
Description=Antigravity Trading Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/ddss
ExecStart=/usr/bin/python3 auto_trading.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable antigravity
sudo systemctl start antigravity
sudo systemctl status antigravity
```

---

**Version**: 2.0.0  
**Last Updated**: November 2025  
**Status**: Production Ready

**Remember**: Always start with testnet. Never risk more than you can afford to lose.
