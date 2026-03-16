from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, SessionLocal
from models import Base, LogSummary
from sqlalchemy import func, distinct

app = FastAPI()

# Enable CORS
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

Base.metadata.create_all(bind=engine)

# Import and start scheduler after app creation
from scheduler import start_log_reading, scheduler
start_log_reading()
scheduler.start()


@app.get("/")
def home():
    return {"message": "Log Automation Running"}

from datetime import datetime

@app.get("/applications")
def get_applications(start_time: str = None, end_time: str = None):
    db = SessionLocal()
    try:
        query = db.query(LogSummary)
        if start_time:
            start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            query = query.filter(LogSummary.last_seen >= start_dt)
        if end_time:
            end_dt = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            query = query.filter(LogSummary.last_seen <= end_dt)

        # Get distinct applications from filtered logs
        apps_query = query.with_entities(LogSummary.application).distinct().all()
        applications = [app[0] for app in apps_query]

        result = []
        for app in applications:
            app_query = query.filter(LogSummary.application == app)
            error_types = app_query.filter(LogSummary.log_type == "error").with_entities(LogSummary.message).distinct().count()
            warns = app_query.filter(LogSummary.log_type == "warn").with_entities(func.sum(LogSummary.count)).scalar() or 0
            min_time = app_query.with_entities(func.min(LogSummary.last_seen)).scalar()
            max_time = app_query.with_entities(func.max(LogSummary.last_seen)).scalar()
            monitoring_from = min_time.isoformat() if min_time else None
            monitoring_to = max_time.isoformat() if max_time else None
            result.append({
                "application": app,
                "error_types": error_types,
                "warns": warns,
                "monitoring_from": monitoring_from,
                "monitoring_to": monitoring_to
            })
        return result
    finally:
        db.close()

@app.get("/applications/{app}")
def get_application(app: str):
    db = SessionLocal()
    try:
        error_types = db.query(func.count(distinct(LogSummary.message))).filter_by(application=app, log_type="error").scalar() or 0
        warns = db.query(func.sum(LogSummary.count)).filter_by(application=app, log_type="warn").scalar() or 0
        min_time = db.query(func.min(LogSummary.first_seen)).filter_by(application=app).scalar()
        max_time = db.query(func.max(LogSummary.last_seen)).filter_by(application=app).scalar()
        monitoring_from = min_time.isoformat() if min_time else None
        monitoring_to = max_time.isoformat() if max_time else None
        return {
            "application": app,
            "error_types": error_types,
            "warns": warns,
            "monitoring_from": monitoring_from,
            "monitoring_to": monitoring_to
        }
    finally:
        db.close()

def _parse_iso(dt_str: str):
    if not dt_str:
        return None
    return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))


@app.get("/applications/{app}/errors")
def get_errors(app: str, start_time: str = None, end_time: str = None):
    db = SessionLocal()
    try:
        query = db.query(LogSummary).filter_by(application=app, log_type="error")
        if start_time:
            query = query.filter(LogSummary.last_seen >= _parse_iso(start_time))
        if end_time:
            query = query.filter(LogSummary.last_seen <= _parse_iso(end_time))
        errors = query.all()
        return [{
            "id": err.id,
            "message": err.message,
            "count": err.count,
            "context_before": err.context_before,
            "context_after": err.context_after,
        } for err in errors]
    finally:
        db.close()


@app.get("/applications/{app}/warnings")
def get_warnings(app: str, start_time: str = None, end_time: str = None):
    db = SessionLocal()
    try:
        query = db.query(LogSummary).filter_by(application=app, log_type="warn")
        if start_time:
            query = query.filter(LogSummary.last_seen >= _parse_iso(start_time))
        if end_time:
            query = query.filter(LogSummary.last_seen <= _parse_iso(end_time))

        total_warns = query.with_entities(func.sum(LogSummary.count)).scalar() or 0
        # Return a single combined warning object for the app
        return [{
            "id": 0,
            "message": "Warnings",
            "count": total_warns,
            "context_before": None,
            "context_after": None,
        }]
    finally:
        db.close()


@app.get("/applications/{app}/errors/{error_id}/similar")
def get_similar_errors(app: str, error_id: int, start_time: str = None, end_time: str = None):
    db = SessionLocal()
    try:
        base_error = db.query(LogSummary).filter_by(application=app, log_type="error", id=error_id).first()
        if not base_error:
            return []

        query = db.query(LogSummary).filter_by(application=app, log_type="error")
        if start_time:
            query = query.filter(LogSummary.last_seen >= _parse_iso(start_time))
        if end_time:
            query = query.filter(LogSummary.last_seen <= _parse_iso(end_time))

        errors = query.all()
        from similarity_service import find_similar_errors
        similar = find_similar_errors(base_error.message, errors)
        # Include a total count across similar errors
        total_similar_count = sum(item.get("count", 0) for item in similar)
        return {
            "base_error": {
                "id": base_error.id,
                "message": base_error.message,
                "count": base_error.count,
            },
            "total_similar_count": total_similar_count,
            "similar_errors": similar,
        }
    finally:
        db.close()