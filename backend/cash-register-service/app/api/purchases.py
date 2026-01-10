"""
Purchases API Router

Provides endpoints for purchase transaction management including creation, listing,
lookup, deletion, and purchase history tracking. Supports comprehensive filtering
by supermarket, customer, and date range.

Features
--------
- Purchase CRUD operations
- Multi-item basket support with automatic total calculation
- Customer purchase history tracking
- Supermarket transaction analysis
- Comprehensive filtering and pagination
- Automatic price calculation from product catalog

Notes
-----
All endpoints require a database session via dependency injection. Purchase creation
validates all entities and calculates totals automatically. Purchases are immutable
after creation; use deletion to void transactions.

Examples
--------
Common endpoint patterns::

    GET /api/purchases
    GET /api/purchases/{purchase_id}
    POST /api/purchases
    DELETE /api/purchases/{purchase_id}
    GET /api/purchases/customer/{customer_id}/history
    GET /api/purchases/supermarket/{supermarket_id}/transactions
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.models import get_db
from app.schemas import (
    PurchaseCreate,
    PurchaseResponse,
    PurchaseListResponse,
)
from app.services import PurchaseService

router = APIRouter(prefix="/purchases", tags=["purchases"])


def get_purchase_service(db: Session = Depends(get_db)) -> PurchaseService:
    """
    Dependency to get purchase service instance.

    FastAPI dependency that provides a PurchaseService instance configured with
    the current database session.

    Parameters
    ----------
    db : Session
        SQLAlchemy database session provided by FastAPI dependency injection.

    Returns
    -------
    PurchaseService
        A service instance ready to execute purchase operations.

    Examples
    --------
    This dependency is used internally in endpoint handlers::

        @router.get("/purchases")
        def list_purchases(service: PurchaseService = Depends(get_purchase_service)):
            return service.list_purchases()
    """
    return PurchaseService(db)


@router.get("", response_model=PurchaseListResponse)
def list_purchases(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    supermarket_id: Optional[int] = Query(None, description="Filter by supermarket"),
    customer_id: Optional[int] = Query(None, description="Filter by customer"),
    start_date: Optional[datetime] = Query(None, description="Filter from date"),
    end_date: Optional[datetime] = Query(None, description="Filter to date"),
    service: PurchaseService = Depends(get_purchase_service),
):
    """
    List all purchases with pagination and optional filtering.

    Retrieves a paginated list of purchases with comprehensive filtering options.
    Results are ordered by timestamp (newest first).

    Parameters
    ----------
    skip : int, default=0
        Number of records to skip for pagination. Range: >= 0.
    limit : int, default=100
        Maximum records to return per page. Range: 1-1000.
    supermarket_id : int, optional
        Filter by specific supermarket location.
    customer_id : int, optional
        Filter by specific customer.
    start_date : datetime, optional
        Filter purchases from this date (ISO 8601 format, inclusive).
    end_date : datetime, optional
        Filter purchases up to this date (ISO 8601 format, inclusive).
    service : PurchaseService
        Injected purchase service instance.

    Returns
    -------
    PurchaseListResponse
        Paginated list response containing:
        - total : int - Total matching purchases (before pagination)
        - skip : int - Number of skipped records
        - limit : int - Maximum records requested
        - items : list[Purchase] - Purchase records for this page

    Notes
    -----
    Filters can be combined. Date range is inclusive on both ends.

    Examples
    --------
    To list all purchases::

        GET /api/purchases

    To list with custom pagination::

        GET /api/purchases?skip=50&limit=25

    To filter by customer::

        GET /api/purchases?customer_id=10

    To filter by supermarket and date range::

        GET /api/purchases?supermarket_id=1&start_date=2024-01-01T00:00:00&end_date=2024-01-31T23:59:59

    Response::

        {
            "total": 1200,
            "skip": 0,
            "limit": 100,
            "items": [
                {
                    "id": 1,
                    "supermarket_id": 1,
                    "customer_id": 5,
                    "timestamp": "2025-01-10T15:30:00",
                    "total_amount": "45.99",
                    "created_at": "2025-01-10T15:30:00",
                    "items": [...]
                },
                ...
            ]
        }
    """
    purchases, total = service.list_purchases(
        skip=skip,
        limit=limit,
        supermarket_id=supermarket_id,
        customer_id=customer_id,
        start_date=start_date,
        end_date=end_date,
    )

    return PurchaseListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=purchases,
    )


@router.get("/{purchase_id}", response_model=PurchaseResponse)
def get_purchase(
    purchase_id: int,
    service: PurchaseService = Depends(get_purchase_service),
):
    """
    Get a purchase by ID with all items.

    Retrieves a complete purchase transaction with all items and product details.

    Parameters
    ----------
    purchase_id : int
        The internal ID of the purchase to retrieve.
    service : PurchaseService
        Injected purchase service instance.

    Returns
    -------
    PurchaseResponse
        Purchase object with all items and product information.

    Raises
    ------
    404 Not Found
        If purchase with given ID does not exist.

    Examples
    --------
    To fetch purchase details::

        GET /api/purchases/100

    Response::

        {
            "id": 100,
            "supermarket_id": 1,
            "customer_id": 5,
            "timestamp": "2025-01-10T15:30:00",
            "total_amount": "42.00",
            "created_at": "2025-01-10T15:30:00",
            "items": [
                {
                    "id": 250,
                    "purchase_id": 100,
                    "product_id": 42,
                    "quantity": 1,
                    "unit_price": "3.99",
                    "subtotal": "3.99",
                    "product_name": "fresh bread"
                },
                {
                    "id": 251,
                    "purchase_id": 100,
                    "product_id": 10,
                    "quantity": 1,
                    "unit_price": "38.01",
                    "subtotal": "38.01",
                    "product_name": "milk"
                }
            ]
        }
    """
    purchase = service.get_purchase_with_items(purchase_id)
    if not purchase:
        raise HTTPException(status_code=404, detail="Purchase not found")

    return service.build_purchase_response(purchase)


@router.post("", response_model=PurchaseResponse, status_code=201)
def create_purchase(
    purchase_in: PurchaseCreate,
    service: PurchaseService = Depends(get_purchase_service),
):
    """
    Create a new purchase transaction.

    Simulates a complete cash register transaction with comprehensive validation
    and automatic price calculation. Validates all entities and creates purchase
    with items atomically.

    Parameters
    ----------
    purchase_in : PurchaseCreate
        Purchase creation data containing:
        - supermarket_id : int - Location of purchase
        - customer_id : int - Customer making the purchase
        - items : list[PurchaseItemCreate] - Items being purchased
        - timestamp : datetime, optional - Transaction time (defaults to now)

    Returns
    -------
    PurchaseResponse
        Complete purchase response with all items, calculated totals, and
        product details.

    Raises
    ------
    404 Not Found
        If supermarket, customer, or products not found.
    400 Bad Request
        If validation fails or no items provided.
    422 Unprocessable Entity
        If request body validation fails.

    Notes
    -----
    - Unit prices are fetched from current product records
    - Totals are calculated automatically
    - Timestamp defaults to current UTC time
    - Transaction is atomic; all or nothing
    - Each item can only have quantity of 1 (one unit per product per purchase)

    Examples
    --------
    To create a new purchase::

        POST /api/purchases
        {
            "supermarket_id": 1,
            "customer_id": 5,
            "items": [
                {
                    "product_id": 42,
                    "quantity": 1
                },
                {
                    "product_id": 10,
                    "quantity": 1
                }
            ]
        }

    Response (201 Created)::

        {
            "id": 100,
            "supermarket_id": 1,
            "customer_id": 5,
            "timestamp": "2025-01-10T15:30:00Z",
            "total_amount": "42.00",
            "created_at": "2025-01-10T15:30:00",
            "items": [
                {
                    "id": 250,
                    "purchase_id": 100,
                    "product_id": 42,
                    "quantity": 1,
                    "unit_price": "3.99",
                    "subtotal": "3.99",
                    "product_name": "fresh bread"
                },
                {
                    "id": 251,
                    "purchase_id": 100,
                    "product_id": 10,
                    "quantity": 1,
                    "unit_price": "38.01",
                    "subtotal": "38.01",
                    "product_name": "milk"
                }
            ]
        }
    """
    try:
        return service.create_purchase(purchase_in)
    except ValueError as e:
        error_message = str(e)
        if "not found" in error_message.lower():
            raise HTTPException(status_code=404, detail=error_message)
        raise HTTPException(status_code=400, detail=error_message)


@router.delete("/{purchase_id}", status_code=204)
def delete_purchase(
    purchase_id: int,
    service: PurchaseService = Depends(get_purchase_service),
):
    """
    Delete a purchase and all its items.

    Permanently removes a complete transaction including all items.

    Parameters
    ----------
    purchase_id : int
        The ID of the purchase to delete.

    Raises
    ------
    404 Not Found
        If purchase with given ID does not exist.

    Returns
    -------
    None
        No content returned on successful deletion (status 204).

    Examples
    --------
    To delete a purchase::

        DELETE /api/purchases/100

    Response (204 No Content)::

        (empty response body)
    """
    if not service.delete_purchase(purchase_id):
        raise HTTPException(status_code=404, detail="Purchase not found")
    return None


@router.get("/customer/{customer_id}/history", response_model=PurchaseListResponse)
def get_customer_purchase_history(
    customer_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    service: PurchaseService = Depends(get_purchase_service),
):
    """
    Get purchase history for a specific customer.

    Retrieves all purchases made by a customer with pagination, ordered by
    timestamp (newest first).

    Parameters
    ----------
    customer_id : int
        The customer ID to fetch history for.
    skip : int, default=0
        Number of records to skip for pagination.
    limit : int, default=100
        Maximum records to return per page. Range: 1-1000.
    service : PurchaseService
        Injected purchase service instance.

    Returns
    -------
    PurchaseListResponse
        Paginated list response containing:
        - total : int - Total purchases by this customer
        - skip : int - Number of skipped records
        - limit : int - Maximum records requested
        - items : list[Purchase] - Purchase records for this page

    Raises
    ------
    404 Not Found
        If customer does not exist.

    Examples
    --------
    To fetch customer purchase history::

        GET /api/purchases/customer/5/history

    To fetch with pagination::

        GET /api/purchases/customer/5/history?skip=10&limit=25

    Response::

        {
            "total": 15,
            "skip": 0,
            "limit": 100,
            "items": [
                {
                    "id": 100,
                    "supermarket_id": 1,
                    "customer_id": 5,
                    "timestamp": "2025-01-10T15:30:00",
                    "total_amount": "45.99",
                    "created_at": "2025-01-10T15:30:00",
                    "items": [...]
                },
                ...
            ]
        }
    """
    purchases, total, customer_exists = service.get_customer_purchase_history(
        customer_id=customer_id, skip=skip, limit=limit
    )

    if not customer_exists:
        raise HTTPException(status_code=404, detail="Customer not found")

    return PurchaseListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=purchases,
    )


@router.get("/supermarket/{supermarket_id}/transactions", response_model=PurchaseListResponse)
def get_supermarket_transactions(
    supermarket_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    service: PurchaseService = Depends(get_purchase_service),
):
    """
    Get all transactions for a specific supermarket.

    Retrieves all purchases at a location with optional date filtering and
    pagination, ordered by timestamp (newest first).

    Parameters
    ----------
    supermarket_id : int
        The supermarket location ID.
    skip : int, default=0
        Number of records to skip for pagination.
    limit : int, default=100
        Maximum records to return per page. Range: 1-1000.
    start_date : datetime, optional
        Filter transactions from this date (ISO 8601 format, inclusive).
    end_date : datetime, optional
        Filter transactions up to this date (ISO 8601 format, inclusive).
    service : PurchaseService
        Injected purchase service instance.

    Returns
    -------
    PurchaseListResponse
        Paginated list response containing:
        - total : int - Total transactions at this location
        - skip : int - Number of skipped records
        - limit : int - Maximum records requested
        - items : list[Purchase] - Purchase records for this page

    Raises
    ------
    404 Not Found
        If supermarket does not exist.

    Examples
    --------
    To fetch supermarket transactions::

        GET /api/purchases/supermarket/1/transactions

    To fetch transactions for a date range::

        GET /api/purchases/supermarket/1/transactions?start_date=2024-01-01T00:00:00&end_date=2024-01-31T23:59:59

    Response::

        {
            "total": 450,
            "skip": 0,
            "limit": 100,
            "items": [
                {
                    "id": 100,
                    "supermarket_id": 1,
                    "customer_id": 5,
                    "timestamp": "2025-01-10T15:30:00",
                    "total_amount": "45.99",
                    "created_at": "2025-01-10T15:30:00",
                    "items": [...]
                },
                ...
            ]
        }
    """
    purchases, total, supermarket_exists = service.get_supermarket_transactions(
        supermarket_id=supermarket_id,
        skip=skip,
        limit=limit,
        start_date=start_date,
        end_date=end_date,
    )

    if not supermarket_exists:
        raise HTTPException(status_code=404, detail="Supermarket not found")

    return PurchaseListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=purchases,
    )
