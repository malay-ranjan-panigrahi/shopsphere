from dataclasses import dataclass
from decimal import Decimal
from typing import Literal
from uuid import uuid4

from app.core.config import settings


@dataclass(frozen=True)
class GatewayResult:
    status: Literal["SUCCESS", "FAILED"]
    provider_reference: str


class MockPaymentGateway:

    def process_payment(
        self,
        amount: Decimal,
        payment_method: str
    ) -> GatewayResult:

        if amount <= 0:
            raise ValueError("Invalid payment amount")

        result = settings.MOCK_PAYMENT_RESULT.upper()

        if result not in {"SUCCESS", "FAILED"}:
            raise RuntimeError(
                "Invalid MOCK_PAYMENT_RESULT configuration"
            )

        provider_reference = f"SIM-{uuid4().hex}"

        return GatewayResult(
            status=result,
            provider_reference=provider_reference
        )


mock_payment_gateway = MockPaymentGateway()