import uuid
from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    full_name: str

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="Password must be at least 6 characters long")
    role: Optional[str] = "user"

class UserResponse(UserBase):
    id: uuid.UUID
    role: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Authentication Schemas
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str

class TokenRefreshRequest(BaseModel):
    refresh_token: str

class TokenRefreshResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

# Vendor Schemas
class VendorBase(BaseModel):
    name: str
    category: Optional[str] = None

class VendorCreate(VendorBase):
    pass

class VendorResponse(VendorBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime

    class Config:
        from_attributes = True

# Invoice Item Schemas
class InvoiceItemBase(BaseModel):
    description: str
    quantity: int = 1
    unit_price: float
    total_price: float

class InvoiceItemCreate(InvoiceItemBase):
    pass

class InvoiceItemResponse(InvoiceItemBase):
    id: uuid.UUID
    invoice_id: uuid.UUID

    class Config:
        from_attributes = True

# Invoice Schemas
class InvoiceBase(BaseModel):
    invoice_number: str
    invoice_date: date
    due_date: Optional[date] = None
    currency: str = "INR"
    gstin: Optional[str] = None
    tax_amount: float = 0.0
    grand_total: float
    payment_status: str = "unpaid"

class InvoiceCreate(InvoiceBase):
    vendor_name: str
    items: List[InvoiceItemCreate] = Field(default_factory=list)

class DuplicateInvoiceCheckRequest(BaseModel):
    invoice_number: str
    vendor_name: Optional[str] = None
    grand_total: Optional[float] = None

class InvoiceResponse(InvoiceBase):
    id: uuid.UUID
    user_id: uuid.UUID
    vendor_id: Optional[uuid.UUID] = None
    vendor: Optional[VendorResponse] = None
    file_path: str
    items: List[InvoiceItemResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class DuplicateInvoiceCheckResponse(BaseModel):
    is_duplicate: bool
    duplicate_invoice: Optional[InvoiceResponse] = None
    similarity_score: float = 0.0
    reason: Optional[str] = None

# Receipt Schemas
class ReceiptBase(BaseModel):
    merchant_name: str
    date: date
    amount: float
    category: str = "Miscellaneous"
    payment_method: str = "cash"
    tax_amount: float = 0.0

class ReceiptCreate(ReceiptBase):
    pass

class ReceiptResponse(ReceiptBase):
    id: uuid.UUID
    user_id: uuid.UUID
    file_path: str
    created_at: datetime

    class Config:
        from_attributes = True

# Transaction Schemas
class TransactionBase(BaseModel):
    transaction_date: date
    description: str
    debit: float = 0.0
    credit: float = 0.0
    balance: float = 0.0
    merchant_name: Optional[str] = None
    category: str = "Miscellaneous"

class TransactionCreate(TransactionBase):
    pass

class TransactionResponse(TransactionBase):
    id: uuid.UUID
    user_id: uuid.UUID
    bank_statement_id: Optional[uuid.UUID] = None
    category_confidence: Optional[float] = None
    source: str = "manual"
    created_at: datetime

    class Config:
        from_attributes = True

# Expense Categorization Schemas
class ExpenseCategorizationRequest(BaseModel):
    description: str = Field(..., min_length=1)
    amount: Optional[float] = None
    merchant_name: Optional[str] = None

class ExpenseCategorizationResponse(BaseModel):
    category: str
    confidence: float
    reasoning: str

# Bank Statement Schemas
class BankStatementBase(BaseModel):
    bank_name: str = "Unknown Bank"
    statement_period_start: Optional[date] = None
    statement_period_end: Optional[date] = None

class BankStatementResponse(BankStatementBase):
    id: uuid.UUID
    user_id: uuid.UUID
    file_path: str
    total_transactions: int = 0
    total_debit: float = 0.0
    total_credit: float = 0.0
    created_at: datetime
    transactions: List[TransactionResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True

class BankStatementListResponse(BankStatementBase):
    """Lightweight response without nested transactions for list endpoints."""
    id: uuid.UUID
    user_id: uuid.UUID
    file_path: str
    total_transactions: int = 0
    total_debit: float = 0.0
    total_credit: float = 0.0
    created_at: datetime

    class Config:
        from_attributes = True

class BankStatementUploadResponse(BaseModel):
    message: str
    statement: BankStatementResponse
