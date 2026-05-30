"""
报告模块 API — 统计概览 + 最近记录
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models import Interview

router = APIRouter(prefix="/api/reports", tags=["报告"])


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    """累计面试次数与总时长"""
    total = db.query(func.count(Interview.id)).scalar() or 0
    total_duration = db.query(func.coalesce(func.sum(Interview.duration), 0)).scalar() or 0
    return {"total_interviews": total, "total_duration": total_duration}


@router.get("/recent")
def get_recent(db: Session = Depends(get_db)):
    """最近 5 次面试记录"""
    interviews = (
        db.query(Interview)
        .order_by(Interview.created_at.desc())
        .limit(5)
        .all()
    )
    return [
        {
            "id": iv.id,
            "position": iv.position,
            "status": iv.status,
            "duration": iv.duration,
            "evaluation": iv.evaluation,
            "created_at": iv.created_at.strftime("%Y-%m-%d %H:%M:%S") if iv.created_at else "",
        }
        for iv in interviews
    ]
