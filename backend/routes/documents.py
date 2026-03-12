"""
API routes for document generation and preview.
"""

from fastapi import APIRouter, HTTPException, Request
from models.document_models import GenericDocumentRequest, PreviewRequest, DOCUMENT_TYPE_METADATA
from ai.gemini_service import generate_document_text

router = APIRouter()


# ── GET /document-types ────────────────────────────────────────────────────────
@router.get("/document-types")
async def get_document_types():
    """Return all supported document types with their field metadata."""
    return {
        "document_types": [
            {
                "id":          key,
                "label":       meta["label"],
                "description": meta["description"],
                "fields":      meta["fields"],
            }
            for key, meta in DOCUMENT_TYPE_METADATA.items()
        ]
    }


# ── POST /generate-document ────────────────────────────────────────────────────
@router.post("/generate-document")
async def generate_document(payload: GenericDocumentRequest):
    """
    Accept structured form data, call Gemini-2.5-flash, return generated text.
    AI outputs TEXT ONLY. File creation is handled by /export/* endpoints.
    """
    try:
        result = await generate_document_text(
            document_type=payload.document_type,
            form_data=payload.form_data,
        )
        return {"success": True, "data": result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Document generation failed: {str(e)}")


# ── POST /preview-document ─────────────────────────────────────────────────────
@router.post("/preview-document")
async def preview_document(payload: PreviewRequest):
    """Return structured preview of generated/edited text."""
    try:
        lines = payload.content.strip().split("\n")
        formatted_sections = []
        for line in lines:
            stripped = line.strip()
            if not stripped:
                formatted_sections.append({"type": "blank", "text": ""})
            elif stripped[0].isdigit() or stripped.isupper():
                formatted_sections.append({"type": "heading", "text": stripped})
            else:
                formatted_sections.append({"type": "body",    "text": stripped})

        return {
            "success": True,
            "data": {
                "document_title": payload.document_title,
                "content":        payload.content,
                "sections":       formatted_sections,
                "word_count":     len(payload.content.split()),
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Preview failed: {str(e)}")
