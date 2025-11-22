from sqlalchemy import Column, Integer, String, Float, Date, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    type = Column(String)  # e.g. bank, credit-card, cash, loan, wallet

    # For credit cards: same due day each month
    billing_day = Column(Integer, nullable=True)  # 1–31

    # For loans/EMI: fixed amount, fixed due day, limited tenure
    emi_amount = Column(Float, nullable=True)
    emi_due_day = Column(Integer, nullable=True)      # 1–31
    emi_tenure_months = Column(Integer, nullable=True)
    emi_start_date = Column(Date, nullable=True)      # first EMI due date, optional

    transactions = relationship("Transaction", back_populates="account")
    bills = relationship("Bill", back_populates="account")



class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date)
    amount = Column(Float)
    category = Column(String)
    description = Column(String)

    # 'expense' or 'income'
    kind = Column(String, default="expense")

    account_id = Column(Integer, ForeignKey("accounts.id"))
    account = relationship("Account", back_populates="transactions")



class Bill(Base):
    __tablename__ = "bills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    amount = Column(Float)
    due_date = Column(Date)
    paid = Column(Boolean, default=False)

    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True)
    account = relationship("Account", back_populates="bills")
