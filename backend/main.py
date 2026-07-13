import uvicorn
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from core.config import settings
from utils.logger import logger

from api import (
    auth, invoices, receipts, bank_statements, expense_categorization,
    analytics, financial_health, reports, financial_ai,   pdf_reports,    
)

# -----------------------------------------------------------------------------
# FastAPI Application
# -----------------------------------------------------------------------------
app = FastAPI(
    title="FinanceFlow AI Backend",
    description="Production-grade backend for AI-Powered Procurement & Personal Finance Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# -----------------------------------------------------------------------------
# CORS Middleware
# -----------------------------------------------------------------------------
# Vite's default dev server runs on 5173; 3000 is a common alternate. Add your
# deployed frontend origin here too before shipping to production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------------------------------------------------
# Global Exception Handler
# -----------------------------------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        f"Unhandled Exception [{request.method}] {request.url}: {exc}",
        exc_info=True,
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "detail": "Internal Server Error"
        },
    )


# -----------------------------------------------------------------------------
# Register Routers
# -----------------------------------------------------------------------------
app.include_router(auth.router)
app.include_router(invoices.router)
app.include_router(receipts.router)
app.include_router(bank_statements.router)
app.include_router(expense_categorization.router)
app.include_router(analytics.router)
app.include_router(financial_health.router)
app.include_router(reports.router)
app.include_router(financial_ai.router) 
app.include_router(pdf_reports.router)  
# -----------------------------------------------------------------------------
# Root Endpoint
# -----------------------------------------------------------------------------
@app.get("/", tags=["General"])
async def root():
    return {
        "application": "FinanceFlow AI Backend",
        "version": "1.0.0",
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "documentation": "/docs",
        "redoc": "/redoc",
    }


# -----------------------------------------------------------------------------
# Health Check
# -----------------------------------------------------------------------------
@app.get("/health", tags=["General"])
async def health():
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
    }


# -----------------------------------------------------------------------------
# Startup Event
# -----------------------------------------------------------------------------
@app.on_event("startup")
async def startup_event():
    logger.info("FinanceFlow AI Backend started successfully.")


# -----------------------------------------------------------------------------
# Shutdown Event
# -----------------------------------------------------------------------------
@app.on_event("shutdown")
async def shutdown_event():
    logger.info("FinanceFlow AI Backend stopped.")


# -----------------------------------------------------------------------------
# Run Server
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )