"""
Customer Service - Business Logic Layer
"""
import logging
from typing import Optional
from uuid import UUID
import uuid as uuid_module

from sqlalchemy.orm import Session

from app.models import Customer
from app.schemas import CustomerCreate, CustomerUpdate

# Setup logger for this module
logger = logging.getLogger("cash-register-service.services.customer")


class CustomerService:
    """
    Service class for customer-related business logic.

    Provides CRUD operations and customer management functionality for the cash register
    system. Handles customer creation with UUID generation, email validation, and customer
    lookup operations.

    Parameters
    ----------
    db : Session
        SQLAlchemy database session for executing queries.

    Attributes
    ----------
    db : Session
        The database session used for all database operations.

    Notes
    -----
    Customer UUIDs are required for identification and must be unique. Email addresses
    are optional but must be unique if provided. All operations include data validation
    and error handling for constraint violations.

    Examples
    --------
    >>> from sqlalchemy.orm import Session
    >>> service = CustomerService(db)
    >>> customer = service.create_customer(customer_in)
    >>> customers, total = service.list_customers(skip=0, limit=100)
    """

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

        Retrieves a paginated list of customers with optional text search across
        first name, last name, and email fields.

        Parameters
        ----------
        skip : int, default=0
            Number of records to skip for pagination (offset).
        limit : int, default=100
            Maximum number of records to return per page.
        search : str, optional
            Search string to filter customers by first name, last name, or email
            (case-insensitive partial matching).

        Returns
        -------
        tuple[list[Customer], int]
            A tuple containing:
            - List of Customer objects matching the criteria
            - Total count of customers (before pagination)

        Notes
        -----
        Search performs case-insensitive partial matching on first_name, last_name,
        and email fields. Total count represents all matching records regardless
        of pagination parameters.

        Examples
        --------
        >>> service = CustomerService(db)
        >>> customers, total = service.list_customers(skip=0, limit=20)
        >>> customers_named_john, total = service.list_customers(search="john")
        """
        logger.debug(f"Listing customers: skip={skip}, limit={limit}, search={search}")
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
        logger.info(f"Retrieved {len(customers)} customers (total: {total})")
        return customers, total

    def get_customer_by_id(self, customer_id: int) -> Optional[Customer]:
        """
        Get a customer by their internal ID.

        Parameters
        ----------
        customer_id : int
            The internal database ID of the customer.

        Returns
        -------
        Customer or None
            The Customer object if found, None otherwise.

        Examples
        --------
        >>> customer = service.get_customer_by_id(42)
        >>> if customer:
        ...     print(f"Found: {customer.first_name} {customer.last_name}")
        """
        return self.db.query(Customer).filter(Customer.id == customer_id).first()

    def get_customer_by_uuid(self, user_id: UUID) -> Optional[Customer]:
        """
        Get a customer by their UUID.

        Parameters
        ----------
        user_id : UUID
            The unique UUID identifier of the customer.

        Returns
        -------
        Customer or None
            The Customer object if found, None otherwise.

        Examples
        --------
        >>> from uuid import UUID
        >>> user_id = UUID('123e4567-e89b-12d3-a456-426614174000')
        >>> customer = service.get_customer_by_uuid(user_id)
        """
        return self.db.query(Customer).filter(Customer.user_id == user_id).first()

    def get_customer_by_email(self, email: str) -> Optional[Customer]:
        """
        Get a customer by their email address.

        Parameters
        ----------
        email : str
            The email address of the customer.

        Returns
        -------
        Customer or None
            The Customer object if found, None otherwise.

        Notes
        -----
        Email search is exact-match and case-sensitive.

        Examples
        --------
        >>> customer = service.get_customer_by_email('john@example.com')
        """
        return self.db.query(Customer).filter(Customer.email == email).first()

    def check_uuid_exists(self, user_id: UUID) -> bool:
        """
        Check if a customer with the given UUID exists.

        Parameters
        ----------
        user_id : UUID
            The UUID to check.

        Returns
        -------
        bool
            True if a customer with this UUID exists, False otherwise.

        Examples
        --------
        >>> from uuid import uuid4
        >>> new_uuid = uuid4()
        >>> exists = service.check_uuid_exists(new_uuid)
        """
        return self.db.query(Customer).filter(Customer.user_id == user_id).first() is not None

    def check_email_exists(self, email: str, exclude_id: Optional[int] = None) -> bool:
        """
        Check if a customer with the given email exists.

        Parameters
        ----------
        email : str
            The email address to check.
        exclude_id : int, optional
            If provided, excludes the customer with this ID from the check.
            Useful for update operations to allow keeping the same email.

        Returns
        -------
        bool
            True if another customer with this email exists, False otherwise.

        Examples
        --------
        >>> exists = service.check_email_exists('john@example.com')
        >>> # When updating customer 5, check if email is unique excluding customer 5
        >>> is_unique = not service.check_email_exists('newemail@example.com', exclude_id=5)
        """
        query = self.db.query(Customer).filter(Customer.email == email)
        if exclude_id is not None:
            query = query.filter(Customer.id != exclude_id)
        return query.first() is not None

    def create_customer(self, customer_in: CustomerCreate) -> Customer:
        """
        Create a new customer.

        Creates a customer record with optional UUID generation. If no UUID is provided,
        a new one is auto-generated. Email must be unique if provided.

        Parameters
        ----------
        customer_in : CustomerCreate
            Customer creation data containing:
            - user_id : UUID, optional - Unique customer identifier (auto-generated if not provided)
            - first_name : str
            - last_name : str
            - email : str, optional - Must be unique if provided
            - phone : str, optional

        Returns
        -------
        Customer
            The created customer object with all fields populated.

        Raises
        ------
        ValueError
            If UUID already exists or if email already exists for another customer.

        Examples
        --------
        >>> from app.schemas import CustomerCreate
        >>> customer_data = CustomerCreate(
        ...     first_name='John',
        ...     last_name='Doe',
        ...     email='john@example.com'
        ... )
        >>> customer = service.create_customer(customer_data)
        """
        logger.info(f"Creating customer: first_name={customer_in.first_name}, last_name={customer_in.last_name}")

        # Generate UUID if not provided
        user_id = customer_in.user_id or uuid_module.uuid4()

        # Check if UUID already exists
        if self.check_uuid_exists(user_id):
            logger.warning(f"Customer creation failed: UUID '{user_id}' already exists")
            raise ValueError(f"Customer with UUID '{user_id}' already exists")

        # Check email uniqueness if provided
        if customer_in.email and self.check_email_exists(customer_in.email):
            logger.warning(f"Customer creation failed: email '{customer_in.email}' already exists")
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
        logger.info(f"Customer created successfully: id={customer.id}, user_id={customer.user_id}")
        return customer

    def create_anonymous_customer(self) -> Customer:
        """
        Create a new anonymous customer with auto-generated UUID.

        Creates a minimal customer record with only a UUID, useful for one-off
        purchases where customer details are not collected.

        Returns
        -------
        Customer
            A new Customer object with auto-generated UUID and minimal data.

        Examples
        --------
        >>> customer = service.create_anonymous_customer()
        >>> print(f"Anonymous customer ID: {customer.user_id}")
        """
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

        Updates one or more customer fields. Only provided fields are updated (partial updates).
        Email uniqueness is validated if email is being updated.

        Parameters
        ----------
        customer_id : int
            The internal ID of the customer to update.
        customer_in : CustomerUpdate
            Update data containing only fields to be changed.

        Returns
        -------
        Customer or None
            The updated Customer object, or None if customer not found.

        Raises
        ------
        ValueError
            If email already exists for another customer.

        Examples
        --------
        >>> from app.schemas import CustomerUpdate
        >>> update_data = CustomerUpdate(email='newemail@example.com')
        >>> updated = service.update_customer(42, update_data)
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

        Permanently removes a customer from the database.

        Parameters
        ----------
        customer_id : int
            The internal ID of the customer to delete.

        Returns
        -------
        bool
            True if customer was deleted, False if customer not found.

        Examples
        --------
        >>> deleted = service.delete_customer(42)
        >>> if deleted:
        ...     print("Customer removed")
        """
        customer = self.get_customer_by_id(customer_id)
        if not customer:
            return False

        self.db.delete(customer)
        self.db.commit()
        return True

