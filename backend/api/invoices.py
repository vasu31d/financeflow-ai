from fastapi import APIRouter, Depends, UploadFile, File, status, HTTPException
from sqlalchemy.orm import Session
from database.connection import get_db
from schemas.schemas import DuplicateInvoiceCheckRequest, DuplicateInvoiceCheckResponse, InvoiceResponse
from services.invoice_service import InvoiceService
from services.storage_service import get_storage_service, StorageService
from services.ocr_service import get_ocr_service, OCRService
from services.ai_service import get_ai_service, AIService
from api.deps import get_current_user
from models.models import User
from utils.file_helpers import is_allowed_file
import uuid

router = APIRouter(prefix="/invoices", tags=["Invoices"])

@router.post("/upload", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
async def upload_invoice(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    storage: StorageService = Depends(get_storage_service),
    ocr: OCRService = Depends(get_ocr_service),
    ai: AIService = Depends(get_ai_service),
):
    """
    Uploads an invoice file, runs OCR, extracts structured data using AI, and saves it.
    """
    if not is_allowed_file(file.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File extension not allowed. Supported formats: PDF, PNG, JPG, JPEG, CSV."
        )
        
    contents = await file.read()
    return InvoiceService.process_invoice_upload(
        db=db,
        user_id=current_user.id,
        filename=file.filename,
        file_content=contents,
        storage_service=storage,
        ocr_service=ocr,
        ai_service=ai
    )

@router.post("/check-duplicate", response_model=DuplicateInvoiceCheckResponse)
def check_duplicate_invoice(
    payload: DuplicateInvoiceCheckRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Checks whether a proposed invoice appears to be a duplicate of an existing invoice.
    """
    duplicate_invoice, similarity_score = InvoiceService.detect_duplicate_invoice(
        db=db,
        user_id=current_user.id,
        invoice_number=payload.invoice_number,
        vendor_name=payload.vendor_name,
        grand_total=payload.grand_total,
    )
    return DuplicateInvoiceCheckResponse(
        is_duplicate=duplicate_invoice is not None,
        duplicate_invoice=duplicate_invoice,
        similarity_score=similarity_score,
        reason="Similar invoice already exists" if duplicate_invoice else "No close match found",
    )

@router.get("", response_model=list[InvoiceResponse])
def list_invoices(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Retrieves all invoices associated with the authenticated user.
    """
    return InvoiceService.get_invoices(db, current_user.id)

@router.get("/{id}", response_model=InvoiceResponse)
def get_invoice(id: uuid.UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Retrieves a single invoice by its ID.
    """
    return InvoiceService.get_invoice(db, id, current_user.id)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_invoice(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    storage: StorageService = Depends(get_storage_service)
):
    """
    Deletes an invoice and removes its associated file from local storage.
    """
    InvoiceService.delete_invoice(db, id, current_user.id, storage)
    return None
