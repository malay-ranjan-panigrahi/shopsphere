from sqlalchemy.orm import Session

from app.repositories.user import (
    get_user_by_email,
    create_user
)

from app.core.security import hash_password
from app.schemas.user import UserCreate
from app.models.user import User
from app.core.security import verify_password, create_access_token


def register_user(
    db: Session,
    user_data: UserCreate
) -> User:

    # Check if email already exists
    existing_user = get_user_by_email(
        db,
        user_data.email
    )

    if existing_user:
        raise ValueError("Email already registered")

    # Hash password
    hashed_password = hash_password(
        user_data.password
    )

    # Create user in database
    new_user = create_user(
        db=db,
        full_name=user_data.full_name,
        email=user_data.email,
        password_hash=hashed_password
    )

    return new_user

def login_user(
    db: Session,
    email: str,
    password: str
) -> dict:

    user = get_user_by_email(db, email)

    if not user:
        raise ValueError("Invalid email or password")

    if not verify_password(password, user.password_hash):
        raise ValueError("Invalid email or password")

    if not user.is_active:
        raise ValueError("User account is inactive")

    access_token = create_access_token(
        data={
            "sub": str(user.id)
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }