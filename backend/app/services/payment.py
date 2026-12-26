from sqlalchemy.orm import Session

from app.repositories.payment import (
    get_order_for_payment,
    create_payment,
    update_order_status
)

from app.services.payment_gateway import mock_payment_gateway

from app.schemas.payment import PaymentCreate

from app.services.notification import send_notification


def process_order_payment(
    db: Session,
    user_id: int,
    payment_data: PaymentCreate
):
    try:
        # Step 1: Retrieve and lock the customer's order
        order = get_order_for_payment(
            db=db,
            order_id=payment_data.order_id,
            user_id=user_id
        )

        if not order:
            raise ValueError("Order not found")

        # Step 2: Validate order status
        if order.status == "CONFIRMED":
            raise ValueError("Order already paid")

        if order.status != "PENDING":
            raise ValueError("Order cannot be paid")

        # Step 3: Process mock payment
        gateway_result = mock_payment_gateway.process_payment(
            amount=order.total_amount,
            payment_method=payment_data.payment_method
        )

        # Step 4: Save payment attempt
        payment = create_payment(
            db=db,
            order_id=order.id,
            amount=order.total_amount,
            payment_method=payment_data.payment_method,
            status=gateway_result.status,
            provider_reference=gateway_result.provider_reference
        )

        # Step 5: Update order status and generate notification
        if gateway_result.status == "SUCCESS":
            update_order_status(
                order=order,
                status="CONFIRMED"
            )

            send_notification(
                db=db,
                user_id=user_id,
                order_id=order.id,
                notification_type="PAYMENT_SUCCESS",
                title="Payment Successful",
                message=(
                    f"Payment of ₹{order.total_amount} "
                    f"for order #{order.id} was successful."
                )
            )
        else:
            send_notification(
                db=db,
                user_id=user_id,
                order_id=order.id,
                notification_type="PAYMENT_FAILED",
                title="Payment Failed",
                message=(
                    f"Payment for order #{order.id} failed. "
                    "You can try again."
                )
            )

        # Step 6: Commit transaction
        db.commit()

        db.refresh(payment)

        return payment

    except Exception:
        db.rollback()
        raise


def get_payment_by_id(
    db: Session,
    payment_id: int,
    user_id: int
):
    from sqlalchemy import select

    from app.models.payment import Payment
    from app.models.order import Order

    statement = (
        select(Payment)
        .join(Order, Payment.order_id == Order.id)
        .where(
            Payment.id == payment_id,
            Order.user_id == user_id
        )
    )

    payment = db.scalars(statement).first()

    if not payment:
        raise ValueError("Payment not found")

    return payment