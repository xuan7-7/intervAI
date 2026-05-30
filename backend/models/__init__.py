"""
数据库 ORM — 统一导出 Base 和所有模型
"""
from sqlalchemy.orm import declarative_base

Base = declarative_base()

from models.models import Question, Interview, InterviewMessage
