from fastapi import APIRouter, Depends, UploadFile, File, status, HTTPException
from sqlalchemy.orm import Session
from database.connection import get_db
from schemas.schemas import ReceiptResponse
from services.receipt_service import ReceiptService
from services.storage_service import get_storage_service, StorageService
from services.ocr_service import get_ocr_service, OCRService
from services.ai_service import get_ai_service, AIService
from api.deps import get_current_user
from models.models import User
from utils.file_helpers import is_allowed_file
import uuid

router = APIRouter(prefix="/receipts", tags=["Receipts"])

@router.post("/upload", response_model=ReceiptResponse, status_code=status.HTTP_201_CREATED)
async def upload_receipt(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    storage: StorageService = Depends(get_storage_service),
    ocr: OCRService = Depends(get_ocr_service),
    ai: AIService = Depends(get_ai_service),
):
    """
    Uploads a receipt image/PDF, runs OCR, extracts structured data using AI, and saves it.
    """
    if not is_allowed_file(file.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File extension not allowed. Supported formats: PDF, PNG, JPG, JPEG, CSV."
        )
        
    contents = await file.read()
    return ReceiptService.process_receipt_upload(
        db=db,
        user_id=current_user.id,
        filename=file.filename,
        file_content=contents,
        storage_service=storage,
        ocr_service=ocr,
        ai_service=ai
    )

@router.get("", response_model=list[ReceiptResponse])
def list_receipts(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Retrieves all receipts associated with the authenticated user.
    """
    return ReceiptService.get_receipts(db, current_user.id)

@router.get("/{id}", response_model=ReceiptResponse)
def get_receipt(id: uuid.UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Retrieves a single receipt by its ID.
    """
    return ReceiptService.get_receipt(db, id, current_user.id)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_receipt(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    storage: StorageService = Depends(get_storage_service)
):
    """
    Deletes a receipt and removes its associated file from local storage.
    """
    ReceiptService.delete_receipt(db, id, current_user.id, storage)
    return None
