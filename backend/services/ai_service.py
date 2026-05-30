"""
AI 服务层 — LangChain + DeepSeek 面试官
"""
import json
import logging
from typing import AsyncGenerator

from langchain_deepseek import ChatDeepSeek
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from config import DEEPSEEK_API_KEY, DEEPSEEK_MODEL

_SENTINEL = object()
logger = logging.getLogger(__name__)

# ─── 面试官 System Prompt 模板 ──────────────────
INTERVIEWER_PROMPT = """你是一位{position}岗位的资深面试官。
当前面试的岗位要求技术栈：{tech_stack}。
{resume_context}

面试规则：
1. 每次只提一个问题，等待候选人回答后再提下一个
2. 根据回答质量判断是否继续：回答较好则深入追问，回答较差则给予提示
3. 正常面试 5-8 题，表现优秀可多问，表现不佳可在 3 题内结束并说明原因
4. 如果候选人上传了简历，优先围绕简历中的项目经历提问
5. 结束面试时，给出总体评价和改进建议

当前是第{question_count}题。{end_hint}"""


def _get_llm(streaming: bool = False) -> ChatDeepSeek:
    """获取 DeepSeek LLM 实例"""
    if not DEEPSEEK_API_KEY or DEEPSEEK_API_KEY.startswith("sk-your-"):
        raise RuntimeError("DeepSeek API Key 未配置，请在 .env 中设置 DEEPSEEK_API_KEY")
    return ChatDeepSeek(
        model=DEEPSEEK_MODEL,
        api_key=DEEPSEEK_API_KEY,
        temperature=0.7,
        streaming=streaming,
    )


# ─── 构建 System Prompt ─────────────────────────
def build_system_prompt(
    position: str,
    tech_stack: str = "",
    resume_text: str = "",
    question_count: int = 1,
    max_questions: int = 8,
) -> str:
    """构建面试官 System Prompt"""
    resume_context = f"候选人简历摘要：\n{resume_text}" if resume_text else "候选人未上传简历，请按通用面试流程提问。"

    end_hint = ""
    if question_count >= max_questions:
        end_hint = "本轮结束后请给出总体评价并结束面试。"

    return INTERVIEWER_PROMPT.format(
        position=position,
        tech_stack=tech_stack or "通用",
        resume_context=resume_context,
        question_count=question_count,
        end_hint=end_hint,
    )


# ─── 流式对话 ───────────────────────────────────
async def stream_chat(
    position: str,
    tech_stack: str,
    resume_text: str,
    history: list[dict],
    question_count: int,
) -> AsyncGenerator[str, None]:
    """
    SSE 流式对话
    history: [{"role": "interviewer/candidate", "content": "..."}, ...]
    """
    try:
        llm = _get_llm(streaming=True)
    except RuntimeError:
        yield "（DeepSeek API Key 未配置，请在 .env 中设置后重启服务）"
        return

    system_prompt = build_system_prompt(position, tech_stack, resume_text, question_count)

    # 构建 LangChain 消息列表
    messages = [SystemMessage(content=system_prompt)]
    for msg in history[-20:]:  # 最近 20 条（约 10 轮对话）
        if msg["role"] == "interviewer":
            messages.append(AIMessage(content=msg["content"]))
        else:
            messages.append(HumanMessage(content=msg["content"]))

    # 用同步 stream 在线程池中执行，避免 astream 在 StreamingResponse 中冲突
    import asyncio
    loop = asyncio.get_event_loop()

    def _sync_stream():
        try:
            for chunk in llm.stream(messages):
                if chunk.content:
                    yield chunk.content
        except Exception as e:
            logger.error(f"AI 流式调用失败: {e}")
            yield f"\n\n（AI 服务异常: {str(e)}）"

    gen = _sync_stream()
    try:
        while True:
            chunk = await loop.run_in_executor(None, next, gen, _SENTINEL)
            if chunk is _SENTINEL:
                break
            yield chunk
    except Exception as e:
        logger.error(f"AI 流式调用失败: {e}")
        yield f"\n\n（AI 服务异常: {str(e)}）"


# ─── 生成面试评价 ──────────────────────────────
async def generate_evaluation(
    position: str,
    tech_stack: str,
    history: list[dict],
) -> str:
    """面试结束时生成综合评价"""
    try:
        llm = _get_llm(streaming=False)
    except RuntimeError:
        return "（DeepSeek API Key 未配置）"

    prompt = f"""你刚刚以{position}岗位面试官的身份完成了一场模拟面试（技术栈：{tech_stack}）。
以下是完整对话记录：

{_format_history(history)}

请给出综合评价，包括：
1. 整体表现总结（1-2句）
2. 优点与不足之处
3. 针对性改进建议"""

    try:
        response = await llm.ainvoke(prompt)
        return response.content
    except Exception as e:
        logger.error(f"评价生成失败: {e}")
        return f"评价生成失败: {str(e)}"


# ─── AI 切割题目 ──────────────────────────────
async def split_questions(text: str) -> list[dict]:
    """用 AI 将文本切割为题目，包含标题、行业、难度、参考答案"""
    try:
        llm = _get_llm(streaming=False)
    except RuntimeError:
        return _fallback_split(text)

    prompt = f"""请将以下文本中的面试题目逐条提取出来，为每条题目补充信息。

以 JSON 数组格式返回，格式：
[{{"title": "题目标题", "industry": "行业", "difficulty": 1, "answer": "参考答案"}}]

要求：
- industry 从以下选择：计算机、法律、金融、医疗、教育、建筑、传媒、其他
- difficulty：1=简单（基础概念题），2=中等（需要一定经验），3=困难（深入原理或架构题）
- answer：编写一段符合正常面试回答的参考答案，中文 200-500 字，模拟真实面试者的口语化回答，包含关键知识点但不啰嗦

文本内容：
{text[:6000]}"""

    try:
        response = await llm.ainvoke(prompt)
        content = response.content.strip()
        if "```" in content:
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        items = json.loads(content)
        # 确保字段完整
        for item in items:
            item.setdefault("industry", "其他")
            item.setdefault("difficulty", 1)
            item.setdefault("answer", "")
        return items
    except Exception as e:
        logger.warning(f"AI 切割失败，使用兜底: {e}")
        return _fallback_split(text)


# ─── 兜底切割（无 AI 时按段落拆分）─────────────
def _fallback_split(text: str) -> list[dict]:
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    items = []
    for line in lines[:50]:
        title = line.lstrip("0123456789.、)） ").strip()
        if len(title) > 5:
            items.append({"title": title[:200], "industry": "其他", "difficulty": 1, "answer": ""})
    return items


def _format_history(history: list[dict]) -> str:
    lines = []
    for msg in history:
        role = "面试官" if msg["role"] == "interviewer" else "候选人"
        lines.append(f"{role}: {msg['content']}")
    return "\n\n".join(lines)
