"""
TDSS 3.0 Autonomous Launcher
Entry point for the fully automated trading system.
"""

import logging
import os
import sys
from core.autopilot import AutoPilot

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("tdss_autonomous.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger("Launcher")

def main():
    logger.info("==========================================")
    logger.info("   TDSS 3.0 AUTONOMOUS TRADING SYSTEM     ")
    logger.info("==========================================")
    
    # Verify environment
    if not os.path.exists(".env"):
        logger.warning("No .env file found. Please configure secrets.")
        # In production, we might exit here, but for now we proceed
        
    # Initialize AutoPilot
    try:
        pilot = AutoPilot()
        pilot.run_loop()
    except KeyboardInterrupt:
        logger.info("User interrupted. Exiting.")
    except Exception as e:
        logger.critical(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
