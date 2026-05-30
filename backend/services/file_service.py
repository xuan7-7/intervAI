"""
文件解析服务 — 提取 PDF / Word / Markdown / 纯文本内容
"""
import io
import logging

logger = logging.getLogger(__name__)


async def parse_and_split(content: bytes, filename: str) -> list[dict]:
    """
    解析文件并切分为题目列表
    返回: [{"title": "...", "industry": "...", "answer": ""}, ...]
    """
    text = extract_text(content, filename)
    if not text.strip():
        return []

    from services.ai_service import split_questions
    return await split_questions(text)


def extract_text(content: bytes, filename: str) -> str:
    """根据文件扩展名选择合适的解析器提取纯文本"""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if ext == "pdf":
        return _extract_pdf(content)
    elif ext in ("doc", "docx"):
        return _extract_docx(content)
    elif ext in ("md", "txt"):
        return _extract_text(content)
    else:
        raise ValueError(f"不支持的文件格式: .{ext}")


def _extract_pdf(content: bytes) -> str:
    """PDF 文字提取"""
    import fitz  # PyMuPDF
    doc = fitz.open(stream=content, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text


def _extract_docx(content: bytes) -> str:
    """Word 文字提取"""
    from docx import Document
    doc = Document(io.BytesIO(content))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)


def _extract_text(content: bytes) -> str:
    """纯文本 / Markdown 提取"""
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError:
        return content.decode("gbk", errors="ignore")
