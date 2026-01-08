"""
Customer Service - Business Logic Layer
"""
from typing import Optional
from uuid import UUID
import uuid as uuid_module

from sqlalchemy.orm import Session

from app.models import Customer
from app.schemas import CustomerCreate, CustomerUpdate


class CustomerService:
    """Service class for customer-related business logic."""

    def __init__(self, db: Session):
        self.db = db

    def list_customers(
        self,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
    ) -> tuple[list[Customer], int]:
        """
        List customers with pagination and optional search.

        Returns:
            Tuple of (customers list, total count)
        """
        query = self.db.query(Customer)

        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                (Customer.first_name.ilike(search_pattern)) |
                (Customer.last_name.ilike(search_pattern)) |
                (Customer.email.ilike(search_pattern))
            )

        total = query.count()
        customers = query.offset(skip).limit(limit).all()
        return customers, total

    def get_customer_by_id(self, customer_id: int) -> Optional[Customer]:
        """Get a customer by their internal ID."""
        return self.db.query(Customer).filter(Customer.id == customer_id).first()

    def get_customer_by_uuid(self, user_id: UUID) -> Optional[Customer]:
        """Get a customer by their UUID."""
        return self.db.query(Customer).filter(Customer.user_id == user_id).first()

    def get_customer_by_email(self, email: str) -> Optional[Customer]:
        """Get a customer by their email."""
        return self.db.query(Customer).filter(Customer.email == email).first()

    def check_uuid_exists(self, user_id: UUID) -> bool:
        """Check if a customer with the given UUID exists."""
        return self.db.query(Customer).filter(Customer.user_id == user_id).first() is not None

    def check_email_exists(self, email: str, exclude_id: Optional[int] = None) -> bool:
        """Check if a customer with the given email exists."""
        query = self.db.query(Customer).filter(Customer.email == email)
        if exclude_id is not None:
            query = query.filter(Customer.id != exclude_id)
        return query.first() is not None

    def create_customer(self, customer_in: CustomerCreate) -> Customer:
        """
        Create a new customer.

        Args:
            customer_in: Customer creation data

        Returns:
            The created customer

        Raises:
            ValueError: If UUID or email already exists
        """
        # Generate UUID if not provided
        user_id = customer_in.user_id or uuid_module.uuid4()

        # Check if UUID already exists
        if self.check_uuid_exists(user_id):
            raise ValueError(f"Customer with UUID '{user_id}' already exists")

        # Check email uniqueness if provided
        if customer_in.email and self.check_email_exists(customer_in.email):
            raise ValueError(f"Customer with email '{customer_in.email}' already exists")

        customer = Customer(
            user_id=user_id,
            first_name=customer_in.first_name,
            last_name=customer_in.last_name,
            email=customer_in.email,
            phone=customer_in.phone,
        )
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def create_anonymous_customer(self) -> Customer:
        """Create a new anonymous customer with auto-generated UUID."""
        customer = Customer(user_id=uuid_module.uuid4())
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def update_customer(
        self,
        customer_id: int,
        customer_in: CustomerUpdate,
    ) -> Optional[Customer]:
        """
        Update an existing customer.

        Args:
            customer_id: The customer's internal ID
            customer_in: Update data

        Returns:
            The updated customer or None if not found

        Raises:
            ValueError: If email already exists for another customer
        """
        customer = self.get_customer_by_id(customer_id)
        if not customer:
            return None

        update_data = customer_in.model_dump(exclude_unset=True)

        # Check email uniqueness if updating email
        if "email" in update_data and update_data["email"]:
            if self.check_email_exists(update_data["email"], exclude_id=customer_id):
                raise ValueError(f"Customer with email '{update_data['email']}' already exists")

        for field, value in update_data.items():
            setattr(customer, field, value)

        self.db.commit()
        self.db.refresh(customer)
        return customer

    def delete_customer(self, customer_id: int) -> bool:
        """
        Delete a customer.

        Returns:
            True if deleted, False if not found
        """
        customer = self.get_customer_by_id(customer_id)
        if not customer:
            return False

        self.db.delete(customer)
        self.db.commit()
        return True

