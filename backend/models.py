from datetime import datetime

# Document structures (for reference)
LOG_SUMMARY_SCHEMA = {
    "application": str,
    "log_type": str,  # 'error' or 'warn'
    "message": str, # the error/warning message (after normalization)
    "count": int,
    "first_seen": datetime,
    "last_seen": datetime,
    "context_before": str,  # 5 log lines before the error/warn (only for errors)
    "context_after": str,   # 5 log lines after the error/warn (only for errors)
    "status": str,  # 'Not Open', 'Open', 'Report', 'Resolved'
}

REPORT_SCHEMA = {
    "application": str,
    "reporter": str,
    "subject": str,
    "status": str,  # 'Open', 'Closed', etc.
    "message": str,
    "developer_emails": str,  # comma-separated
    "cc_emails": str,         # comma-separated
    "error_summary": str,
    "created_at": datetime,
}
