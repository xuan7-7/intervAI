"""
面试模块 API — 创建面试 / SSE 流式对话 / 结束 / 历史
"""
import json
import logging
from datetime import datetime

from fastapi import APIRouter, Depends, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models import Interview, InterviewMessage
from services.ai_service import stream_chat, generate_evaluation
from services.file_service import extract_text
import redis

from pydantic import BaseModel

from config import REDIS_HOST, REDIS_PORT, REDIS_DB

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/interviews", tags=["面试"])


class ChatBody(BaseModel):
    message: str

# Redis 连接
_redis = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)


# ─── 创建面试 ───────────────────────────────────
@router.post("")
async def create_interview(
    position: str = Form(...),
    tech_stack: str = Form(default=""),
    resume_file: UploadFile | None = File(default=None),
    db: Session = Depends(get_db),
):
    """创建新面试，返回 interview_id + AI 开场问题"""
    # 解析简历
    resume_text = ""
    if resume_file:
        content = await resume_file.read()
        try:
            resume_text = extract_text(content, resume_file.filename)
        except Exception as e:
            logger.warning(f"简历解析失败: {e}")

    # 创建面试记录
    interview = Interview(
        position=position,
        tech_stack=tech_stack,
        status="ongoing",
        resume_text=resume_text,
    )
    db.add(interview)
    db.commit()
    db.refresh(interview)

    # AI 生成开场问题
    try:
        gen = stream_chat(
            position=position,
            tech_stack=tech_stack,
            resume_text=resume_text,
            history=[],
            question_count=0,
        )
        first_question = ""
        async for chunk in gen:
            first_question += chunk
    except Exception as e:
        first_question = f"你好！欢迎参加{position}岗位的模拟面试，请先简单介绍一下自己吧。"

    # 保存开场问题
    msg = InterviewMessage(interview_id=interview.id, role="interviewer", content=first_question)
    db.add(msg)
    db.commit()

    # 初始化 Redis 计数
    _redis.set(f"interview:{interview.id}:question_count", 1, ex=7200)

    return {
        "id": interview.id,
        "position": position,
        "first_question": first_question,
    }


# ─── SSE 流式对话 ───────────────────────────────
@router.post("/{interview_id}/chat")
async def chat(
    interview_id: int,
    body: ChatBody,
    db: Session = Depends(get_db),
):
    """SSE 流式：先收集 AI 完整回复并保存，再流式返回给前端"""
    import asyncio

    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        return StreamingResponse(_sse_error("面试不存在"), media_type="text/event-stream")
    if interview.status != "ongoing":
        return StreamingResponse(_sse_error("面试已结束"), media_type="text/event-stream")

    # 1. 保存用户消息
    db.add(InterviewMessage(interview_id=interview_id, role="candidate", content=body.message))
    db.commit()

    # 2. 历史消息
    history_msgs = (
        db.query(InterviewMessage)
        .filter(InterviewMessage.interview_id == interview_id)
        .order_by(InterviewMessage.created_at.asc())
        .all()
    )
    history = [{"role": m.role, "content": m.content} for m in history_msgs]

    # 3. 已提问数
    try:
        qc = int(_redis.get(f"interview:{interview_id}:question_count") or 0)
    except Exception:
        qc = sum(1 for m in history_msgs if m.role == "interviewer")
    question_count = qc + 1

    # 4. 收集 AI 完整回复（先拿完再流式输出，避免 async generator 冲突）
    if question_count > 8:
        full_reply = "本次面试已进行足够轮次，现在为你生成综合评价。"
    else:
        full_reply = ""
        async for chunk in stream_chat(
            position=interview.position,
            tech_stack=interview.tech_stack or "",
            resume_text=interview.resume_text or "",
            history=history,
            question_count=question_count,
        ):
            full_reply += chunk

    # 5. 保存 AI 回复到数据库
    if full_reply.strip():
        db.add(InterviewMessage(interview_id=interview_id, role="interviewer", content=full_reply))
        db.commit()
    try:
        _redis.set(f"interview:{interview_id}:question_count", question_count, ex=7200)
    except Exception:
        pass

    # 6. 模拟流式逐字返回
    async def simulate_stream():
        for char in full_reply:
            yield f"data: {char}\n\n"
            await asyncio.sleep(0)  # 让出事件循环
        yield "data: [DONE]\n\n"

    return StreamingResponse(simulate_stream(), media_type="text/event-stream")


# ─── 结束面试 ───────────────────────────────────
@router.post("/{interview_id}/end")
async def end_interview(interview_id: int, db: Session = Depends(get_db)):
    """结束面试，生成 AI 评价"""
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        return {"error": "面试不存在"}, 404

    # 获取历史消息
    history_msgs = (
        db.query(InterviewMessage)
        .filter(InterviewMessage.interview_id == interview_id)
        .order_by(InterviewMessage.created_at.asc())
        .all()
    )
    history = [{"role": m.role, "content": m.content} for m in history_msgs]

    evaluation = await _do_end(interview, history, db)
    return {"ok": True, "evaluation": evaluation}


async def _do_end(interview: Interview, history: list, db: Session) -> str:
    """执行结束流程：生成评价 + 更新记录 + 清理 Redis"""
    evaluation = await generate_evaluation(
        position=interview.position,
        tech_stack=interview.tech_stack or "",
        history=history,
    )

    # 计算时长
    first_msg = (
        db.query(func.min(InterviewMessage.created_at))
        .filter(InterviewMessage.interview_id == interview.id)
        .scalar()
    )
    last_msg = (
        db.query(func.max(InterviewMessage.created_at))
        .filter(InterviewMessage.interview_id == interview.id)
        .scalar()
    )
    duration = 0
    if first_msg and last_msg:
        duration = int((last_msg - first_msg).total_seconds())

    interview.status = "completed"
    interview.evaluation = evaluation
    interview.duration = duration
    db.commit()

    # 清理 Redis
    try:
        _redis.delete(f"interview:{interview.id}:question_count")
    except Exception:
        pass

    return evaluation


# ─── 获取对话历史 ───────────────────────────────
@router.get("/{interview_id}/messages")
def get_messages(interview_id: int, db: Session = Depends(get_db)):
    """获取某场面试的完整对话历史"""
    messages = (
        db.query(InterviewMessage)
        .filter(InterviewMessage.interview_id == interview_id)
        .order_by(InterviewMessage.created_at.asc())
        .all()
    )
    return [
        {
            "id": m.id,
            "role": m.role,
            "content": m.content,
            "created_at": m.created_at.strftime("%Y-%m-%d %H:%M:%S") if m.created_at else "",
        }
        for m in messages
    ]


# ─── SSE 错误响应 ──────────────────────────────
async def _sse_error(msg: str):
    yield f"data: [ERROR] {msg}\n\n"
    yield "data: [DONE]\n\n"
