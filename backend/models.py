from sqlalchemy import Column, Integer, String, Text, DateTime, func
from database import Base
from datetime import datetime

class LogSummary(Base):
    __tablename__ = "log_summary"

    id = Column(Integer, primary_key=True, autoincrement=True)
    application = Column(String(100))
    log_type = Column(String(20))  # 'error' or 'warn'
    message = Column(Text)
    count = Column(Integer, default=1)
    first_seen = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow)
    context_before = Column(Text)  # 5 log lines before the error/warn
    context_after = Column(Text)   # 5 log lines after the error/warn