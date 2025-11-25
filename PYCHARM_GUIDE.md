# PyCharm Setup Guide - Antigravity Trading System

## 🎯 Quick Setup for PyCharm

You've already opened the `ddss` folder as a project in PyCharm. Here's how to get everything running:

---

## Step 1: Configure Python Interpreter

1. **Open Settings**:
   - `File` → `Settings` (or `Ctrl+Alt+S`)

2. **Set Python Interpreter**:
   - Navigate to: `Project: ddss` → `Python Interpreter`
   - Click the gear icon ⚙️ → `Add Interpreter` → `Add Local Interpreter`
   - Choose `Virtualenv Environment` → `New`
   - Location: `C:\Users\USER\Downloads\Documents\ddss\venv`
   - Base interpreter: Select your Python 3.9+ installation
   - Click `OK`

3. **Install Dependencies**:
   - PyCharm will detect `requirements.txt`
   - Click the banner that says "Install requirements"
   - OR manually: Open Terminal in PyCharm (bottom) and run:
     ```bash
     pip install -r requirements.txt
     ```

---

## Step 2: Mark Project Root

1. Right-click on the `ddss` folder in the Project view
2. Select `Mark Directory as` → `Sources Root`
   - This ensures Python can find all your modules

---

## Step 3: Run the Demo

### Method 1: Right-Click Run
1. In the Project view, find `demo.py`
2. Right-click on `demo.py`
3. Select `Run 'demo'`

### Method 2: Create Run Configuration
1. Click `Run` → `Edit Configurations...`
2. Click `+` → `Python`
3. Configure:
   - **Name**: `Demo`
   - **Script path**: `C:\Users\USER\Downloads\Documents\ddss\demo.py`
   - **Working directory**: `C:\Users\USER\Downloads\Documents\ddss`
   - **Python interpreter**: (should auto-select your venv)
4. Click `OK`
5. Click the green ▶️ play button or press `Shift+F10`

---

## Step 4: Run Tests

### Method 1: Right-Click Run
1. Navigate to `tests/run_all.py`
2. Right-click → `Run 'run_all'`

### Method 2: Create Test Configuration
1. `Run` → `Edit Configurations...`
2. Click `+` → `Python`
3. Configure:
   - **Name**: `All Tests`
   - **Script path**: `C:\Users\USER\Downloads\Documents\ddss\tests\run_all.py`
   - **Working directory**: `C:\Users\USER\Downloads\Documents\ddss`
4. Click `OK` and run

### Method 3: Use PyCharm's Test Runner (Advanced)
1. Right-click on the `tests` folder
2. Select `Run 'Python tests in tests'`
3. PyCharm will auto-detect unittest tests

---

## Step 5: Run the Dashboard

### Create Streamlit Run Configuration
1. `Run` → `Edit Configurations...`
2. Click `+` → `Python`
3. Configure:
   - **Name**: `Dashboard`
   - **Module name**: `streamlit` (NOT script path!)
   - **Parameters**: `run dashboard/app.py`
   - **Working directory**: `C:\Users\USER\Downloads\Documents\ddss`
4. Click `OK`
5. Run it - your browser will open automatically

---

## Step 6: Debug Mode

### Set Breakpoints
1. Click in the left margin (gutter) next to any line number
2. A red dot appears = breakpoint set

### Run in Debug Mode
1. Click the bug icon 🐛 next to the play button
2. Or press `Shift+F9`
3. Program will pause at breakpoints
4. Use the debug panel to:
   - Step over (`F8`)
   - Step into (`F7`)
   - Inspect variables
   - Evaluate expressions

---

## Common PyCharm Tasks

### View Project Structure
- Press `Alt+1` to toggle Project view
- Press `Ctrl+N` to search for files
- Press `Ctrl+Shift+N` to search for any file

### Terminal
- Press `Alt+F12` to open Terminal
- Run any command: `python demo.py`, `pip install`, etc.

### Python Console
- Press `Alt+Shift+E` to open Python Console
- Interactive Python REPL with project context
- Example:
  ```python
  from core.indicators import SMA
  sma = SMA(period=20)
  print(sma)
  ```

### Find in Files
- Press `Ctrl+Shift+F` to search across all files
- Useful for finding function definitions, usage, etc.

---

## Recommended Run Configurations

Create these for quick access:

### 1. Demo (Already covered above)
```
Script: demo.py
Working Dir: C:\Users\USER\Downloads\Documents\ddss
```

### 2. Tests
```
Script: tests/run_all.py
Working Dir: C:\Users\USER\Downloads\Documents\ddss
```

### 3. Dashboard
```
Module: streamlit
Parameters: run dashboard/app.py
Working Dir: C:\Users\USER\Downloads\Documents\ddss
```

### 4. Main Trading Bot (when ready)
```
Script: main.py
Working Dir: C:\Users\USER\Downloads\Documents\ddss
```

---

## PyCharm Tips for This Project

### 1. Code Navigation
- `Ctrl+Click` on any function/class to jump to definition
- `Ctrl+Alt+Left` to go back
- `Ctrl+B` to go to declaration

### 2. Refactoring
- `Shift+F6` to rename variables/functions
- `Ctrl+Alt+M` to extract method
- `Ctrl+Alt+V` to extract variable

### 3. Code Completion
- `Ctrl+Space` for basic completion
- `Ctrl+Shift+Space` for smart completion
- Type hints help PyCharm suggest better completions

### 4. Documentation
- Hover over any function to see docstring
- `Ctrl+Q` for quick documentation
- `Ctrl+P` for parameter info

### 5. TODO List
- `Alt+6` to view all TODO comments in project
- Add your own: `# TODO: your note here`

---

## Troubleshooting

### Issue: "No module named 'core'"
**Solution**: Mark `ddss` as Sources Root (Step 2 above)

### Issue: Imports show as errors but code runs
**Solution**: 
1. Invalidate caches: `File` → `Invalidate Caches...` → `Invalidate and Restart`
2. Ensure interpreter is set correctly

### Issue: Can't run Streamlit
**Solution**: 
1. Ensure streamlit is installed: `pip install streamlit`
2. Use Module name (not script path) in run configuration

---

## Quick Start Checklist

- [ ] Python interpreter configured (venv)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `ddss` marked as Sources Root
- [ ] Run `demo.py` successfully
- [ ] Run `tests/run_all.py` - all 22 tests pass
- [ ] Create run configurations for easy access
- [ ] (Optional) Run dashboard with Streamlit

---

## Next Steps

1. **Explore the Code**:
   - Start with `demo.py` to understand the flow
   - Use `Ctrl+Click` to navigate through function calls

2. **Run Tests**:
   - Right-click `tests/run_all.py` → Run
   - Should see: "Ran 22 tests in X.XXXs - OK"

3. **Modify and Experiment**:
   - Try changing parameters in `demo.py`
   - Add breakpoints and debug
   - Modify strategy logic in `strategy/ruleset.py`

4. **Launch Dashboard**:
   - Create Streamlit run configuration
   - Explore the interactive UI

---

**You're all set! Happy coding in PyCharm! 🚀**
