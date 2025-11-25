import unittest
import os
import sys
from unittest.mock import MagicMock
import pandas as pd
from datetime import datetime

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from alerts.manager import AlertManager

class TestAlertManager(unittest.TestCase):
    def setUp(self):
        self.test_log_file = "tests/data/test_alerts.csv"
        self.config = {
            'alerts': {
                'log_file': self.test_log_file,
                'telegram': {'enabled': True, 'bot_token': 'fake', 'chat_id': 'fake'},
                'email': {'enabled': False},
                'desktop': {'enabled': False}
            }
        }
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(self.test_log_file), exist_ok=True)
        
        self.manager = AlertManager(self.config)
        
        # Manually add a mock channel
        self.mock_channel = MagicMock()
        self.manager.add_channel(self.mock_channel)

    def tearDown(self):
        if os.path.exists(self.test_log_file):
            os.remove(self.test_log_file)
            
    def test_log_alert(self):
        """Test that alerts are logged to file and dispatched to channels."""
        timestamp = datetime.now()
        # log_alert only logs to file. send_alert logs AND dispatches.
        self.manager.send_alert("Test Alert", "This is a test", "INFO")
        
        # Verify file log
        # send_alert calls log_alert internally, so file should be written
        df = pd.read_csv(self.test_log_file)
        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]['title'], "Test Alert")
        
        # Verify dispatch
        self.mock_channel.send_alert.assert_called_once()

    def test_get_alert_history(self):
        """Test retrieving alert history."""
        # Log a few alerts
        self.manager.log_alert(datetime.now(), "Alert 1", "Msg 1", "INFO")
        self.manager.log_alert(datetime.now(), "Alert 2", "Msg 2", "WARNING")
        
        history = self.manager.get_alert_history(limit=5)
        self.assertEqual(len(history), 2)
        # tail() returns lines in order they appear in file (oldest to newest usually)
        # So the last item should be Alert 2
        self.assertEqual(history.iloc[-1]['title'], "Alert 2")
        
        # Assuming get_alert_history returns DataFrame.
        self.assertIsInstance(history, pd.DataFrame)

if __name__ == '__main__':
    unittest.main()
