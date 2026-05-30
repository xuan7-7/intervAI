"""
数据库会话 — engine / SessionLocal / get_db / 自动建库
"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from config import DATABASE_URL, APP_DEBUG, DB_NAME
from models import Base

# ─── 自动创建数据库（如不存在）─────────────────────────
_default_url = DATABASE_URL.rsplit("/", 1)[0] + "/mysql"
_default_engine = create_engine(_default_url, echo=False)
with _default_engine.connect() as conn:
    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} DEFAULT CHARACTER SET utf8mb4"))
_default_engine.dispose()

# ─── 数据库引擎 & 会话工厂 ────────────────────────────
engine = create_engine(DATABASE_URL, echo=APP_DEBUG)
SessionLocal = sessionmaker(bind=engine, autocommit=False)


def get_db():
    """FastAPI 依赖注入：每个请求一个会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """启动时自动建表"""
    import models.models  # 确保 ORM 模型注册
    Base.metadata.create_all(bind=engine)
