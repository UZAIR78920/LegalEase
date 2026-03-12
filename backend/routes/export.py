"""
Export routes: convert AI-generated text to PDF, DOCX, or TXT.
File generation is fully handled in Python – AI generates text ONLY.
"""

import tempfile
import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from models.document_models import ExportRequest
from document_generation.pdf_generator import generate_pdf
from document_generation.docx_generator import generate_docx
from document_generation.txt_generator import generate_txt

router = APIRouter()


# ── POST /export/pdf ───────────────────────────────────────────────────────────
@router.post("/export/pdf")
async def export_pdf(payload: ExportRequest):
    """Convert AI-generated text content to a downloadable PDF file."""
    try:
        tmp_path = generate_pdf(payload.content, payload.document_title)
        return FileResponse(
            path=tmp_path,
            media_type="application/pdf",
            filename=f"{_safe_filename(payload.document_title)}.pdf",
            background=None,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")


# ── POST /export/docx ──────────────────────────────────────────────────────────
@router.post("/export/docx")
async def export_docx(payload: ExportRequest):
    """Convert AI-generated text content to a downloadable DOCX file."""
    try:
        tmp_path = generate_docx(payload.content, payload.document_title)
        return FileResponse(
            path=tmp_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename=f"{_safe_filename(payload.document_title)}.docx",
            background=None,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DOCX generation failed: {str(e)}")


# ── POST /export/txt ───────────────────────────────────────────────────────────
@router.post("/export/txt")
async def export_txt(payload: ExportRequest):
    """Convert AI-generated text content to a downloadable TXT file."""
    try:
        tmp_path = generate_txt(payload.content, payload.document_title)
        return FileResponse(
            path=tmp_path,
            media_type="text/plain",
            filename=f"{_safe_filename(payload.document_title)}.txt",
            background=None,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TXT export failed: {str(e)}")


# ── Helper ─────────────────────────────────────────────────────────────────────
def _safe_filename(name: str) -> str:
    """Sanitize filename by removing special characters."""
    safe = "".join(c if c.isalnum() or c in (" ", "-", "_") else "_" for c in name)
    return safe.strip().replace(" ", "_")
