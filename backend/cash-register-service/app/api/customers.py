"""
Customers API Router

Provides endpoints for customer management including creation, listing, lookup,
updates, and deletion. Supports both identified customers with email and UUID,
and anonymous customers for one-off transactions.

Features
--------
- Customer CRUD operations
- Lookup by internal ID, UUID, or email
- Pagination and search functionality
- Anonymous customer generation

Notes
-----
All endpoints require a database session via dependency injection. Email addresses
must be unique if provided. UUIDs are auto-generated if not provided.

Examples
--------
Common endpoint patterns::

    GET /api/customers
    GET /api/customers/{customer_id}
    GET /api/customers/by-uuid/{user_id}
    POST /api/customers
    POST /api/customers/new
    PUT /api/customers/{customer_id}
    DELETE /api/customers/{customer_id}
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID

from app.models import get_db
from app.schemas import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse,
    CustomerListResponse,
)
from app.services import CustomerService

router = APIRouter(prefix="/customers", tags=["customers"])


def get_customer_service(db: Session = Depends(get_db)) -> CustomerService:
    """
    Dependency to get customer service instance.

    FastAPI dependency that provides a CustomerService instance configured with
    the current database session.

    Parameters
    ----------
    db : Session
        SQLAlchemy database session provided by FastAPI dependency injection.

    Returns
    -------
    CustomerService
        A service instance ready to execute customer operations.

    Examples
    --------
    This dependency is used internally in endpoint handlers::

        @router.get("/customers")
        def list_customers(service: CustomerService = Depends(get_customer_service)):
            return service.list_customers()
    """
    return CustomerService(db)


@router.get("", response_model=CustomerListResponse)
def list_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by name or email"),
    service: CustomerService = Depends(get_customer_service),
):
    """
    List all customers with pagination and optional search.

    Retrieves a paginated list of all customers with optional text search
    across first name, last name, and email fields.

    Parameters
    ----------
    skip : int, default=0
        Number of records to skip for pagination. Range: >= 0.
    limit : int, default=100
        Maximum records to return per page. Range: 1-1000.
    search : str, optional
        Search string to filter customers by name or email (case-insensitive).
    service : CustomerService
        Injected customer service instance.

    Returns
    -------
    CustomerListResponse
        Paginated list response containing:
        - total : int - Total matching customers (before pagination)
        - skip : int - Number of skipped records
        - limit : int - Maximum records requested
        - items : list[Customer] - Customer records for this page

    Examples
    --------
    To list all customers::

        GET /api/customers

    To list with custom pagination::

        GET /api/customers?skip=20&limit=50

    To search for customers::

        GET /api/customers?search=john

    Response::

        {
            "total": 150,
            "skip": 0,
            "limit": 100,
            "items": [
                {
                    "id": 1,
                    "user_id": "123e4567-e89b-12d3-a456-426614174000",
                    "first_name": "John",
                    "last_name": "Doe",
                    "email": "john@example.com",
                    "phone": "555-1234",
                    "created_at": "2025-01-08T10:00:00",
                    "updated_at": "2025-01-08T10:00:00"
                },
                ...
            ]
        }
    """
    customers, total = service.list_customers(skip=skip, limit=limit, search=search)

    return CustomerListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=customers,
    )


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: int,
    service: CustomerService = Depends(get_customer_service),
):
    """
    Get a customer by ID.

    Retrieves a single customer's complete information by their internal ID.

    Parameters
    ----------
    customer_id : int
        The internal ID of the customer to retrieve.
    service : CustomerService
        Injected customer service instance.

    Returns
    -------
    CustomerResponse
        Customer object with all fields.

    Raises
    ------
    404 Not Found
        If customer with given ID does not exist.

    Examples
    --------
    To fetch customer details::

        GET /api/customers/42

    Response::

        {
            "id": 42,
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "jane@example.com",
            "phone": "555-5678",
            "created_at": "2025-01-08T10:00:00",
            "updated_at": "2025-01-08T10:00:00"
        }
    """
    customer = service.get_customer_by_id(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.get("/by-uuid/{user_id}", response_model=CustomerResponse)
def get_customer_by_uuid(
    user_id: UUID,
    service: CustomerService = Depends(get_customer_service),
):
    """
    Get a customer by their UUID.

    Retrieves a customer using their universally unique identifier (UUID).

    Parameters
    ----------
    user_id : UUID
        The UUID of the customer (format: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx).
    service : CustomerService
        Injected customer service instance.

    Returns
    -------
    CustomerResponse
        Customer object with all fields.

    Raises
    ------
    404 Not Found
        If customer with given UUID does not exist.

    Examples
    --------
    To fetch customer by UUID::

        GET /api/customers/by-uuid/123e4567-e89b-12d3-a456-426614174000

    Response::

        {
            "id": 42,
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "jane@example.com",
            "phone": "555-5678",
            "created_at": "2025-01-08T10:00:00",
            "updated_at": "2025-01-08T10:00:00"
        }
    """
    customer = service.get_customer_by_uuid(user_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.post("", response_model=CustomerResponse, status_code=201)
def create_customer(
    customer_in: CustomerCreate,
    service: CustomerService = Depends(get_customer_service),
):
    """
    Create a new customer.

    Creates a new customer record with optional UUID generation. If user_id is not
    provided, a new UUID is automatically generated.

    Parameters
    ----------
    customer_in : CustomerCreate
        Customer creation data:
        - first_name : str
        - last_name : str
        - email : str, optional - Must be unique if provided
        - phone : str, optional
        - user_id : UUID, optional - Auto-generated if not provided

    Returns
    -------
    CustomerResponse
        The created customer object with generated ID and UUID.

    Raises
    ------
    400 Bad Request
        If UUID or email already exists.
    422 Unprocessable Entity
        If request body validation fails.

    Examples
    --------
    To create a new customer::

        POST /api/customers
        {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "phone": "555-1234"
        }

    Response (201 Created)::

        {
            "id": 1,
            "user_id": "550e8400-e29b-41d4-a716-446655440000",
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "phone": "555-1234",
            "created_at": "2025-01-10T10:00:00",
            "updated_at": "2025-01-10T10:00:00"
        }
    """
    try:
        customer = service.create_customer(customer_in)
        return customer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/new", response_model=CustomerResponse, status_code=201)
def create_new_customer(
    service: CustomerService = Depends(get_customer_service),
):
    """
    Create a new anonymous customer with auto-generated UUID.

    Creates a minimal customer record for one-off purchases without collecting
    customer information. Useful for anonymous/cash transactions.

    Returns
    -------
    CustomerResponse
        A new anonymous customer with UUID and minimal data.

    Examples
    --------
    To create an anonymous customer::

        POST /api/customers/new

    Response (201 Created)::

        {
            "id": 2,
            "user_id": "650e8400-e29b-41d4-a716-446655440001",
            "first_name": null,
            "last_name": null,
            "email": null,
            "phone": null,
            "created_at": "2025-01-10T10:05:00",
            "updated_at": "2025-01-10T10:05:00"
        }
    """
    return service.create_anonymous_customer()


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int,
    customer_in: CustomerUpdate,
    service: CustomerService = Depends(get_customer_service),
):
    """
    Update a customer.

    Updates one or more customer fields. Only provided fields are updated (partial updates).

    Parameters
    ----------
    customer_id : int
        The ID of the customer to update.
    customer_in : CustomerUpdate
        Update data with fields to change. All fields are optional.

    Returns
    -------
    CustomerResponse
        The updated customer object.

    Raises
    ------
    404 Not Found
        If customer with given ID does not exist.
    400 Bad Request
        If email already exists for another customer.

    Examples
    --------
    To update a customer's email::

        PUT /api/customers/42
        {
            "email": "newemail@example.com"
        }

    Response::

        {
            "id": 42,
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "newemail@example.com",
            "phone": "555-5678",
            "created_at": "2025-01-08T10:00:00",
            "updated_at": "2025-01-10T15:30:00"
        }
    """
    try:
        customer = service.update_customer(customer_id, customer_in)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return customer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{customer_id}", status_code=204)
def delete_customer(
    customer_id: int,
    service: CustomerService = Depends(get_customer_service),
):
    """
    Delete a customer.

    Permanently removes a customer from the database.

    Parameters
    ----------
    customer_id : int
        The ID of the customer to delete.

    Raises
    ------
    404 Not Found
        If customer with given ID does not exist.

    Returns
    -------
    None
        No content returned on successful deletion (status 204).

    Examples
    --------
    To delete a customer::

        DELETE /api/customers/42

    Response (204 No Content)::

        (empty response body)
    """
    if not service.delete_customer(customer_id):
        raise HTTPException(status_code=404, detail="Customer not found")
    return None

