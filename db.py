from datetime import datetime, timezone
from sqlalchemy import (
    Column, String, Text, Integer, DateTime, create_engine
)
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = "sqlite:///./reddit_monitor.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


class Post(Base):
    __tablename__ = "posts"

    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    body = Column(Text, nullable=True)
    url = Column(String, nullable=False)
    author = Column(String, nullable=True)
    subreddit = Column(String, nullable=False)
    subreddit_subscribers = Column(Integer, nullable=True)
    keyword_matched = Column(String, nullable=False)
    created_utc = Column(DateTime, nullable=False)
    scanned_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    status = Column(String, default="new")  # new / skipped


class ScanLog(Base):
    __tablename__ = "scan_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scanned_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    keyword = Column(String, nullable=False)
    posts_found = Column(Integer, default=0)
    trigger = Column(String, nullable=False)  # scheduled / manual


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
