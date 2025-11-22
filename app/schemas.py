from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict


# -----------------------
# Account schemas
# -----------------------

class AccountBase(BaseModel):
    name: str
    type: str  # bank, credit-card, cash, loan, wallet, ...

    billing_day: Optional[int] = None          # credit-card
    emi_amount: Optional[float] = None         # loan
    emi_due_day: Optional[int] = None          # loan
    emi_tenure_months: Optional[int] = None    # loan
    emi_start_date: Optional[date] = None      # loan


class AccountCreate(AccountBase):
    pass


class AccountUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    billing_day: Optional[int] = None
    emi_amount: Optional[float] = None
    emi_due_day: Optional[int] = None
    emi_tenure_months: Optional[int] = None
    emi_start_date: Optional[date] = None


class Account(AccountBase):
    id: int
    model_config = ConfigDict(from_attributes=True)



# -----------------------
# Transaction schemas
# -----------------------

class TransactionBase(BaseModel):
    date: date
    amount: float
    category: str
    description: Optional[str] = None
    account_id: int
    kind: str = "expense"  # 'expense' or 'income'



class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(BaseModel):
    date: Optional[date] = None
    amount: Optional[float] = None
    category: Optional[str] = None
    description: Optional[str] = None
    account_id: Optional[int] = None
    kind: Optional[str] = None


class Transaction(TransactionBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# -----------------------
# Bill schemas
# -----------------------

class BillBase(BaseModel):
    name: str
    amount: float
    due_date: date
    paid: bool = False
    account_id: Optional[int] = None  # new: link to account


class BillCreate(BillBase):
    pass


class BillUpdate(BaseModel):
    name: Optional[str] = None
    amount: Optional[float] = None
    due_date: Optional[date] = None
    paid: Optional[bool] = None
    account_id: Optional[int] = None


class Bill(BillBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
