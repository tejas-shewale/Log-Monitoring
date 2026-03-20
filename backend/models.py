from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.dialects.mysql import LONGTEXT
from database import Base
from datetime import datetime

class LogSummary(Base):
    __tablename__ = "log_summary"

    id = Column(Integer, primary_key=True, autoincrement=True)
    application = Column(String(100))
    log_type = Column(String(20))  # 'error' or 'warn'
    message = Column(LONGTEXT)
    count = Column(Integer, default=1)
    first_seen = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow)
    context_before = Column(LONGTEXT)  # 5 log lines before the error/warn
    context_after = Column(LONGTEXT)   # 5 log lines after the error/warn


class Report(Base):
    __tablename__ = "report"

    id = Column(Integer, primary_key=True, autoincrement=True)
    application = Column(String(100), nullable=False)
    reporter = Column(String(100), nullable=False)
    subject = Column(String(255), nullable=False)
    status = Column(String(50), default='Open')
    message = Column(LONGTEXT)
    developer_emails = Column(LONGTEXT)
    cc_emails = Column(LONGTEXT)
    error_summary = Column(LONGTEXT)
    created_at = Column(DateTime, default=datetime.utcnow)
