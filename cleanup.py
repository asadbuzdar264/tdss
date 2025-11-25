"""
Project Cleanup Script
Removes unnecessary files for production deployment
"""

import os
import shutil
import glob

print("="*60)
print("Cleaning Project for Production Deployment")
print("="*60)

# Files and directories to remove
REMOVE_ITEMS = [
    # Test files
    "test_*.py",
    "test_*.txt",
    
    # Temporary files
    "__pycache__",
    "*.pyc",
    "*.pyo",
    "*.pyd",
    ".Python",
    
    # IDE files
    ".idea",
    ".vscode",
    "*.swp",
    "*.swo",
    
    # Database files (will be regenerated)
    "data/test_*.db",
    "data/*_temp.db",
    
    # Log files
    "logs/*.log",
    
    # Backup test files
    "backups/*test*",
    
    # Virtual environment (not needed in Docker)
    # "venv",  # Commented out - keep if deploying without Docker
]

removed_count = 0

for pattern in REMOVE_ITEMS:
    matches = glob.glob(pattern, recursive=True)
    for item in matches:
        try:
            if os.path.isfile(item):
                os.remove(item)
                print(f"  Removed file: {item}")
                removed_count += 1
            elif os.path.isdir(item):
                shutil.rmtree(item)
                print(f"  Removed directory: {item}")
                removed_count += 1
        except Exception as e:
            print(f"  Failed to remove {item}: {e}")

print(f"\n✓ Cleanup complete! Removed {removed_count} items")
print("\nProduction-ready files:")
print("  - Core trading system")
print("  - Docker configuration")
print("  - Documentation")
print("  - Deployment scripts")
print("\n" + "="*60)
