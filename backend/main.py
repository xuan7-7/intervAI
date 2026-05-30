"""
IntervAI — FastAPI 应用入口
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db


# ─── 应用生命周期 ───────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时自动建表"""
    init_db()
    yield


# ─── 创建应用 ───────────────────────────────────────────
app = FastAPI(
    title="IntervAI API",
    description="AI 面试辅助平台后端服务",
    version="0.1.0",
    lifespan=lifespan,
)

# ─── CORS 中间件 ────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── 根路径健康检查 ─────────────────────────────────────
@app.get("/")
def root():
    return {"status": "ok", "service": "IntervAI"}


# ─── 路由注册 ───────────────────────────────────────────
from routers import questions, interviews, reports
app.include_router(questions.router)
app.include_router(interviews.router)
app.include_router(reports.router)
