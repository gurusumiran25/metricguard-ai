"""Validated data contracts shared by generation and ingestion."""
from datetime import datetime
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field, field_validator


class Scenario(str, Enum):
    CLEAN = "clean"
    DUPLICATE_ORDERS = "duplicate_orders"
    NULL_CUSTOMER_ID = "null_customer_id"
    NEGATIVE_PAYMENT = "negative_payment"
    REFUND_EXCEEDS_ORDER = "refund_exceeds_order"
    UNKNOWN_PRODUCT = "unknown_product"
    LATE_BATCH = "late_batch"
    MISSING_PAYMENT_FILE = "missing_payment_file"
    ROW_COUNT_DROP = "row_count_drop"
    REVENUE_DROP = "revenue_drop"
    INVALID_TIMESTAMP = "invalid_timestamp"
    UNEXPECTED_CATEGORY = "unexpected_category"
    SCHEMA_DRIFT = "schema_drift"
    RECONCILIATION_MISMATCH = "reconciliation_mismatch"
    CHANGED_KPI_DEFINITION = "changed_kpi_definition"
    INFLATED_JOIN = "inflated_join"


class BatchIdentity(BaseModel):
    model_config = ConfigDict(frozen=True)
    business_date: str
    scenario: Scenario = Scenario.CLEAN
    seed: int = Field(ge=0)


class Product(BaseModel):
    product_id: str
    category: str
    unit_price: Decimal = Field(gt=0)


class Customer(BaseModel):
    customer_id: str
    city: str


class Order(BaseModel):
    order_id: str
    customer_id: str
    product_id: str
    order_ts: datetime
    quantity: int = Field(gt=0)
    order_amount: Decimal = Field(gt=0)
    status: str

    @field_validator("order_ts")
    @classmethod
    def timestamp_must_be_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("order_ts must include a timezone")
        return value


class Payment(BaseModel):
    payment_id: str
    order_id: str
    amount: Decimal
    status: str


class Refund(BaseModel):
    refund_id: str
    order_id: str
    amount: Decimal = Field(gt=0)
    status: str


class WebEvent(BaseModel):
    event_id: str
    session_id: str
    customer_id: str
    event_type: str
    event_ts: datetime
    order_id: str | None = None
