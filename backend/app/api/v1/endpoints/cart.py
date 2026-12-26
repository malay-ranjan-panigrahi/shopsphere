from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user

from app.schemas.cart import (
    CartItemCreate,
    CartItemUpdate,
    CartSummaryResponse
)

from app.services.cart import (
    get_user_cart,
    add_product_to_cart,
    change_cart_item_quantity,
    remove_product_from_cart
)


router = APIRouter(
    prefix="/cart",
    tags=["Shopping Cart"]
)


@router.get(
    "",
    response_model=CartSummaryResponse
)
def get_cart(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return get_user_cart(db, current_user.id)


@router.post(
    "/items",
    response_model=CartSummaryResponse,
    status_code=status.HTTP_200_OK
)
def add_item_to_cart(
    cart_data: CartItemCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        return add_product_to_cart(
            db,
            current_user.id,
            cart_data
        )

    except ValueError as error:
        message = str(error)

        if message == "Insufficient product stock":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=message
            )

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=message
        )


@router.put(
    "/items/{product_id}",
    response_model=CartSummaryResponse
)
def update_cart_item(
    product_id: int,
    cart_data: CartItemUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        return change_cart_item_quantity(
            db,
            current_user.id,
            product_id,
            cart_data
        )

    except ValueError as error:
        message = str(error)

        if message == "Insufficient product stock":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=message
            )

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=message
        )


@router.delete(
    "/items/{product_id}",
    response_model=CartSummaryResponse
)
def delete_cart_item(
    product_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        return remove_product_from_cart(
            db,
            current_user.id,
            product_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )