from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    Query,
    Path
)
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user

from app.schemas.order import OrderResponse

from app.services.order import (
    place_order,
    get_order_details,
    get_order_history,
    cancel_order
)


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_order(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        return place_order(
            db=db,
            user_id=current_user.id
        )

    except ValueError as error:
        message = str(error)

        if message == "Cart not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message
            )

        if message == "Cart is empty":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message
            )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=message
        )


@router.get(
    "",
    response_model=list[OrderResponse]
)
def list_orders(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return get_order_history(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )


@router.get(
    "/{order_id}",
    response_model=OrderResponse
)
def get_order(
    order_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        return get_order_details(
            db=db,
            user_id=current_user.id,
            order_id=order_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )

@router.post(
    "/{order_id}/cancel",
    response_model=OrderResponse
)
def cancel_existing_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        return cancel_order(
            db=db,
            user_id=current_user.id,
            order_id=order_id
        )

    except ValueError as error:
        message = str(error)

        if message == "Order not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message
            )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=message
        )