from decimal import Decimal
from sqlalchemy.orm import Session

from app.models.cart import Cart
from app.repositories.cart import (
    get_cart_by_user,
    create_cart,
    get_cart_item,
    add_cart_item,
    update_cart_item,
    remove_cart_item
)

from app.repositories.product import get_product_by_id

from app.schemas.cart import (
    CartItemCreate,
    CartItemUpdate,
    CartSummaryResponse,
    CartProductResponse
)


def get_or_create_cart(db: Session, user_id: int) -> Cart:
    cart = get_cart_by_user(db, user_id)

    if not cart:
        cart = create_cart(db, user_id)

    return cart


def build_cart_summary(cart: Cart) -> CartSummaryResponse:
    items = []
    total_items = 0
    total_price = Decimal("0.00")

    for item in cart.items:
        product = item.product

        subtotal = product.price * item.quantity

        items.append(
            CartProductResponse(
                product_id=product.id,
                product_name=product.name,
                price=product.price,
                quantity=item.quantity,
                subtotal=subtotal
            )
        )

        total_items += item.quantity
        total_price += subtotal

    return CartSummaryResponse(
        cart_id=cart.id,
        items=items,
        total_items=total_items,
        total_price=total_price
    )


def get_user_cart(db: Session, user_id: int):
    cart = get_or_create_cart(db, user_id)

    cart = get_cart_by_user(db, user_id)

    return build_cart_summary(cart)


def add_product_to_cart(
    db: Session,
    user_id: int,
    cart_data: CartItemCreate
):
    product = get_product_by_id(db, cart_data.product_id)

    if not product or not product.is_active:
        raise ValueError("Product not found or inactive")

    cart = get_or_create_cart(db, user_id)

    existing_item = get_cart_item(
        db,
        cart.id,
        product.id
    )

    current_quantity = (
        existing_item.quantity if existing_item else 0
    )

    requested_quantity = current_quantity + cart_data.quantity

    if requested_quantity > product.stock:
        raise ValueError("Insufficient product stock")

    add_cart_item(
        db,
        cart,
        product.id,
        cart_data.quantity
    )

    updated_cart = get_cart_by_user(db, user_id)

    return build_cart_summary(updated_cart)


def change_cart_item_quantity(
    db: Session,
    user_id: int,
    product_id: int,
    cart_data: CartItemUpdate
):
    cart = get_cart_by_user(db, user_id)

    if not cart:
        raise ValueError("Cart not found")

    cart_item = get_cart_item(
        db,
        cart.id,
        product_id
    )

    if not cart_item:
        raise ValueError("Product not found in cart")

    product = get_product_by_id(db, product_id)

    if not product or not product.is_active:
        raise ValueError("Product not found or inactive")

    if cart_data.quantity > product.stock:
        raise ValueError("Insufficient product stock")

    update_cart_item(
        db,
        cart_item,
        cart_data.quantity
    )

    updated_cart = get_cart_by_user(db, user_id)

    return build_cart_summary(updated_cart)


def remove_product_from_cart(
    db: Session,
    user_id: int,
    product_id: int
):
    cart = get_cart_by_user(db, user_id)

    if not cart:
        raise ValueError("Cart not found")

    cart_item = get_cart_item(
        db,
        cart.id,
        product_id
    )

    if not cart_item:
        raise ValueError("Product not found in cart")

    remove_cart_item(db, cart_item)

    updated_cart = get_cart_by_user(db, user_id)

    return build_cart_summary(updated_cart)