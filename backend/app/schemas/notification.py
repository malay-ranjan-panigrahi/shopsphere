from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class NotificationResponse(BaseModel):
    id: int
    user_id: int
    order_id: int | None

    notification_type: Literal[
        "ORDER_PLACED",
        "PAYMENT_SUCCESS",
        "PAYMENT_FAILED",
        "ORDER_CANCELLED"
    ]

    title: str
    message: str
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UnreadNotificationCountResponse(BaseModel):
    unread_count: int