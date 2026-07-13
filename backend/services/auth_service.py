from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.models import User
from schemas.schemas import UserCreate, UserLogin, Token, TokenRefreshResponse
from repositories.user_repository import UserRepository
from auth.utils import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)


class AuthService:
    @staticmethod
    def register(db: Session, user_in: UserCreate) -> User:
        existing_user = UserRepository.get_by_email(db, user_in.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A user with this email already exists.",
            )

        hashed_password = get_password_hash(user_in.password)
        return UserRepository.create(db, user_in, hashed_password)

    @staticmethod
    def login(db: Session, credentials: UserLogin) -> Token:
        user = UserRepository.get_by_email(db, credentials.email)

        if not user or not verify_password(
            credentials.password,
            user.hashed_password,
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role,
        }

        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(
            {"sub": str(user.id)}
        )

        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            role=user.role,
        )

    @staticmethod
    def refresh(db: Session, refresh_token: str) -> TokenRefreshResponse:
        payload = decode_token(refresh_token)

        if not payload or payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token",
            )

        import uuid

        user = UserRepository.get_by_id(
            db,
            uuid.UUID(payload["sub"]),
        )

        if not user:
            raise HTTPException(
                status_code=401,
                detail="User not found",
            )

        token_data = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role,
        }

        return TokenRefreshResponse(
            access_token=create_access_token(token_data)
        )