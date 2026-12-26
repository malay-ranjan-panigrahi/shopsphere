from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status
)
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_user

from app.schemas.notification import (
    NotificationResponse,
    UnreadNotificationCountResponse
)

from app.services.notification import (
    list_notifications,
    get_notification,
    mark_as_read,
    get_unread_count
)


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


@router.get(
    "",
    response_model=list[NotificationResponse]
)
def get_notifications(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return list_notifications(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )


@router.get(
    "/unread-count",
    response_model=UnreadNotificationCountResponse
)
def unread_count(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return {
        "unread_count": get_unread_count(
            db=db,
            user_id=current_user.id
        )
    }


@router.get(
    "/{notification_id}",
    response_model=NotificationResponse
)
def get_notification_details(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        return get_notification(
            db=db,
            user_id=current_user.id,
            notification_id=notification_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )


@router.put(
    "/{notification_id}/read",
    response_model=NotificationResponse
)
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    try:
        return mark_as_read(
            db=db,
            user_id=current_user.id,
            notification_id=notification_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )