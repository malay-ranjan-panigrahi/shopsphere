from sqlalchemy.orm import Session, joinedload

from app.models.cart import Cart, CartItem


def get_cart_by_user(db: Session, user_id: int) -> Cart | None:
    return (
        db.query(Cart)
        .options(
            joinedload(Cart.items).joinedload(CartItem.product)
        )
        .filter(Cart.user_id == user_id)
        .populate_existing()
        .first()
    )


def create_cart(db: Session, user_id: int) -> Cart:
    cart = Cart(user_id=user_id)

    db.add(cart)
    db.commit()
    db.refresh(cart)

    return cart


def get_cart_item(
    db: Session,
    cart_id: int,
    product_id: int
) -> CartItem | None:
    return (
        db.query(CartItem)
        .filter(
            CartItem.cart_id == cart_id,
            CartItem.product_id == product_id
        )
        .first()
    )


def add_cart_item(
    db: Session,
    cart: Cart,
    product_id: int,
    quantity: int
) -> CartItem:

    cart_item = get_cart_item(
        db,
        cart.id,
        product_id
    )

    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=product_id,
            quantity=quantity
        )
        db.add(cart_item)

    db.commit()
    db.refresh(cart_item)

    return cart_item


def update_cart_item(
    db: Session,
    cart_item: CartItem,
    quantity: int
) -> CartItem:

    cart_item.quantity = quantity

    db.commit()
    db.refresh(cart_item)

    return cart_item


def remove_cart_item(
    db: Session,
    cart_item: CartItem
) -> None:

    db.delete(cart_item)
    db.commit()