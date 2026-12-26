from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class PaymentCreate(BaseModel):
    order_id: int = Field(gt=0)

    payment_method: Literal[
        "UPI",
        "CARD",
        "NET_BANKING"
    ]


class PaymentResponse(BaseModel):
    id: int
    order_id: int
    amount: Decimal
    payment_method: str
    status: str
    provider_reference: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)