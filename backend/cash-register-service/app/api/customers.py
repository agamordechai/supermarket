"""
Customers API Router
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
    """Dependency to get customer service instance."""
    return CustomerService(db)


@router.get("", response_model=CustomerListResponse)
def list_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by name or email"),
    service: CustomerService = Depends(get_customer_service),
):
    """List all customers with pagination and optional search."""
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
    """Get a customer by ID."""
    customer = service.get_customer_by_id(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.get("/by-uuid/{user_id}", response_model=CustomerResponse)
def get_customer_by_uuid(
    user_id: UUID,
    service: CustomerService = Depends(get_customer_service),
):
    """Get a customer by their UUID."""
    customer = service.get_customer_by_uuid(user_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.post("", response_model=CustomerResponse, status_code=201)
def create_customer(
    customer_in: CustomerCreate,
    service: CustomerService = Depends(get_customer_service),
):
    """Create a new customer. If user_id not provided, generates a new UUID."""
    try:
        customer = service.create_customer(customer_in)
        return customer
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/new", response_model=CustomerResponse, status_code=201)
def create_new_customer(
    service: CustomerService = Depends(get_customer_service),
):
    """Create a new anonymous customer with auto-generated UUID."""
    return service.create_anonymous_customer()


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int,
    customer_in: CustomerUpdate,
    service: CustomerService = Depends(get_customer_service),
):
    """Update a customer."""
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
    """Delete a customer."""
    if not service.delete_customer(customer_id):
        raise HTTPException(status_code=404, detail="Customer not found")
    return None

