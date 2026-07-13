from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from core.config import settings
from utils.logger import logger
from models.base import Base
# Import all models to ensure they are registered with Base.metadata before create_all
from models.models import User, Vendor, Invoice, InvoiceItem, Receipt, Transaction, Budget, Report, Chat, Notification, AuditLog, BankStatement

engine = None
SessionLocal = None

def init_db():
    global engine, SessionLocal
    # Try connecting to PostgreSQL first
    try:
        engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
        # Test connection briefly
        with engine.connect() as conn:
            logger.info("Connected successfully to PostgreSQL database.")
    except Exception as e:
        logger.warning(
            f"PostgreSQL connection failed ({e}). Falling back to SQLite database at {settings.DATABASE_SQLITE_URL}."
        )
        engine = create_engine(
            settings.DATABASE_SQLITE_URL,
            connect_args={"check_same_thread": False} if settings.DATABASE_SQLITE_URL.startswith("sqlite") else {}
        )
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # Automatically verify and create tables
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialized successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize database tables: {e}")

# Initialize database components
init_db()

def get_db():
    if SessionLocal is None:
        init_db()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
