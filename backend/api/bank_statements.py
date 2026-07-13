from fastapi import APIRouter, Depends, UploadFile, File, status, HTTPException
from sqlalchemy.orm import Session
from database.connection import get_db
from schemas.schemas import (
    BankStatementResponse,
    BankStatementListResponse,
    BankStatementUploadResponse,
    TransactionResponse,
)
from services.bank_statement_service import BankStatementService
from services.storage_service import get_storage_service, StorageService
from services.ocr_service import get_ocr_service, OCRService
from services.ai_service import get_ai_service, AIService
from api.deps import get_current_user
from models.models import User
import uuid

router = APIRouter(prefix="/bank-statements", tags=["Bank Statements"])


@router.post("/upload", response_model=BankStatementUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_bank_statement(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    storage: StorageService = Depends(get_storage_service),
    ocr: OCRService = Depends(get_ocr_service),
    ai: AIService = Depends(get_ai_service),
):
    """
    Upload a bank statement file (CSV or PDF).
    Parses transactions, auto-categorizes them, and stores normalized records.
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required.",
        )

    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ("csv", "pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Please upload a CSV or PDF bank statement.",
        )

    contents = await file.read()

    statement = BankStatementService.process_statement_upload(
        db=db,
        user_id=current_user.id,
        filename=file.filename,
        file_content=contents,
        storage_service=storage,
        ocr_service=ocr,
        ai_service=ai,
    )

    return BankStatementUploadResponse(
        message=f"Successfully processed {statement.total_transactions} transactions from '{statement.bank_name}'.",
        statement=BankStatementResponse.model_validate(statement),
    )


@router.get("", response_model=list[BankStatementListResponse])
def list_bank_statements(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List all bank statements uploaded by the authenticated user.
    Returns lightweight summaries without nested transactions.
    """
    return BankStatementService.get_statements(db, current_user.id)


@router.get("/{statement_id}", response_model=BankStatementResponse)
def get_bank_statement(
    statement_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Retrieve a specific bank statement with all its parsed transactions.
    """
    return BankStatementService.get_statement(db, statement_id, current_user.id)


@router.get("/{statement_id}/transactions", response_model=list[TransactionResponse])
def get_statement_transactions(
    statement_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Retrieve all transactions belonging to a specific bank statement.
    """
    return BankStatementService.get_statement_transactions(db, statement_id, current_user.id)


@router.delete("/{statement_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_bank_statement(
    statement_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    storage: StorageService = Depends(get_storage_service),
):
    """
    Delete a bank statement and all its associated transactions.
    Also removes the uploaded file from storage.
    """
    BankStatementService.delete_statement(db, statement_id, current_user.id, storage)
    return None
