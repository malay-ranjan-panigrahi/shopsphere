from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import UserCreate, UserResponse
from app.services.auth import register_user

from app.schemas.user import UserCreate, UserResponse, UserLogin
from app.services.auth import register_user, login_user
from app.api.deps import get_current_user

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):

    try:
        user = register_user(
            db=db,
            user_data=user_data
        )

        return user

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )

@router.post("/login")
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):

    try:
        return login_user(
            db=db,
            email=user_data.email,
            password=user_data.password
        )

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user=Depends(get_current_user)
):

    return current_user