from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload, joinedload

from app.models.order import Order, OrderItem
from app.models.cart import Cart, CartItem
from app.models.product import Product


def get_cart_for_checkout(
    db: Session,
    user_id: int
) -> Cart | None:

    statement = (
        select(Cart)
        .where(Cart.user_id == user_id)
        .options(
            selectinload(Cart.items).joinedload(CartItem.product)
        )
        .with_for_update()
    )

    return db.scalars(statement).first()


def get_product_for_update(
    db: Session,
    product_id: int
) -> Product | None:

    statement = (
        select(Product)
        .where(Product.id == product_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    return db.scalars(statement).first()


def create_order(
    db: Session,
    user_id: int,
    total_amount
) -> Order:

    order = Order(
        user_id=user_id,
        total_amount=total_amount,
        status="PENDING"
    )

    db.add(order)
    db.flush()

    return order


def add_order_item(
    db: Session,
    order: Order,
    product: Product,
    quantity: int,
    subtotal
) -> OrderItem:

    order_item = OrderItem(
        order_id=order.id,
        product_id=product.id,
        product_name=product.name,
        unit_price=product.price,
        quantity=quantity,
        subtotal=subtotal
    )

    db.add(order_item)

    return order_item


def clear_cart_items(
    db: Session,
    cart: Cart
) -> None:

    cart.items.clear()
    db.flush()


def get_order_by_id(
    db: Session,
    order_id: int,
    user_id: int
) -> Order | None:

    statement = (
        select(Order)
        .where(
            Order.id == order_id,
            Order.user_id == user_id
        )
        .options(selectinload(Order.items))
    )

    return db.scalars(statement).first()


def get_user_orders(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20
) -> list[Order]:

    statement = (
        select(Order)
        .where(Order.user_id == user_id)
        .options(selectinload(Order.items))
        .order_by(Order.created_at.desc())
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(statement).all())

def get_order_for_update(
    db: Session,
    order_id: int,
    user_id: int
) -> Order | None:

    statement = (
        select(Order)
        .where(
            Order.id == order_id,
            Order.user_id == user_id
        )
        .options(selectinload(Order.items))
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    return db.scalars(statement).first()