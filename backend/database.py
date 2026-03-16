from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# DATABASE_URL = "mysql+pymysql://root:Tejas@0502@localhost/log_automation"
DATABASE_URL = "mysql+pymysql://root:Tejas%400502@localhost:3306/log_automation"


engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()