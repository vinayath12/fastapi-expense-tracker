
import logging
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import func

from app.database.database import get_db
from app.models.transactions import Transaction as TransactionModel
from app.models.users import User
from app.schemas.transactions import (
    TransactionCreate,
    TransactionResponse,
    TransactionListResponse,
    TransactionSummaryResponse,
    TransactionUpdate
)
from app.core.dependency import get_current_user


logger = logging.getLogger(__name__)

router = APIRouter()


# GET all transactions
@router.get("/")
def get_transactions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(
        "Fetching all transactions for user_id=%s",
        current_user.id
    )

    transactions = db.query(TransactionModel).filter(
        TransactionModel.user_id == current_user.id
    ).all()

    logger.info(
        "Successfully fetched %s transactions for user_id=%s",
        len(transactions),
        current_user.id
    )

    return transactions


# CREATE transaction
@router.post(
    "/transactions",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_transaction_endpoint(
    transaction: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(
        "Creating transaction for user_id=%s",
        current_user.id
    )

    new_transaction = TransactionModel(
        amount=transaction.amount,
        type=transaction.type,
        description=transaction.description,
        transaction_date=transaction.transaction_date,
        transaction_category=transaction.transaction_category,
        user_id=current_user.id
    )

    try:
        db.add(new_transaction)
        db.commit()
        db.refresh(new_transaction)

    except SQLAlchemyError:
        db.rollback()
        logger.exception(
            "Database error while creating transaction for user_id=%s",
            current_user.id
        )
        raise

    logger.info(
        "Transaction created successfully: transaction_id=%s, user_id=%s",
        new_transaction.id,
        current_user.id
    )

    return new_transaction


# GET transactions with filters and pagination
@router.get(
    "/transactions",
    response_model=TransactionListResponse
)
def get_transactions_endpoint(
    type: Literal["income", "expense"] | None = None,
    transaction_category: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(
        "Fetching transactions for user_id=%s, page=%s, size=%s",
        current_user.id,
        page,
        size
    )

    if start_date and end_date and start_date > end_date:
        logger.warning(
            "Invalid date range provided by user_id=%s",
            current_user.id
        )
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be greater than end date"
        )

    query = db.query(TransactionModel).filter(
        TransactionModel.user_id == current_user.id
    )

    if type is not None:
        query = query.filter(TransactionModel.type == type)

    if transaction_category is not None:
        query = query.filter(
            TransactionModel.transaction_category == transaction_category
        )

    if start_date is not None and end_date is not None:
        query = query.filter(
            TransactionModel.transaction_date.between(start_date, end_date)
        )
    elif start_date is not None:
        query = query.filter(
            TransactionModel.transaction_date >= start_date
        )
    elif end_date is not None:
        query = query.filter(
            TransactionModel.transaction_date <= end_date
        )

    total = query.count()

    transactions = (
        query
        .order_by(TransactionModel.id)
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    logger.info(
        "Retrieved %s transactions out of %s for user_id=%s",
        len(transactions),
        total,
        current_user.id
    )

    return {
        "page": page,
        "limit": size,
        "total": total,
        "transactions": transactions
    }


# PUT - Full update transaction
@router.put(
    "/transactions/{transaction_id}",
    response_model=TransactionResponse
)
def update_transactions_endpoint(
    transaction_id: int,
    transactions: TransactionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(
        "Updating transaction: transaction_id=%s, user_id=%s",
        transaction_id,
        current_user.id
    )

    existing_transactions = (
        db.query(TransactionModel)
        .filter(
            TransactionModel.id == transaction_id,
            TransactionModel.user_id == current_user.id
        )
        .first()
    )

    if existing_transactions is None:
        logger.warning(
            "Transaction not found for update: transaction_id=%s, user_id=%s",
            transaction_id,
            current_user.id
        )
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    updated_data = transactions.model_dump()

    if not updated_data:
        raise HTTPException(
            status_code=400,
            detail="No Fields Available for an update"
        )

    try:
        for key, value in updated_data.items():
            setattr(existing_transactions, key, value)

        db.commit()
        db.refresh(existing_transactions)

    except SQLAlchemyError:
        db.rollback()
        logger.exception(
            "Database error while updating transaction_id=%s, user_id=%s",
            transaction_id,
            current_user.id
        )
        raise

    logger.info(
        "Transaction updated successfully: transaction_id=%s, user_id=%s",
        transaction_id,
        current_user.id
    )

    return existing_transactions


# PATCH - Partial update transaction
@router.patch(
    "/transactions/{transaction_id}",
    response_model=TransactionResponse
)
def update_transactions_endpoint(
    transaction_id: int,
    transactions: TransactionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(
        "Partially updating transaction: transaction_id=%s, user_id=%s",
        transaction_id,
        current_user.id
    )

    existing_transactions = (
        db.query(TransactionModel)
        .filter(
            TransactionModel.id == transaction_id,
            TransactionModel.user_id == current_user.id
        )
        .first()
    )

    if existing_transactions is None:
        logger.warning(
            "Transaction not found for partial update: transaction_id=%s, user_id=%s",
            transaction_id,
            current_user.id
        )
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    updated_data = transactions.model_dump(exclude_unset=True)

    if not updated_data:
        raise HTTPException(
            status_code=400,
            detail="No Fields Available for an update"
        )

    logger.debug(
        "Fields requested for partial update: %s",
        list(updated_data.keys())
    )

    try:
        for key, value in updated_data.items():
            setattr(existing_transactions, key, value)

        db.commit()
        db.refresh(existing_transactions)

    except SQLAlchemyError:
        db.rollback()
        logger.exception(
            "Database error while partially updating transaction_id=%s, user_id=%s",
            transaction_id,
            current_user.id
        )
        raise

    logger.info(
        "Transaction partially updated successfully: transaction_id=%s, user_id=%s",
        transaction_id,
        current_user.id
    )

    return existing_transactions


# DELETE transaction
@router.delete("/transactions/{transactions_id}")
def delete_transactions(
    transactions_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(
        "Deleting transaction: transaction_id=%s, user_id=%s",
        transactions_id,
        current_user.id
    )

    existing_transactions = (
        db.query(TransactionModel)
        .filter(
            TransactionModel.id == transactions_id,
            TransactionModel.user_id == current_user.id
        )
        .first()
    )

    if not existing_transactions:
        logger.warning(
            "Transaction not found for deletion: transaction_id=%s, user_id=%s",
            transactions_id,
            current_user.id
        )
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    try:
        db.delete(existing_transactions)
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        logger.exception(
            "Database error while deleting transaction_id=%s, user_id=%s",
            transactions_id,
            current_user.id
        )
        raise

    logger.info(
        "Transaction deleted successfully: transaction_id=%s, user_id=%s",
        transactions_id,
        current_user.id
    )

    return {"message": "Transaction deleted successfully"}


# GET transaction summary
@router.get(
    "/transactions/summary",
    response_model=TransactionSummaryResponse
)
def get_summary_data(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(
        "Calculating transaction summary for user_id=%s",
        current_user.id
    )

    total_expense = (
        db.query(func.sum(TransactionModel.amount))
        .filter(
            TransactionModel.type == "expense",
            TransactionModel.user_id == current_user.id
        )
        .scalar()
    ) or 0

    total_income = (
        db.query(func.sum(TransactionModel.amount))
        .filter(
            TransactionModel.type == "income",
            TransactionModel.user_id == current_user.id
        )
        .scalar()
    ) or 0

    balance = total_income - total_expense

    logger.info(
        "Transaction summary calculated successfully for user_id=%s",
        current_user.id
    )

    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": balance
    }


# GET transaction by ID
@router.get(
    "/transactions/{transaction_id}",
    response_model=TransactionResponse
)
def get_transactions_endpoint(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(
        "Fetching transaction: transaction_id=%s, user_id=%s",
        transaction_id,
        current_user.id
    )

    transactions = (
        db.query(TransactionModel)
        .filter(
            TransactionModel.user_id == current_user.id,
            TransactionModel.id == transaction_id
        )
        .first()
    )

    if not transactions:
        logger.warning(
            "Transaction not found: transaction_id=%s, user_id=%s",
            transaction_id,
            current_user.id
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    logger.info(
        "Transaction retrieved successfully: transaction_id=%s, user_id=%s",
        transaction_id,
        current_user.id
    )

    return transactions
