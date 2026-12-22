
import logging

from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi.security import OAuth2PasswordRequestForm

from app.schemas.users import (
    UserCreate,
    UserResponse,
    UserLogin,
    LoginResponse
)
from app.database.database import get_db
from app.models.users import User
from app.core.security import hash_password, verify_password
from app.core.jwt import create_access_token


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    logger.info(
        "User registration initiated for username=%s",
        user_data.username
    )

    existing_user = db.query(User).filter(
        (User.email == user_data.email) |
        (User.username == user_data.username)
    ).first()

    if existing_user:
        logger.warning(
            "Registration failed: username or email already exists"
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already registered"
        )

    try:
        new_user = User(
            username=user_data.username,
            email=user_data.email,
            hashed_password=hash_password(user_data.password)
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except SQLAlchemyError:
        db.rollback()
        logger.exception(
            "Database error during registration for username=%s",
            user_data.username
        )
        raise

    logger.info(
        "User registered successfully: user_id=%s",
        new_user.id
    )

    return new_user


@router.post("/login", response_model=LoginResponse)
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    logger.info("Login attempt initiated")

    user = db.query(User).filter(
        User.email == form_data.username
    ).first()

    if not user or not verify_password(
        form_data.password,
        user.hashed_password
    ):
        logger.warning("Login failed: invalid credentials")

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    logger.info(
        "User logged in successfully: user_id=%s",
        user.id
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }
