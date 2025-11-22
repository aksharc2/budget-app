from datetime import date, timedelta
import calendar

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    status,
    Request,
    Form,
)
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from . import models
from .database import engine, get_db
from .schemas import (
    Account,
    AccountCreate,
    AccountUpdate,
    Transaction,
    TransactionCreate,
    TransactionUpdate,
    Bill,
    BillCreate,
    BillUpdate,
)

# Create DB tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

templates = Jinja2Templates(directory="app/templates")


# -----------------------
# Root
# -----------------------

@app.get("/")
def root():
    return {"message": "Budget App API is running"}


# -----------------------
# Accounts CRUD
# -----------------------

@app.get("/accounts", response_model=list[Account])
def get_accounts(db: Session = Depends(get_db)):
    return db.query(models.Account).all()


@app.post("/accounts", response_model=Account, status_code=status.HTTP_201_CREATED)
def create_account(account: AccountCreate, db: Session = Depends(get_db)):
    db_account = models.Account(
        name=account.name,
        type=account.type,
        billing_day=account.billing_day,
        emi_amount=account.emi_amount,
        emi_due_day=account.emi_due_day,
        emi_tenure_months=account.emi_tenure_months,
        emi_start_date=account.emi_start_date,
    )
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account



@app.get("/accounts/{account_id}", response_model=Account)
def get_account(account_id: int, db: Session = Depends(get_db)):
    db_account = db.query(models.Account).filter(models.Account.id == account_id).first()
    if not db_account:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account


@app.put("/accounts/{account_id}", response_model=Account)
def update_account(
    account_id: int, account_update: AccountUpdate, db: Session = Depends(get_db)
):
    db_account = db.query(models.Account).filter(models.Account.id == account_id).first()
    if not db_account:
        raise HTTPException(status_code=404, detail="Account not found")

    if account_update.name is not None:
        db_account.name = account_update.name
    if account_update.type is not None:
        db_account.type = account_update.type
    if account_update.billing_day is not None:
        db_account.billing_day = account_update.billing_day
    if account_update.emi_amount is not None:
        db_account.emi_amount = account_update.emi_amount
    if account_update.emi_due_day is not None:
        db_account.emi_due_day = account_update.emi_due_day
    if account_update.emi_tenure_months is not None:
        db_account.emi_tenure_months = account_update.emi_tenure_months
    if account_update.emi_start_date is not None:
        db_account.emi_start_date = account_update.emi_start_date

    db.commit()
    db.refresh(db_account)
    return db_account


@app.delete("/accounts/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(account_id: int, db: Session = Depends(get_db)):
    db_account = db.query(models.Account).filter(models.Account.id == account_id).first()
    if not db_account:
        raise HTTPException(status_code=404, detail="Account not found")

    # Do not allow deleting an account that has transactions
    tx_count = (
        db.query(models.Transaction)
        .filter(models.Transaction.account_id == account_id)
        .count()
    )
    if tx_count > 0:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete account with existing transactions",
        )

    db.delete(db_account)
    db.commit()
    return None


# -----------------------
# Transactions CRUD
# -----------------------

@app.get("/transactions", response_model=list[Transaction])
def get_transactions(db: Session = Depends(get_db)):
    return db.query(models.Transaction).all()


@app.post(
    "/transactions", response_model=Transaction, status_code=status.HTTP_201_CREATED
)
def create_transaction(transaction: TransactionCreate, db: Session = Depends(get_db)):
    account = (
        db.query(models.Account)
        .filter(models.Account.id == transaction.account_id)
        .first()
    )
    if not account:
        raise HTTPException(status_code=400, detail="Account does not exist")

    db_transaction = models.Transaction(
        date=transaction.date,
        amount=transaction.amount,
        category=transaction.category,
        description=transaction.description,
        account_id=transaction.account_id,
        kind=transaction.kind,        
    )
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction


@app.get("/transactions/{transaction_id}", response_model=Transaction)
def get_transaction(transaction_id: int, db: Session = Depends(get_db)):
    db_transaction = (
        db.query(models.Transaction)
        .filter(models.Transaction.id == transaction_id)
        .first()
    )
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return db_transaction


@app.put("/transactions/{transaction_id}", response_model=Transaction)
def update_transaction(
    transaction_id: int,
    transaction_update: TransactionUpdate,
    db: Session = Depends(get_db),
):
    db_transaction = (
        db.query(models.Transaction)
        .filter(models.Transaction.id == transaction_id)
        .first()
    )
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    if transaction_update.date is not None:
        db_transaction.date = transaction_update.date
    if transaction_update.amount is not None:
        db_transaction.amount = transaction_update.amount
    if transaction_update.category is not None:
        db_transaction.category = transaction_update.category
    if transaction_update.description is not None:
        db_transaction.description = transaction_update.description
    if transaction_update.account_id is not None:
        account = (
            db.query(models.Account)
            .filter(models.Account.id == transaction_update.account_id)
            .first()
        )
        if not account:
            raise HTTPException(status_code=400, detail="New account does not exist")
        db_transaction.account_id = transaction_update.account_id
    if transaction_update.kind is not None:
        db_transaction.kind = transaction_update.kind

    db.commit()
    db.refresh(db_transaction)
    return db_transaction



@app.delete(
    "/transactions/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT
)
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    db_transaction = (
        db.query(models.Transaction)
        .filter(models.Transaction.id == transaction_id)
        .first()
    )
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    db.delete(db_transaction)
    db.commit()
    return None


# -----------------------
# Bills CRUD
# -----------------------

@app.get("/bills", response_model=list[Bill])
def get_bills(db: Session = Depends(get_db)):
    return db.query(models.Bill).all()


@app.post("/bills", response_model=Bill, status_code=status.HTTP_201_CREATED)
def create_bill(bill: BillCreate, db: Session = Depends(get_db)):
    db_bill = models.Bill(
        name=bill.name,
        amount=bill.amount,
        due_date=bill.due_date,
        paid=bill.paid,
        account_id=bill.account_id,
    )

    db.add(db_bill)
    db.commit()
    db.refresh(db_bill)
    return db_bill


@app.get("/bills/{bill_id}", response_model=Bill)
def get_bill(bill_id: int, db: Session = Depends(get_db)):
    db_bill = db.query(models.Bill).filter(models.Bill.id == bill_id).first()
    if not db_bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    return db_bill


@app.put("/bills/{bill_id}", response_model=Bill)
def update_bill(
    bill_id: int, bill_update: BillUpdate, db: Session = Depends(get_db)
):
    db_bill = db.query(models.Bill).filter(models.Bill.id == bill_id).first()
    if not db_bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    if bill_update.name is not None:
        db_bill.name = bill_update.name
    if bill_update.amount is not None:
        db_bill.amount = bill_update.amount
    if bill_update.due_date is not None:
        db_bill.due_date = bill_update.due_date
    if bill_update.paid is not None:
        db_bill.paid = bill_update.paid
    if bill_update.account_id is not None:
        db_bill.account_id = bill_update.account_id


    db.commit()
    db.refresh(db_bill)
    return db_bill


@app.delete("/bills/{bill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_bill(bill_id: int, db: Session = Depends(get_db)):
    db_bill = db.query(models.Bill).filter(models.Bill.id == bill_id).first()
    if not db_bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    db.delete(db_bill)
    db.commit()
    return None


# -----------------------
# Monthly summary
# -----------------------

@app.get("/summary/monthly")
def monthly_summary(year: int, month: int, db: Session = Depends(get_db)):
    """Return totals and category breakdown for a given year+month."""
    start = date(year, month, 1)
    last_day = calendar.monthrange(year, month)[1]
    end = date(year, month, last_day)

    q = (
        db.query(models.Transaction)
        .filter(models.Transaction.date >= start)
        .filter(models.Transaction.date <= end)
    )
    txs = q.all()

    total = sum(t.amount for t in txs)

    by_category: dict[str, float] = {}
    for t in txs:
        if t.category:
            by_category[t.category] = by_category.get(t.category, 0.0) + t.amount

    return {
        "year": year,
        "month": month,
        "total_amount": total,
        "by_category": by_category,
        "transaction_count": len(txs),
    }


# -----------------------
# Bills due soon
# -----------------------

@app.get("/bills/due-soon", response_model=list[Bill])
def bills_due_soon(days: int = 7, db: Session = Depends(get_db)):
    """Return unpaid bills due within the next N days."""
    today = date.today()
    end = today + timedelta(days=days)

    q = (
        db.query(models.Bill)
        .filter(models.Bill.paid == False)  # noqa: E712
        .filter(models.Bill.due_date >= today)
        .filter(models.Bill.due_date <= end)
        .order_by(models.Bill.due_date.asc())
    )
    return q.all()


# -----------------------
# Simple UI with category suggestions
# -----------------------

@app.get("/ui", response_class=HTMLResponse)
def ui_home(request: Request, db: Session = Depends(get_db)):
    today = date.today()

    # --- accounts for dropdown ---
    accounts = db.query(models.Account).all()

    # --- distinct categories for suggestions ---
    rows = (
        db.query(models.Transaction.category)
        .distinct()
        .order_by(models.Transaction.category)
        .all()
    )
    categories = [r[0] for r in rows if r[0]]

    # --- recent transactions (for table) ---
    recent_transactions = (
        db.query(models.Transaction)
        .order_by(models.Transaction.date.desc(), models.Transaction.id.desc())
        .limit(10)
        .all()
    )

    # --- monthly summary for current month ---
    year = today.year
    month = today.month
    start = date(year, month, 1)
    last_day = calendar.monthrange(year, month)[1]
    end = date(year, month, last_day)

    monthly_q = (
        db.query(models.Transaction)
        .filter(models.Transaction.date >= start)
        .filter(models.Transaction.date <= end)
    )
    monthly_txs = monthly_q.all()

    income_total = sum(t.amount for t in monthly_txs if t.kind == "income")
    expense_total = sum(t.amount for t in monthly_txs if t.kind == "expense")
    net_total = income_total - expense_total

    by_category: dict[str, float] = {}
    for t in monthly_txs:
        if not t.category:
            continue
        # income adds, expense subtracts
        sign = 1.0 if t.kind == "income" else -1.0
        by_category[t.category] = by_category.get(t.category, 0.0) + sign * t.amount

    # --- bills due in next 30 days (unpaid only) ---
    days = 30
    end_due = today + timedelta(days=days)
    due_bills = (
        db.query(models.Bill)
        .filter(models.Bill.paid == False)  # noqa: E712
        .filter(models.Bill.due_date >= today)
        .filter(models.Bill.due_date <= end_due)
        .order_by(models.Bill.due_date.asc())
        .all()
    )

    today_str = today.isoformat()

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "accounts": accounts,
            "categories": categories,
            "transactions": recent_transactions,
            "today": today_str,
            "summary_year": year,
            "summary_month": month,
            "summary_income": income_total,
            "summary_expense": expense_total,
            "summary_net": net_total,
            "summary_by_category": by_category,
            "due_bills": due_bills,
        },
    )


@app.post("/ui/transactions")
def ui_create_transaction(
    request: Request,
    tx_date: str = Form(...),
    amount: float = Form(...),
    category: str = Form(...),
    description: str = Form(""),
    account_id: int = Form(...),
    kind: str = Form("expense"),  # <- new
    db: Session = Depends(get_db),
):
    tx_date_parsed = date.fromisoformat(tx_date)

    account = db.query(models.Account).filter(models.Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=400, detail="Account does not exist")

    tx = models.Transaction(
        date=tx_date_parsed,
        amount=amount,
        category=category,
        description=description,
        account_id=account_id,
        kind=kind,
    )
    db.add(tx)
    db.commit()

    return RedirectResponse(url="/ui", status_code=status.HTTP_303_SEE_OTHER)




@app.post("/ui/accounts")
def ui_create_account(
    name: str = Form(...),
    acc_type: str = Form(...),
    db: Session = Depends(get_db),
):
    # create a new transaction account (bank, credit-card, cash, etc.)
    account = models.Account(name=name, type=acc_type)
    db.add(account)
    db.commit()
    return RedirectResponse(url="/ui", status_code=status.HTTP_303_SEE_OTHER)

@app.post("/ui/bills")
def ui_create_bill(
    name: str = Form(...),
    amount: float = Form(...),
    due_date: str = Form(...),
    account_id: int | None = Form(None),
    db: Session = Depends(get_db),
):
    due_date_parsed = date.fromisoformat(due_date)

    bill = models.Bill(
        name=name,
        amount=amount,
        due_date=due_date_parsed,
        paid=False,
        account_id=account_id,
    )
    db.add(bill)
    db.commit()

    return RedirectResponse(url="/ui", status_code=status.HTTP_303_SEE_OTHER)
