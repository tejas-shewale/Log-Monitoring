import os
import sys
import smtplib
from email.message import EmailMessage
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from datetime import datetime, timezone

# ensure local module imports work when running from backend/ or workspace root
sys.path.insert(0, os.path.dirname(__file__))

from database import engine, SessionLocal
from models import Base, LogSummary, Report
from sqlalchemy import func, or_, and_, text

from similarity_service import merge_similar_error_rows, find_similar_errors
from scheduler import start_log_reading, scheduler


# ================================
# LIFESPAN (MODERN STARTUP)
# ================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Starting log reader and scheduler...")
    start_log_reading()
    scheduler.start()

    yield

    print("🛑 Shutting down scheduler...")
    scheduler.shutdown()


app = FastAPI(lifespan=lifespan)


# ================================
# 🌐 CORS
# ================================
origins = [
    "http://localhost:5173",
    "http://localhost:5174",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ================================
# 🗄️ DB INIT
# ================================
Base.metadata.create_all(bind=engine)

# Make sure MySQL uses LONGTEXT for the large logs and context columns
if engine.dialect.name == 'mysql':
    with engine.connect() as conn:
        try:
            conn.execute(text("ALTER TABLE log_summary MODIFY message LONGTEXT"))
            conn.execute(text("ALTER TABLE log_summary MODIFY context_before LONGTEXT"))
            conn.execute(text("ALTER TABLE log_summary MODIFY context_after LONGTEXT"))
        except Exception as e:
            # May already be LONGTEXT or table missing; proceed gracefully
            print(f"DB column alter skipped or failed: {e}")


# ================================
# 🏠 ROOT
# ================================
@app.get("/")
def home():
    return {"message": "Log Monitoring Running 🚀"}


# ================================
# 🧠 HELPER
# ================================
def _parse_iso(dt_str: str):
    if not dt_str:
        return None

    parsed = datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
    return parsed


def _send_email(to_emails, subject, body, cc=None):
    smtp_host = os.getenv('SMTP_HOST', 'localhost')
    smtp_port = int(os.getenv('SMTP_PORT', 25))
    smtp_user = os.getenv('SMTP_USER')
    smtp_password = os.getenv('SMTP_PASSWORD')
    smtp_from = os.getenv('SMTP_FROM', 'noreply@example.com')
    main_cc = os.getenv('MAIN_REPORT_EMAIL', 'main-dev@example.com')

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
        with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
            server.ehlo()
            if smtp_user and smtp_password:
                server.starttls()
                server.login(smtp_user, smtp_password)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Failed to send report email: {e}")
        return False


# ================================
# 📊 APPLICATION SUMMARY
# ================================
@app.get("/applications")
def get_applications(start_time: str = None, end_time: str = None):
    db = SessionLocal()
    import time
    start_time_total = time.time()
    print(f"get_applications: start start_time={start_time} end_time={end_time}")
    try:
        base_query = db.query(LogSummary)

        if start_time:
            base_query = base_query.filter(
                LogSummary.last_seen >= _parse_iso(start_time)
            )
        if end_time:
            base_query = base_query.filter(
                LogSummary.last_seen <= _parse_iso(end_time)
            )

        applications = [
            row[0]
            for row in base_query.with_entities(LogSummary.application).distinct().all()
        ]

        result = []

        for app_name in applications:
            app_start = time.time()

            error_query = db.query(LogSummary).filter_by(
                application=app_name,
                log_type="error"
            ).filter(~LogSummary.message.ilike("%WARNING%"))

            if start_time:
                error_query = error_query.filter(
                    LogSummary.last_seen >= _parse_iso(start_time)
                )
            if end_time:
                error_query = error_query.filter(
                    LogSummary.last_seen <= _parse_iso(end_time)
                )

            raw_error_count = error_query.count()
            if raw_error_count <= 500:
                errors_for_grouping = error_query.all()
                grouped_errors_count = len(merge_similar_error_rows(errors_for_grouping))
            else:
                # Fallback for large volumes: distinct raw message count (approximate)
                grouped_errors_count = error_query.with_entities(func.count(func.distinct(LogSummary.message))).scalar() or 0

            # WARN QUERY
            warn_query = db.query(LogSummary).filter_by(application=app_name).filter(
                or_(
                    LogSummary.log_type == "warn",
                    and_(
                        LogSummary.log_type == "error",
                        LogSummary.message.ilike("%WARNING%")
                    )
                )
            )

            if start_time:
                warn_query = warn_query.filter(
                    LogSummary.last_seen >= _parse_iso(start_time)
                )
            if end_time:
                warn_query = warn_query.filter(
                    LogSummary.last_seen <= _parse_iso(end_time)
                )

            warns = warn_query.with_entities(func.sum(LogSummary.count)).scalar() or 0

            min_time = error_query.with_entities(func.min(LogSummary.last_seen)).scalar()
            max_time = error_query.with_entities(func.max(LogSummary.last_seen)).scalar()

            app_elapsed = time.time() - app_start
            print(f"get_applications: app={app_name} error_count={raw_error_count} grouped={grouped_errors_count} elapsed={app_elapsed:.3f}s")
            result.append({
                "application": app_name,
                "error_types": grouped_errors_count,
                "warns": warns,
                "monitoring_from": min_time.isoformat() if min_time else None,
                "monitoring_to": max_time.isoformat() if max_time else None
            })

        total_elapsed = time.time() - start_time_total
        print(f"get_applications: done total_elapsed={total_elapsed:.3f}s")
        return result

    finally:
        db.close()


# ================================
# 📄 APPLICATION DETAILS
# ================================
@app.get("/applications/{app}")
def get_application(app: str):
    db = SessionLocal()
    try:
        error_query = db.query(LogSummary).filter_by(
            application=app,
            log_type="error"
        ).filter(~LogSummary.message.ilike("%WARNING%"))

        error_count = error_query.count()
        grouped_count = error_query.with_entities(func.count(func.distinct(LogSummary.message))).scalar() or 0

        warns = db.query(func.sum(LogSummary.count)).filter_by(
            application=app,
            log_type="warn"
        ).scalar() or 0

        min_time = db.query(func.min(LogSummary.last_seen)).filter_by(application=app).scalar()
        max_time = db.query(func.max(LogSummary.last_seen)).filter_by(application=app).scalar()

        return {
            "application": app,
            "error_types": grouped_count,
            "warns": warns,
            "monitoring_from": min_time.isoformat() if min_time else None,
            "monitoring_to": max_time.isoformat() if max_time else None
        }

        min_time = db.query(func.min(LogSummary.last_seen)).filter_by(application=app).scalar()
        max_time = db.query(func.max(LogSummary.last_seen)).filter_by(application=app).scalar()

        return {
            "application": app,
            "error_types": len(grouped),
            "warns": warns,
            "monitoring_from": min_time.isoformat() if min_time else None,
            "monitoring_to": max_time.isoformat() if max_time else None
        }

    finally:
        db.close()


# ================================
# ❌ ERROR DETAILS
# ================================
@app.get("/applications/{app}/errors")
def get_errors(app: str, start_time: str = None, end_time: str = None):
    db = SessionLocal()
    try:
        query = db.query(LogSummary).filter_by(application=app, log_type="error")
        query = query.filter(~LogSummary.message.ilike("%WARNING%"))

        if start_time:
            query = query.filter(LogSummary.last_seen >= _parse_iso(start_time))
        if end_time:
            query = query.filter(LogSummary.last_seen <= _parse_iso(end_time))

        merged = merge_similar_error_rows(query.all())

        return [{
            "id": err["id"],
            "message": err["message"],
            "count": err["count"],
            "context_before": err["context_before"],
            "context_after": err["context_after"],
        } for err in merged]

    finally:
        db.close()


# ================================
# 💬 REPORTS
@app.post("/reports")
def create_report(payload: dict):
    db = SessionLocal()
    try:
        application = payload.get('application')
        reporter = payload.get('reporter', 'unknown')
        subject = payload.get('subject', 'Error report')
        message = payload.get('message', '')
        status = 'Open'  # fixed status in form per requirement
        developer_emails = payload.get('developers', '')
        error_summary = payload.get('error_summary', '')

        if not application:
            raise HTTPException(status_code=400, detail='Application is required')
        if not developer_emails:
            raise HTTPException(status_code=400, detail='Developer emails are required')

        emails = [email.strip() for email in developer_emails.split(',') if email.strip()]
        if not emails:
            raise HTTPException(status_code=400, detail='No valid developer email addresses provided')

        cc_emails = payload.get('cc', '')

        report = Report(
            application=application,
            reporter=reporter,
            subject=subject,
            status=status,
            message=message,
            developer_emails=', '.join(emails),
            cc_emails=cc_emails,
            error_summary=error_summary,
            created_at=datetime.utcnow()
        )

        db.add(report)
        db.commit()

        email_body = f"Application: {application}\nReporter: {reporter}\nStatus: {status}\n\nSummary:\n{error_summary}\n\nMessage:\n{message}\n"
        # include CC in email (MAIN_REPORT_EMAIL always included by _send_email and cc from payload maximum overlap)
        cc_emails_list = [c.strip() for c in cc_emails.split(',') if c.strip()]
        send_ok = _send_email(emails, subject, email_body, cc=cc_emails_list)

        return {
            'status': 'ok' if send_ok else 'failed',
            'saved': True,
            'email_sent': send_ok
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        print(f"Error creating report: {e}")
        raise HTTPException(status_code=500, detail='Unable to create report')
    finally:
        db.close()


# ================================
# Similar Errors
@app.get("/applications/{app}/errors/{error_id}/similar")
def get_similar_error_group(app: str, error_id: int):
    db = SessionLocal()
    try:
        item = db.query(LogSummary).filter_by(application=app, log_type="error", id=error_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="Error not found")

        candidates = db.query(LogSummary).filter_by(application=app, log_type="error").filter(~LogSummary.message.ilike("%WARNING%"))
        similar = find_similar_errors(item.message, candidates.all())

        # Exclude base item from similar list
        similar = [s for s in similar if s["id"] != item.id]

        return {
            "base_error": {
                "id": item.id,
                "message": item.message,
                "count": item.count,
                "context_before": item.context_before,
                "context_after": item.context_after,
            },
            "similar_errors": similar,
            "total_similar_count": len(similar)
        }
    finally:
        db.close()


# ================================
# ⚠️ WARNINGS
# ================================
@app.get("/applications/{app}/warnings")
def get_warnings(app: str):
    db = SessionLocal()
    try:
        total = db.query(func.sum(LogSummary.count)).filter_by(
            application=app,
            log_type="warn"
        ).scalar() or 0

        return [{
            "id": 0,
            "message": "Warnings",
            "count": total
        }]

    finally:
        db.close()


@app.get("/applications/{app}/warnings/rows")
def get_warning_rows(app: str, start_time: str = None, end_time: str = None, offset: int = 0, limit: int = 10):
    db = SessionLocal()
    try:
        query = db.query(LogSummary).filter_by(application=app, log_type="warn")

        if start_time:
            query = query.filter(LogSummary.last_seen >= _parse_iso(start_time))
        if end_time:
            query = query.filter(LogSummary.last_seen <= _parse_iso(end_time))

        rows = query.order_by(LogSummary.last_seen.desc()).offset(offset).limit(limit).all()

        return [
            {
                "id": row.id,
                "message": row.message,
                "count": row.count,
                "first_seen": row.first_seen.isoformat() if row.first_seen else None,
                "last_seen": row.last_seen.isoformat() if row.last_seen else None,
                "context_before": row.context_before,
                "context_after": row.context_after,
            }
            for row in rows
        ]

    finally:
        db.close()


# RESET
# ================================
@app.post("/admin/reset")
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    return {"message": "Database reset successful"}