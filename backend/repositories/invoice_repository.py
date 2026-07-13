import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from models.models import Invoice, InvoiceItem, Vendor
from datetime import date

class InvoiceRepository:
    @staticmethod
    def get_by_id(db: Session, invoice_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Invoice]:
        return db.query(Invoice).filter(Invoice.id == invoice_id, Invoice.user_id == user_id).first()

    @staticmethod
    def get_all_by_user(db: Session, user_id: uuid.UUID) -> List[Invoice]:
        return db.query(Invoice).filter(Invoice.user_id == user_id).order_by(Invoice.invoice_date.desc()).all()

    @staticmethod
    def get_vendor_by_name(db: Session, user_id: uuid.UUID, name: str) -> Optional[Vendor]:
        # Case insensitive vendor search
        return db.query(Vendor).filter(
            Vendor.user_id == user_id, 
            Vendor.name.ilike(name.strip())
        ).first()

    @staticmethod
    def create_vendor(db: Session, user_id: uuid.UUID, name: str, category: Optional[str] = None) -> Vendor:
        db_vendor = Vendor(
            user_id=user_id,
            name=name.strip(),
            category=category
        )
        db.add(db_vendor)
        db.commit()
        db.refresh(db_vendor)
        return db_vendor

    @staticmethod
    def check_duplicate(
        db: Session, 
        user_id: uuid.UUID, 
        invoice_number: str, 
        vendor_id: Optional[uuid.UUID], 
        grand_total: float
    ) -> Optional[Invoice]:
        """
        Check for duplicates based on invoice number and vendor ID, or invoice number and grand total.
        """
        query = db.query(Invoice).filter(
            Invoice.user_id == user_id,
            Invoice.invoice_number.ilike(invoice_number.strip())
        )
        
        if vendor_id:
            # check exact vendor match
            dup = query.filter(Invoice.vendor_id == vendor_id).first()
            if dup:
                return dup
                
        # Fallback check on same number and grand total
        return query.filter(Invoice.grand_total == grand_total).first()

    @staticmethod
    def create_invoice(
        db: Session, 
        user_id: uuid.UUID, 
        vendor_id: Optional[uuid.UUID],
        invoice_data: dict, 
        file_path: str
    ) -> Invoice:
        # Create Invoice
        db_invoice = Invoice(
            user_id=user_id,
            vendor_id=vendor_id,
            invoice_number=invoice_data["invoice_number"],
            invoice_date=invoice_data["invoice_date"],
            due_date=invoice_data.get("due_date"),
            currency=invoice_data.get("currency", "INR"),
            gstin=invoice_data.get("gstin"),
            tax_amount=invoice_data.get("tax_amount", 0.0),
            grand_total=invoice_data["grand_total"],
            payment_status=invoice_data.get("payment_status", "unpaid"),
            file_path=file_path
        )
        db.add(db_invoice)
        db.flush()  # Get ID without committing yet
        
        # Create items
        for item in invoice_data.get("items", []):
            db_item = InvoiceItem(
                invoice_id=db_invoice.id,
                description=item["description"],
                quantity=item.get("quantity", 1),
                unit_price=item["unit_price"],
                total_price=item["total_price"]
            )
            db.add(db_item)
            
        db.commit()
        db.refresh(db_invoice)
        return db_invoice

    @staticmethod
    def update_invoice(db: Session, db_invoice: Invoice, update_data: dict) -> Invoice:
        # Simple scalar updates
        for key, value in update_data.items():
            if hasattr(db_invoice, key) and key != "items":
                setattr(db_invoice, key, value)
        db.commit()
        db.refresh(db_invoice)
        return db_invoice

    @staticmethod
    def delete(db: Session, invoice_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        db_invoice = db.query(Invoice).filter(Invoice.id == invoice_id, Invoice.user_id == user_id).first()
        if not db_invoice:
            return False
        db.delete(db_invoice)
        db.commit()
        return True
