from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database.connection import get_db
from schemas.schemas import UserCreate, UserResponse, UserLogin, Token, TokenRefreshRequest, TokenRefreshResponse
from services.auth_service import AuthService
from api.deps import get_current_user
from models.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """
    Registers a new user account.
    """
    return AuthService.register(db, user_in)

@router.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Authenticates email & password, returning access and refresh tokens.
    """
    return AuthService.login(db, credentials)

@router.post("/refresh", response_model=TokenRefreshResponse)
def refresh(refresh_req: TokenRefreshRequest, db: Session = Depends(get_db)):
    """
    Refreshes an access token using a valid refresh token.
    """
    return AuthService.refresh(db, refresh_req.refresh_token)

@router.get("/profile", response_model=UserResponse)
def profile(current_user: User = Depends(get_current_user)):
    """
    Retrieves the currently logged-in user's profile details.
    """
    return current_user
