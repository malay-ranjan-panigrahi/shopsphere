from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.payment import Payment
from app.models.order import Order


def get_order_for_payment(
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


def create_payment(
    db: Session,
    order_id: int,
    amount,
    payment_method: str,
    status: str,
    provider_reference: str
) -> Payment:

    payment = Payment(
        order_id=order_id,
        amount=amount,
        payment_method=payment_method,
        status=status,
        provider_reference=provider_reference
    )

    db.add(payment)
    db.flush()

    return payment


def update_payment_status(
    payment: Payment,
    status: str
) -> Payment:

    payment.status = status

    return payment


def update_order_status(
    order: Order,
    status: str
) -> Order:

    order.status = status

    return order