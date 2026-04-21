from fastapi import APIRouter, Depends, HTTPException, Response, Request, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import uuid4

from app.infrastructure.persistence.database import get_db
from app.infrastructure.persistence.repositories.user_repo import SQLAlchemyUserRepository
from app.infrastructure.persistence.repositories.portfolio_repo import SQLAlchemyPortfolioRepository
from app.infrastructure.auth.password import hash_password, verify_password
from app.infrastructure.auth.jwt import create_access_token, create_refresh_token, decode_token, deny_token
from app.infrastructure.auth.dependencies import get_current_user
from app.domain.models import User, Portfolio
from app.config import settings

router = APIRouter()


class RegisterRequest(BaseModel):
    email: EmailStr
    username: str
    password: str
    display_name: str = ""


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


@router.post("/register", status_code=201)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    repo = SQLAlchemyUserRepository(db)
    if await repo.get_by_email(req.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    if await repo.get_by_username(req.username):
        raise HTTPException(status_code=400, detail="Username already taken")

    user = User(
        id=uuid4(), email=req.email, username=req.username,
        hashed_password=hash_password(req.password),
        display_name=req.display_name or req.username,
    )
    user = await repo.create(user)

    # Create default portfolio
    portfolio_repo = SQLAlchemyPortfolioRepository(db)
    portfolio = Portfolio(user_id=user.id, cash_balance=settings.starting_balance, initial_balance=settings.starting_balance)
    await portfolio_repo.create(portfolio)

    access = create_access_token(str(user.id), user.email)
    refresh = create_refresh_token(str(user.id))

    return {
        "user_id": str(user.id), "username": user.username, "email": user.email,
        "access_token": access, "refresh_token": refresh,
    }


@router.post("/login")
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    repo = SQLAlchemyUserRepository(db)
    user = await repo.get_by_email(req.email)
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access = create_access_token(str(user.id), user.email)
    refresh = create_refresh_token(str(user.id))

    return {
        "user_id": str(user.id), "username": user.username,
        "email": user.email, "level": user.level,
        "level_name": user.level_name, "xp": user.xp,
        "access_token": access, "refresh_token": refresh,
    }


@router.post("/refresh")
async def refresh(req: RefreshRequest, db: AsyncSession = Depends(get_db)):
    payload = decode_token(req.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    repo = SQLAlchemyUserRepository(db)
    user = await repo.get_by_id(payload["sub"])
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    # Rotate tokens
    await deny_token(req.refresh_token)
    access = create_access_token(str(user.id), user.email)
    refresh_new = create_refresh_token(str(user.id))

    return {"access_token": access, "refresh_token": refresh_new}


@router.post("/logout")
async def logout(request: Request):
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        await deny_token(auth_header[7:])
    return {"message": "Logged out"}
