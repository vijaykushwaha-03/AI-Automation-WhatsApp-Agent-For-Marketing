import pandas as pd
from datetime import datetime
from typing import List, Dict
import threading

class Logger:
    def __init__(self):
        self.logs: List[Dict] = []
        self._lock = threading.Lock()
        
    def add_log(self, name: str, phone: str, message: str, status: str, error: str = ""):
        """
        Add a new log entry.
        """
        with self._lock:
            self.logs.append({
                "name": name,
                "phone": phone,
                "formatted_message": message,
                "status": status,
                "error": error,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            
    def get_logs(self) -> List[Dict]:
        """
        Get all logs.
        """
        with self._lock:
            return list(self.logs)
            
    def get_logs_df(self) -> pd.DataFrame:
        """
        Get logs as a pandas DataFrame.
        """
        with self._lock:
            if not self.logs:
                return pd.DataFrame(columns=["name", "phone", "formatted_message", "status", "error", "timestamp"])
            return pd.DataFrame(self.logs)
            
    def clear_logs(self):
        """
        Clear all logs.
        """
        with self._lock:
            self.logs = []

# Global logger instance
logger = Logger()
