"""
SQLAlchemy ORM 模型定义
启动时自动建表，无需手动执行 SQL
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, create_engine
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from models import Base


class Question(Base):
    """面试题目"""
    __tablename__ = "questions"

    id         = Column(Integer, primary_key=True, autoincrement=True)
    title      = Column(String(500), nullable=False, comment="题目标题")
    answer     = Column(Text, comment="参考答案")
    industry   = Column(String(50), nullable=False, comment="行业标签")
    difficulty = Column(Integer, default=1, comment="难度 1-3")
    source     = Column(String(50), default="manual", comment="来源: manual / import")
    created_at = Column(DateTime, default=func.now())


class Interview(Base):
    """面试记录"""
    __tablename__ = "interviews"

    id          = Column(Integer, primary_key=True, autoincrement=True)
    position    = Column(String(100), nullable=False, comment="目标岗位")
    tech_stack  = Column(Text, comment="技术栈标签（逗号分隔）")
    status      = Column(String(20), default="ongoing", comment="ongoing / completed / aborted")
    duration    = Column(Integer, default=0, comment="练习时长(秒)")
    evaluation  = Column(Text, comment="AI 总评")
    resume_text = Column(Text, comment="上传简历的提取文本")
    created_at  = Column(DateTime, default=func.now())

    # 关联消息
    messages = relationship("InterviewMessage", back_populates="interview", cascade="all, delete-orphan")


class InterviewMessage(Base):
    """面试对话明细"""
    __tablename__ = "interview_messages"

    id           = Column(Integer, primary_key=True, autoincrement=True)
    interview_id = Column(Integer, ForeignKey("interviews.id", ondelete="CASCADE"), nullable=False, comment="所属面试记录")
    role         = Column(String(20), nullable=False, comment="interviewer / candidate")
    content      = Column(Text, nullable=False, comment="消息内容")
    created_at   = Column(DateTime, default=func.now())

    # 反向关联
    interview = relationship("Interview", back_populates="messages")
