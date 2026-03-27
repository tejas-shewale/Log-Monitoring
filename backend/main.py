import os # for environment variable configuration
import sys # for dynamic path manipulation to import local modules
import smtplib # for sending emails via SMTP
from email.message import EmailMessage # for constructing email messages with proper headers and content
from fastapi import FastAPI, HTTPException # for building the API and handling HTTP exceptions
from fastapi.middleware.cors import CORSMiddleware # for enabling CORS to allow frontend access to the API
from contextlib import asynccontextmanager # for managing lifespan events in FastAPI (startup/shutdown)
from datetime import datetime, timezone 
from dotenv import load_dotenv 
import traceback # for detailed error logging in email sending function



# LOAD ENV
env_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path=env_path)

print("=== ENV DEBUG ===")
print("SMTP_HOST:", os.getenv("SMTP_HOST"))
print("SMTP_USER:", os.getenv("SMTP_USER"))
print("SMTP_PASSWORD:", "SET" if os.getenv("SMTP_PASSWORD") else "NOT SET")
print("=================")

sys.path.insert(0, os.path.dirname(__file__))

from database import db, async_db, log_summary_collection, reports_collection
from similarity_service import find_similar_errors
from scheduler import start_log_reading, scheduler



# LIFESPAN
@asynccontextmanager
async def lifespan(app: FastAPI):
    start_log_reading()
    scheduler.start()
    yield
    scheduler.shutdown()

app = FastAPI(lifespan=lifespan)


# CORS
app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",  # frontend active host
        "http://127.0.0.1:5173",  # frontend active host (IP form)
         "http://localhost:8004",  # backend API host
        "http://127.0.0.1:8004",  # backend API host (IP form)
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ================================
# DB INIT
# ================================
if db is not None:
    print("MongoDB database initialized")
else:
    print("MongoDB connection failed - some features may not work")


# ================================
# EMAIL VALIDATION
# ================================
import re

def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


# ================================
# EMAIL FUNCTION
# ================================
def _send_email(to_emails, subject, body, cc=None):
    print("🔥 ENTERED _send_email FUNCTION")

    smtp_host = os.getenv('SMTP_HOST')
    smtp_port = int(os.getenv('SMTP_PORT', 587))
    smtp_user = os.getenv('SMTP_USER')
    smtp_password = os.getenv('SMTP_PASSWORD')
    smtp_from = smtp_user
    main_cc = os.getenv('MAIN_REPORT_EMAIL')

    if not smtp_user or not smtp_password:
        return False, "SMTP credentials missing (env not loaded)"

    all_emails = to_emails + (cc or [])
    invalid_emails = [email for email in all_emails if not is_valid_email(email)]
    if invalid_emails:
        return False, f"Invalid email addresses: {', '.join(invalid_emails)}"

    cc = cc or []
    all_cc = list({main_cc, *(c.strip() for c in cc if c.strip())})

    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = smtp_from
    msg['To'] = ', '.join(to_emails)
    if all_cc:
        msg['Cc'] = ', '.join(all_cc)
    msg.set_content(body)

    try:
        print("🔁 Connecting to SMTP...")
        with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
            server.set_debuglevel(1)
            server.ehlo()
            server.starttls()
            server.ehlo()
            print("🔐 Logging in...")
            server.login(smtp_user, smtp_password)
            print("📤 Sending email...")
            server.send_message(msg)
        print("✅ Email sent successfully")
        return True, None

    except Exception as e:
        print("❌ FULL ERROR:")
        traceback.print_exc()
        return False, str(e)


# ================================
# REPORT API
# ================================
@app.post("/reports")
def create_report(payload: dict):
    try:
        application = payload.get('application')
        reporter = payload.get('reporter', 'unknown')
        subject = payload.get('subject', 'Error report')
        message = payload.get('message', '')
        developer_emails = payload.get('developers', '')
        error_summary = payload.get('error_summary', '')

        if not application:
            raise HTTPException(status_code=400, detail='Application required')

        if not developer_emails:
            raise HTTPException(status_code=400, detail='Developers required')

        emails = [e.strip() for e in developer_emails.split(',') if e.strip()]
        cc_emails = payload.get('cc', '')

        report_doc = {
            "application": application,
            "reporter": reporter,
            "subject": subject,
            "status": 'Open',
            "message": message,
            "developer_emails": ', '.join(emails),
            "cc_emails": cc_emails,
            "error_summary": error_summary,
            "created_at": datetime.utcnow()
        }

        result = reports_collection.insert_one(report_doc)

        log_summary_collection.update_many(
            {"application": application},
            {"$set": {"status": "Report"}}
        )

        email_body = f"""
            Application: {application}
            Reporter: {reporter}

            Summary:
            {error_summary}

            Message:
            {message}
            """

        cc_list = [c.strip() for c in cc_emails.split(',') if c.strip()]
        print("📨 About to send email...")
        send_ok, error = _send_email(emails, subject, email_body, cc=cc_list)
        print("🔥 SEND RESULT:", send_ok, error)

        if send_ok:
            return {'status': 'ok', 'saved': True, 'email_sent': True}

        return {
            'status': 'failed',
            'saved': True,
            'email_sent': False,
            'error': error or 'Email send failed'
        }

    except Exception as e:
        print(f"Error creating report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ================================
# APPLICATIONS API
# ================================
@app.get("/applications")
def get_applications(start_time: str = None, end_time: str = None):
    try:
        match_conditions = {}
        if start_time or end_time:
            time_conditions = {}
            if start_time:
                time_conditions["$gte"] = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            if end_time:
                time_conditions["$lte"] = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            if time_conditions:
                match_conditions["first_seen"] = time_conditions

        pipeline = []
        if match_conditions:
            pipeline.append({"$match": match_conditions})

        pipeline.append({
            "$group": {
                "_id": "$application",

                # Total error events (sum of count field across all error docs)
                "error_count": {
                    "$sum": {"$cond": [{"$eq": ["$log_type", "error"]}, "$count", 0]}
                },

                
                "error_types": {
                    "$sum": {"$cond": [{"$eq": ["$log_type", "error"]}, 1, 0]}
                },

                # Total warning events (sum of count field across all warn docs)
                "warns": {
                    "$sum": {"$cond": [{"$eq": ["$log_type", "warn"]}, "$count", 0]}
                },

                "first_error": {
                    "$min": {"$cond": [{"$eq": ["$log_type", "error"]}, "$first_seen", None]}
                },
                "last_error": {
                    "$max": {"$cond": [{"$eq": ["$log_type", "error"]}, "$last_seen", None]}
                },
                "first_warn": {
                    "$min": {"$cond": [{"$eq": ["$log_type", "warn"]}, "$first_seen", None]}
                },
                "last_warn": {
                    "$max": {"$cond": [{"$eq": ["$log_type", "warn"]}, "$last_seen", None]}
                },

                "status_value": {
                    "$max": {
                        "$switch": {
                            "branches": [
                                {"case": {"$eq": ["$status", "Report"]}, "then": 3},
                                {"case": {"$eq": ["$status", "Open"]}, "then": 2},
                                {"case": {"$eq": ["$status", "Not Open"]}, "then": 1},
                                {"case": {"$eq": ["$status", "Resolved"]}, "then": 2},
                                {"case": {"$eq": ["$status", "Close"]}, "then": 1}
                            ],
                            "default": 1
                        }
                    }
                }
            }
        })

        # This is used to project the final fields we want to return, including calculating the monitoring time range and determining the overall status based on the max status value across all logs for that application. This way, if any log is in "Report" status, the whole application is considered "Report", otherwise if any log is "Open" it's "Open", etc.
        pipeline.append({
            "$project": {
                "application": "$_id",
                "error_count": 1,
                "error_types": 1, 
                "warns": 1,
                "monitoring_from": {"$min": ["$first_error", "$first_warn"]},
                "monitoring_to": {"$max": ["$last_error", "$last_warn"]},
                "status": {
                    "$switch": {
                        "branches": [
                            {"case": {"$eq": ["$status_value", 3]}, "then": "Report"},
                            {"case": {"$eq": ["$status_value", 2]}, "then": "Open"},
                            {"case": {"$eq": ["$status_value", 1]}, "then": "Not Open"}
                        ],
                        "default": "Not Open"
                    }
                }
            }
        })

        results = list(log_summary_collection.aggregate(pipeline))

        
        # We return the list of applications with their error/warning counts, monitoring time range, and overall status. The frontend can use this to display the application list and filter/sort as needed.
        applications = []
        for result in results:
            app_name = result['application']
            applications.append({
                'application': app_name,
                'error_count': result.get('error_count', 0),
                'error_types': result.get('error_types', 0),  # ✅ now matches detail page
                'warns': result.get('warns', 0),
                'monitoring_from': result.get('monitoring_from').isoformat() if result.get('monitoring_from') else None,
                'monitoring_to': result.get('monitoring_to').isoformat() if result.get('monitoring_to') else None,
            })

        return applications

    except Exception as e:
        print(f"Error getting applications: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# APPLICATION DETAIL API
@app.get("/applications/{app}")
def get_application(app: str):
    try:
        log_summary_collection.update_many(
            {"application": app},
            {"$set": {"status": "Open"}}
        )

        error_pipeline = [
            {"$match": {"application": app, "log_type": "error"}},
            {"$group": {"_id": None, "count": {"$sum": "$count"}}}
        ]
        error_result = list(log_summary_collection.aggregate(error_pipeline))
        error_count = error_result[0]["count"] if error_result else 0

        warn_pipeline = [
            {"$match": {"application": app, "log_type": "warn"}},
            {"$group": {"_id": None, "count": {"$sum": "$count"}}}
        ]
        warn_result = list(log_summary_collection.aggregate(warn_pipeline))
        warning_count = warn_result[0]["count"] if warn_result else 0

        return {
            'application': app,
            'error_count': error_count,
            'warning_count': warning_count
        }

    except Exception as e:
        print(f"Error getting application {app}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/applications/{app}/errors")
def get_application_errors(app: str, start_time: str = None, end_time: str = None, limit: int = 100):
    try:
        match_conditions = {"application": app, "log_type": "error"}
        if start_time or end_time:
            time_conditions = {}
            if start_time:
                time_conditions["$gte"] = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            if end_time:
                time_conditions["$lte"] = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            if time_conditions:
                match_conditions["first_seen"] = time_conditions

        errors = list(log_summary_collection.find(match_conditions)
                      .sort("last_seen", -1)
                      .limit(limit))

        return [{
            '_id': str(error['_id']),
            'message': error['message'],
            'count': error['count'],
            'first_seen': error['first_seen'].isoformat() if error.get('first_seen') else None,
            'last_seen': error['last_seen'].isoformat() if error.get('last_seen') else None,
            'context_before': error.get('context_before', ''),
            'context_after': error.get('context_after', '')
        } for error in errors]

    except Exception as e:
        print(f"Error getting errors for {app}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/applications/{app}/warnings")
def get_application_warnings(app: str, start_time: str = None, end_time: str = None, limit: int = 100):
    try:
        match_conditions = {"application": app, "log_type": "warn"}
        if start_time or end_time:
            time_conditions = {}
            if start_time:
                time_conditions["$gte"] = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            if end_time:
                time_conditions["$lte"] = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            if time_conditions:
                match_conditions["first_seen"] = time_conditions

        warnings = list(log_summary_collection.find(match_conditions)
                        .sort("last_seen", -1)
                        .limit(limit))

        return [{
            '_id': str(warning['_id']),
            'message': warning['message'],
            'count': warning['count'],
            'first_seen': warning['first_seen'].isoformat() if warning.get('first_seen') else None,
            'last_seen': warning['last_seen'].isoformat() if warning.get('last_seen') else None,
            'context_before': '',
            'context_after': ''
        } for warning in warnings]

    except Exception as e:
        print(f"Error getting warnings for {app}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/applications/{app}/warnings/rows")
def get_application_warning_rows(app: str, start_time: str = None, end_time: str = None, limit: int = 100):
    return get_application_warnings(app, start_time, end_time, limit)


@app.get("/applications/{app}/errors/{error_id}/similar")
def get_similar_errors(app: str, error_id: str, threshold: float = 0.8, limit: int = 100):
    try:
        from bson import ObjectId

        target_error = log_summary_collection.find_one({"_id": ObjectId(error_id)})
        if not target_error:
            raise HTTPException(status_code=404, detail="Error not found")

        log_type = target_error.get('log_type', 'error')

        rows = list(log_summary_collection.find({
            "application": app,
            "log_type": log_type
        }))

        all_similar_rows = find_similar_errors(target_error['message'], rows)

        similar_rows = [item for item in all_similar_rows if item['id'] != str(target_error['_id'])]

        total_similar_count = sum(
            item.get('count', 0) for item in similar_rows
        ) + target_error.get('count', 0)

        similar_preview = similar_rows[:limit]

        return {
            'application': app,
            'log_type': log_type,
            'base_error': {
                'id': str(target_error['_id']),
                'message': target_error.get('message', ''),
                'count': target_error.get('count', 0),
                'context_before': target_error.get('context_before', ''),
                'context_after': target_error.get('context_after', ''),
            },
            'similar_errors': similar_preview,
            'total_similar_count': total_similar_count,
            'shown_similar_count': len(similar_preview),
            'max_similar_shown': limit,
        }

    except Exception as e:
        print(f"Error getting similar errors for {app}/{error_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ================================
# ADMIN API
# ================================
@app.post("/admin/reset")
def reset_database():
    try:
        log_summary_collection.delete_many({})
        reports_collection.delete_many({})
        return {"status": "Database reset successfully"}
    except Exception as e:
        print(f"Error resetting database: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
    