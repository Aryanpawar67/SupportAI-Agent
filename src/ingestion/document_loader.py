from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from pypdf import PdfReader


def load_text_file(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def load_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n\n".join(pages)


def load_file(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()
    if ext in {".md", ".markdown", ".txt", ".csv"}:
        return load_text_file(file_path)
    if ext == ".pdf":
        return load_pdf(file_path)
    # Default to reading as text
    return load_text_file(file_path)


def discover_files(root_dir: str) -> list[str]:
    supported_exts = {".md", ".markdown", ".txt", ".csv", ".pdf"}
    files: list[str] = []
    for dirpath, _, filenames in os.walk(root_dir):
        for name in filenames:
            if Path(name).suffix.lower() in supported_exts:
                files.append(str(Path(dirpath) / name))
    return files


