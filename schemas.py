from typing import Literal

from pydantic import BaseModel, Field


class Transaction(BaseModel):
    transaction_id: str = Field(default="TX-100001")
    customer_id: str = Field(default="CUST-2045")
    amount: float = Field(gt=0, le=10_000_000)
    merchant_category: Literal["retail", "travel", "crypto", "gaming", "grocery", "transfer", "luxury"]
    country: str = Field(min_length=2, max_length=64)
    customer_country: str = Field(min_length=2, max_length=64)
    hour: int = Field(ge=0, le=23)
    device_change: bool = False
    account_age_days: int = Field(ge=0)
    failed_attempts: int = Field(ge=0, le=100)
    channel: Literal["card", "mobile", "web", "atm"] = "card"
