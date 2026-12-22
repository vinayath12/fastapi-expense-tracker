from datetime import date, datetime
from decimal import Decimal
from typing import List, Literal

# from attrs import field

from pydantic import BaseModel, ConfigDict, model_validator, field_validator, Field

# field_validator → validates a particular field.
# model_validator → validates the entire model, potentially considering multiple fields together.
# mode="before" means validation runs before Pydantic converts the input into the model.
class TransactionCreate(BaseModel):
    amount: Decimal = Field(gt=0)
    type: Literal["expense", "income"]
    description: str | None = None
    transaction_date: date
    transaction_category: str | None = None


class TransactionUpdate(BaseModel):
    amount: Decimal | None = None
    type: Literal["expense", "income"] | None = None
    description: str | None = None
    transaction_date: date | None = None
    transaction_category: str | None = None

    @model_validator(mode="before")
    @classmethod
    def validate_required_fields(cls, data):
        for field in ["amount", "type", "transaction_date", "transaction_category"]:
            if field in data and data[field] is None:
                raise ValueError(f"{field} cannot be null")
        return data

class TransactionResponse(BaseModel):
    id: int
    amount: Decimal
    type: Literal["expense", "income"]
    description: str | None = None
    transaction_date: date
    created_at: datetime
    updated_at: datetime
    transaction_category: str | None = None

    model_config = ConfigDict(from_attributes=True)


class TransactionListResponse(BaseModel):
    page: int
    limit: int
    total: int
    transactions: List[TransactionResponse]


class TransactionSummaryResponse(BaseModel):
    total_income: Decimal
    total_expense: Decimal
    balance: Decimal