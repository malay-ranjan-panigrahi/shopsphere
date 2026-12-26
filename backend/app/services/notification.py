from sqlalchemy.orm import Session

from app.models.notification import Notification

from app.repositories.notification import (
    create_notification,
    get_user_notifications,
    get_notification_by_id,
    mark_notification_as_read,
    count_unread_notifications
)


def send_notification(
    db: Session,
    user_id: int,
    order_id: int | None,
    notification_type: str,
    title: str,
    message: str
) -> Notification:

    return create_notification(
        db=db,
        user_id=user_id,
        order_id=order_id,
        notification_type=notification_type,
        title=title,
        message=message
    )


def list_notifications(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 20
):
    return get_user_notifications(
        db=db,
        user_id=user_id,
        skip=skip,
        limit=limit
    )


def get_notification(
    db: Session,
    user_id: int,
    notification_id: int
):
    notification = get_notification_by_id(
        db=db,
        notification_id=notification_id,
        user_id=user_id
    )

    if not notification:
        raise ValueError("Notification not found")

    return notification


def mark_as_read(
    db: Session,
    user_id: int,
    notification_id: int
):
    try:
        notification = get_notification(
            db=db,
            user_id=user_id,
            notification_id=notification_id
        )

        if not notification.is_read:
            mark_notification_as_read(notification)
            db.commit()
            db.refresh(notification)

        return notification

    except Exception:
        db.rollback()
        raise


def get_unread_count(
    db: Session,
    user_id: int
) -> int:

    return count_unread_notifications(
        db=db,
        user_id=user_id
    )