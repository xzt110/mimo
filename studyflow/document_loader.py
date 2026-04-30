from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import BinaryIO

from docx import Document
from pypdf import PdfReader

from .utils import clean_text


@dataclass
class LoadedDocument:
    filename: str
    text: str


def load_pdf(file: BinaryIO) -> str:
    reader = PdfReader(file)
    pages = []
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append(f"[第 {index} 页]\n{text}")
    return clean_text("\n\n".join(pages))


def load_docx(file: BinaryIO) -> str:
    doc = Document(file)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    table_text = []
    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            if any(cells):
                table_text.append(" | ".join(cells))
    return clean_text("\n".join(paragraphs + table_text))


def load_text(file: BinaryIO) -> str:
    raw = file.read()
    if isinstance(raw, str):
        return clean_text(raw)
    for encoding in ("utf-8", "utf-8-sig", "gb18030", "latin-1"):
        try:
            return clean_text(raw.decode(encoding))
        except UnicodeDecodeError:
            continue
    return clean_text(raw.decode("utf-8", errors="ignore"))


def load_uploaded_file(filename: str, file: BinaryIO) -> LoadedDocument:
    suffix = Path(filename).suffix.lower()

    if hasattr(file, "getvalue"):
        data = BytesIO(file.getvalue())
    else:
        data = file

    if suffix == ".pdf":
        text = load_pdf(data)
    elif suffix == ".docx":
        text = load_docx(data)
    elif suffix in {".txt", ".md", ".markdown"}:
        text = load_text(data)
    else:
        raise ValueError(f"暂不支持的文件类型：{suffix or '未知'}")

    return LoadedDocument(filename=filename, text=text)
