"""
LegalEase – AI Legal Document Generator
FastAPI Backend Entry Point
"""

import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

# ── Load .env first ────────────────────────────────────────────────────────────
load_dotenv()

# ── Optional rate limiting (graceful fallback if incompatible) ─────────────────
try:
    from slowapi import Limiter, _rate_limit_exceeded_handler
    from slowapi.util import get_remote_address
    from slowapi.errors import RateLimitExceeded
    _limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])
    _has_slowapi = True
except Exception:
    _has_slowapi = False
    _limiter = None

# ── Import routers ─────────────────────────────────────────────────────────────
from routes.documents import router as documents_router
from routes.export import router as export_router

# ── FastAPI application ────────────────────────────────────────────────────────
app = FastAPI(
    title="LegalEase API",
    description="AI-powered Indian Legal Document Generator using Gemini-2.5-flash",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# Attach rate limiter if available
if _has_slowapi and _limiter:
    app.state.limiter = _limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── CORS middleware ────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Restrict in production
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# ── Include routers ────────────────────────────────────────────────────────────
app.include_router(documents_router, prefix="/api", tags=["Documents"])
app.include_router(export_router,    prefix="/api", tags=["Export"])


# ── Health endpoints ───────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "service": "LegalEase API", "version": "1.0.0"}


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}


# ── Global exception handler ───────────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"},
    )


# ── Dev runner ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
