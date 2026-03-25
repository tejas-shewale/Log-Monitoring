from apscheduler.schedulers.background import BackgroundScheduler
from docker_service import read_logs
from database import log_summary_collection
from datetime import datetime, timedelta
import threading

def start_log_reading():
    """Start continuous log reading in a background thread."""
    def log_reader():
        # Calls main dispatcher which supports docker/loki/victoria sources.
        read_logs()

    thread = threading.Thread(target=log_reader, daemon=True)
    thread.start()

def cleanup_old_logs():
    try:
        cutoff = datetime.utcnow() - timedelta(hours=24)
        result = log_summary_collection.delete_many({"last_seen": {"$lt": cutoff}})
        print(f"Cleaned up {result.deleted_count} old logs (24h retention)")
    except Exception as e:
        print(f"Error cleaning up logs: {e}")

scheduler = BackgroundScheduler()
# Start log reading immediately
start_log_reading()
# Daily cleanup
scheduler.add_job(cleanup_old_logs, 'interval', hours=24)
# scheduler.start()  # Don't start here, start in main


