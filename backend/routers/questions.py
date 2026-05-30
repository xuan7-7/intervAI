"""
题库模块 API — 题目 CRUD + 文件导入
"""
from fastapi import APIRouter, Depends, UploadFile, File, Form, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from pydantic import BaseModel, Field

from database import get_db
from models import Question

# ─── Pydantic 请求体 ─────────────────────────────
class QuestionBody(BaseModel):
    title: str
    answer: str = ""
    industry: str
    difficulty: int = Field(default=1, ge=1, le=3)

router = APIRouter(prefix="/api/questions", tags=["题库"])


# ─── 分页查询 ───────────────────────────────────
@router.get("")
def list_questions(
    keyword: str = Query(default="", description="关键词搜索"),
    industry: str = Query(default="", description="行业筛选"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """分页查询题目列表，支持行业筛选和关键词搜索"""
    q = db.query(Question)

    if industry:
        q = q.filter(Question.industry == industry)
    if keyword:
        q = q.filter(or_(
            Question.title.contains(keyword),
            Question.answer.contains(keyword),
        ))

    total = q.count()
    items = q.order_by(Question.created_at.desc()) \
             .offset((page - 1) * page_size) \
             .limit(page_size) \
             .all()

    return {
        "items": [serialize(item) for item in items],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


# ─── 新增 ───────────────────────────────────────
@router.post("")
def create_question(body: QuestionBody, db: Session = Depends(get_db)):
    """新增一道题目"""
    question = Question(
        title=body.title,
        answer=body.answer,
        industry=body.industry,
        difficulty=body.difficulty,
        source="manual",
    )
    db.add(question)
    db.commit()
    db.refresh(question)
    return serialize(question)


# ─── 编辑 ───────────────────────────────────────
@router.put("/{question_id}")
def update_question(question_id: int, body: QuestionBody, db: Session = Depends(get_db)):
    """编辑一道题目"""
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        return {"error": "题目不存在"}, 404

    question.title = body.title
    question.answer = body.answer
    question.industry = body.industry
    question.difficulty = body.difficulty
    db.commit()
    db.refresh(question)
    return serialize(question)


# ─── 删除 ───────────────────────────────────────
@router.delete("/{question_id}")
def delete_question(question_id: int, db: Session = Depends(get_db)):
    """删除一道题目"""
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        return {"error": "题目不存在"}, 404
    db.delete(question)
    db.commit()
    return {"ok": True}


# ─── 文件导入（预览）─────────────────────────────
@router.post("/import")
async def import_questions(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """上传文件，AI 切割分类，返回预览列表"""
    from services.file_service import parse_and_split

    # 校验文件类型
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if f".{ext}" not in {".md", ".txt", ".doc", ".docx"}:
        return {"error": f"不支持的文件格式: .{ext}"}, 400

    content = await file.read()
    items = await parse_and_split(content, file.filename)
    return {"items": items, "total": len(items)}


# ─── 确认导入 ───────────────────────────────────
@router.post("/import/confirm")
def confirm_import(items: list[dict], db: Session = Depends(get_db)):
    """确认导入，批量写入数据库"""
    count = 0
    for item in items:
        question = Question(
            title=item.get("title", ""),
            answer=item.get("answer", ""),
            industry=item.get("industry", "其他"),
            difficulty=item.get("difficulty", 1),
            source="import",
        )
        db.add(question)
        count += 1
    db.commit()
    return {"ok": True, "imported": count}


# ─── 序列化辅助 ─────────────────────────────────
def serialize(q: Question) -> dict:
    return {
        "id": q.id,
        "title": q.title,
        "answer": q.answer,
        "industry": q.industry,
        "difficulty": q.difficulty,
        "source": q.source,
        "created_at": q.created_at.strftime("%Y-%m-%d %H:%M:%S") if q.created_at else "",
    }
