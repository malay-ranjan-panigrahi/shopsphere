from decimal import Decimal

from sqlalchemy.orm import Session

from app.services.notification import send_notification

from app.repositories.order import (
    get_cart_for_checkout,
    get_product_for_update,
    get_order_for_update,
    create_order,
    add_order_item,
    clear_cart_items,
    get_order_by_id,
    get_user_orders
)


def place_order(db: Session, user_id: int):

    try:
        # Step 1: Retrieve user's cart
        cart = get_cart_for_checkout(db, user_id)

        if not cart:
            raise ValueError("Cart not found")

        if not cart.items:
            raise ValueError("Cart is empty")

        # Step 2: Lock products in a consistent order
        # This helps reduce deadlock risk.
        locked_products = {}

        sorted_items = sorted(
            cart.items,
            key=lambda item: item.product_id
        )

        for cart_item in sorted_items:

            product = get_product_for_update(
                db,
                cart_item.product_id
            )

            if not product or not product.is_active:
                raise ValueError(
                    f"Product {cart_item.product_id} is unavailable"
                )

            if cart_item.quantity > product.stock:
                raise ValueError(
                    f"Insufficient stock for {product.name}"
                )

            locked_products[product.id] = product

        # Step 3: Calculate order total
        total_amount = Decimal("0.00")

        for cart_item in cart.items:

            product = locked_products[cart_item.product_id]

            subtotal = product.price * cart_item.quantity

            total_amount += subtotal

        # Step 4: Create order
        order = create_order(
            db=db,
            user_id=user_id,
            total_amount=total_amount
        )

        # Step 5: Create order items and decrease stock
        for cart_item in cart.items:

            product = locked_products[cart_item.product_id]

            subtotal = product.price * cart_item.quantity

            add_order_item(
                db=db,
                order=order,
                product=product,
                quantity=cart_item.quantity,
                subtotal=subtotal
            )

            product.stock -= cart_item.quantity

        # Step 6: Clear shopping cart
        clear_cart_items(db, cart)

        # Step 7: Generate order notification
        send_notification(
            db=db,
            user_id=user_id,
            order_id=order.id,
            notification_type="ORDER_PLACED",
            title="Order Placed",
            message=f"Your order #{order.id} has been successfully placed."
        )

        # Step 8: Commit entire transaction
        order_id = order.id


        db.commit()

    except Exception:
        db.rollback()
        raise

    # Step 8: Retrieve the committed order with its items
    return get_order_by_id(
        db=db,
        order_id=order_id,
        user_id=user_id
    )


def get_order_details(
    db: Session,
    user_id: int,
    order_id: int
):
    order = get_order_by_id(
        db,
        order_id,
        user_id
    )

    if not order:
        raise ValueError("Order not found")

    return order


def get_order_history(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20
):
    return get_user_orders(
        db,
        user_id,
        skip,
        limit
    )

def cancel_order(
    db: Session,
    user_id: int,
    order_id: int
):
    try:
        # Step 1: Retrieve and lock the order
        order = get_order_for_update(
            db=db,
            order_id=order_id,
            user_id=user_id
        )

        if not order:
            raise ValueError("Order not found")

        # Step 2: Validate order status
        if order.status == "CANCELLED":
            raise ValueError("Order already cancelled")

        if order.status != "PENDING":
            raise ValueError(
                "Only pending orders can be cancelled"
            )

        # Step 3: Lock products in consistent order
        sorted_items = sorted(
            order.items,
            key=lambda item: (
                item.product_id is None,
                item.product_id or 0
            )
        )

        locked_products = {}

        for item in sorted_items:
            if item.product_id is None:
                continue

            product = get_product_for_update(
                db=db,
                product_id=item.product_id
            )

            if product:
                locked_products[product.id] = product

        # Step 4: Restore inventory
        for item in order.items:

            if item.product_id is None:
                continue

            product = locked_products.get(item.product_id)

            if product:
                product.stock += item.quantity

        # Step 5: Update order status
        order.status = "CANCELLED"

        # Step 6: Generate cancellation notification
        send_notification(
            db=db,
            user_id=user_id,
            order_id=order.id,
            notification_type="ORDER_CANCELLED",
            title="Order Cancelled",
            message=f"Your order #{order.id} has been cancelled."
        )
        # Step 7: Commit transaction
        order_id = order.id
        db.commit()

    except Exception:
        db.rollback()
        raise

    # Step 8: Retrieve updated order
    return get_order_by_id(
        db=db,
        order_id=order_id,
        user_id=user_id
    )