from apscheduler.schedulers.background import BackgroundScheduler
from docker_service import read_logs
from database import SessionLocal
from models import LogSummary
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
    db = SessionLocal()
    try:
        cutoff = datetime.utcnow() - timedelta(hours=24)
        db.query(LogSummary).filter(LogSummary.last_seen < cutoff).delete()
        db.commit()
        print("Cleaned up old logs (24h retention)")
    except Exception as e:
        print(f"Error cleaning up logs: {e}")
        db.rollback()
    finally:
        db.close()

scheduler = BackgroundScheduler()
# Start log reading immediately
start_log_reading()
# Daily cleanup
scheduler.add_job(cleanup_old_logs, 'interval', hours=24)
# scheduler.start()  # Don't start here, start in main


