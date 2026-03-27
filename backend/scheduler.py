from apscheduler.schedulers.background import BackgroundScheduler 
from docker_service import read_logs # Main log reading function that supports multiple sources (Docker, Loki, VictoriaMetrics)
from database import log_summary_collection # MongoDB collection for log summaries
from datetime import datetime, timedelta
import threading

def start_log_reading():
    """Start continuous log reading in a background thread."""
    def log_reader():
        # Calls main dispatcher which supports docker/loki/victoria sources.
        read_logs()

    thread = threading.Thread(target=log_reader, daemon=True)
    thread.start()

scheduler = BackgroundScheduler()
# Start log reading immediately
start_log_reading()




