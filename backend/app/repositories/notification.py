from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.notification import Notification


def create_notification(
    db: Session,
    user_id: int,
    order_id: int | None,
    notification_type: str,
    title: str,
    message: str
) -> Notification:

    notification = Notification(
        user_id=user_id,
        order_id=order_id,
        notification_type=notification_type,
        title=title,
        message=message,
        is_read=False
    )

    db.add(notification)
    db.flush()

    return notification


def get_user_notifications(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20
) -> list[Notification]:

    statement = (
        select(Notification)
        .where(Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def get_notification_by_id(
    db: Session,
    notification_id: int,
    user_id: int
) -> Notification | None:

    statement = (
        select(Notification)
        .where(
            Notification.id == notification_id,
            Notification.user_id == user_id
        )
    )

    return db.scalars(statement).first()


def mark_notification_as_read(
    notification: Notification
) -> Notification:

    notification.is_read = True

    return notification


def count_unread_notifications(
    db: Session,
    user_id: int
) -> int:

    statement = (
        select(func.count(Notification.id))
        .where(
            Notification.user_id == user_id,
            Notification.is_read.is_(False)
        )
    )

    return db.scalar(statement) or 0