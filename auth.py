from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import Users

from schemas import UserRegister, UserResponse, Token

from security import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    DUMMY_HASH
)


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post("/register", response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserRegister,db: Session = Depends(get_db)):

    existing_user = db.query(Users).filter(Users.email == user_data.email).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    new_user = Users(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        is_active=1
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    return new_user


# ---------------------------------
# USER LOGIN
# ---------------------------------

@router.post("/login", response_model=Token)
def login_user(form_data: OAuth2PasswordRequestForm = Depends(),db: Session = Depends(get_db)):

    email = form_data.username.strip().lower()
    user = db.query(Users).filter(Users.email == email).first()

    # Verify a dummy hash when the email is not found.
    # This helps reduce timing differences.
    if not user:

        verify_password(form_data.password, DUMMY_HASH)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not verify_password(form_data.password,user.hashed_password):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not user.is_active:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# ---------------------------------
# GET LOGGED-IN USER
# ---------------------------------

@router.get("/me", response_model=UserResponse)
def get_logged_in_user(current_user: Users = Depends(get_current_user)):
    return current_user