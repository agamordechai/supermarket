"""
Customers API Router
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
import uuid as uuid_module

from app.models import get_db, Customer
from app.schemas import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse,
    CustomerListResponse,
)

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("", response_model=CustomerListResponse)
def list_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by name or email"),
    db: Session = Depends(get_db),
):
    """List all customers with pagination and optional search."""
    query = db.query(Customer)

    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (Customer.first_name.ilike(search_pattern)) |
            (Customer.last_name.ilike(search_pattern)) |
            (Customer.email.ilike(search_pattern))
        )

    total = query.count()
    customers = query.offset(skip).limit(limit).all()

    return CustomerListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=customers,
    )


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
):
    """Get a customer by ID."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.get("/by-uuid/{user_id}", response_model=CustomerResponse)
def get_customer_by_uuid(
    user_id: UUID,
    db: Session = Depends(get_db),
):
    """Get a customer by their UUID."""
    customer = db.query(Customer).filter(Customer.user_id == user_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.post("", response_model=CustomerResponse, status_code=201)
def create_customer(
    customer_in: CustomerCreate,
    db: Session = Depends(get_db),
):
    """Create a new customer. If user_id not provided, generates a new UUID."""
    # Generate UUID if not provided
    user_id = customer_in.user_id or uuid_module.uuid4()

    # Check if UUID already exists
    existing = db.query(Customer).filter(Customer.user_id == user_id).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Customer with UUID '{user_id}' already exists"
        )

    # Check email uniqueness if provided
    if customer_in.email:
        existing_email = db.query(Customer).filter(
            Customer.email == customer_in.email
        ).first()
        if existing_email:
            raise HTTPException(
                status_code=400,
                detail=f"Customer with email '{customer_in.email}' already exists"
            )

    customer = Customer(
        user_id=user_id,
        first_name=customer_in.first_name,
        last_name=customer_in.last_name,
        email=customer_in.email,
        phone=customer_in.phone,
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


@router.post("/new", response_model=CustomerResponse, status_code=201)
def create_new_customer(db: Session = Depends(get_db)):
    """Create a new anonymous customer with auto-generated UUID."""
    customer = Customer(user_id=uuid_module.uuid4())
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int,
    customer_in: CustomerUpdate,
    db: Session = Depends(get_db),
):
    """Update a customer."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    update_data = customer_in.model_dump(exclude_unset=True)

    # Check email uniqueness if updating email
    if "email" in update_data and update_data["email"]:
        existing = db.query(Customer).filter(
            Customer.email == update_data["email"],
            Customer.id != customer_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"Customer with email '{update_data['email']}' already exists"
            )

    for field, value in update_data.items():
        setattr(customer, field, value)

    db.commit()
    db.refresh(customer)
    return customer


@router.delete("/{customer_id}", status_code=204)
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
):
    """Delete a customer."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    db.delete(customer)
    db.commit()
    return None

