"""
Unit tests for Customer Service.
"""
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import uuid

from app.services.customer_service import CustomerService
from app.schemas import CustomerCreate, CustomerUpdate
from shared.models import Customer


class TestCustomerServiceList:
    """Test suite for customer listing operations."""

    def test_list_customers_empty(self, db_session):
        """Test listing customers when none exist."""
        service = CustomerService(db_session)
        customers, total = service.list_customers()

        assert customers == []
        assert total == 0

    def test_list_customers_with_data(self, db_session, sample_customer):
        """Test listing customers with existing data."""
        service = CustomerService(db_session)
        customers, total = service.list_customers()

        assert total == 1
        assert len(customers) == 1
        assert customers[0].first_name == "John"

    def test_list_customers_pagination(self, db_session):
        """Test customer listing with pagination."""
        # Create multiple customers
        for i in range(5):
            customer = Customer(
                user_id=uuid.uuid4(),
                first_name=f"Customer{i}",
                last_name=f"Test{i}"
            )
            db_session.add(customer)
        db_session.commit()

        service = CustomerService(db_session)

        # Get first page
        customers, total = service.list_customers(skip=0, limit=2)
        assert total == 5
        assert len(customers) == 2

        # Get second page
        customers, total = service.list_customers(skip=2, limit=2)
        assert total == 5
        assert len(customers) == 2

    def test_list_customers_search_by_first_name(self, db_session, sample_customer):
        """Test customer search by first name."""
        service = CustomerService(db_session)
        customers, total = service.list_customers(search="John")

        assert total == 1
        assert customers[0].first_name == "John"

    def test_list_customers_search_by_email(self, db_session, sample_customer):
        """Test customer search by email."""
        service = CustomerService(db_session)
        customers, total = service.list_customers(search="john.doe")

        assert total == 1

    def test_list_customers_search_no_match(self, db_session, sample_customer):
        """Test customer search with no matching results."""
        service = CustomerService(db_session)
        customers, total = service.list_customers(search="nonexistent")

        assert total == 0
        assert customers == []


class TestCustomerServiceGet:
    """Test suite for customer retrieval operations."""

    def test_get_customer_by_id(self, db_session, sample_customer):
        """Test getting customer by internal ID."""
        service = CustomerService(db_session)
        customer = service.get_customer_by_id(sample_customer.id)

        assert customer is not None
        assert customer.first_name == "John"

    def test_get_customer_by_id_not_found(self, db_session):
        """Test getting non-existent customer by ID."""
        service = CustomerService(db_session)
        customer = service.get_customer_by_id(999)

        assert customer is None

    def test_get_customer_by_uuid(self, db_session, sample_customer):
        """Test getting customer by UUID."""
        service = CustomerService(db_session)
        customer = service.get_customer_by_uuid(sample_customer.user_id)

        assert customer is not None
        assert customer.first_name == "John"

    def test_get_customer_by_uuid_not_found(self, db_session):
        """Test getting non-existent customer by UUID."""
        service = CustomerService(db_session)
        customer = service.get_customer_by_uuid(uuid.uuid4())

        assert customer is None

    def test_get_customer_by_email(self, db_session, sample_customer):
        """Test getting customer by email."""
        service = CustomerService(db_session)
        customer = service.get_customer_by_email("john.doe@example.com")

        assert customer is not None
        assert customer.first_name == "John"

    def test_get_customer_by_email_not_found(self, db_session):
        """Test getting non-existent customer by email."""
        service = CustomerService(db_session)
        customer = service.get_customer_by_email("nonexistent@example.com")

        assert customer is None


class TestCustomerServiceCreate:
    """Test suite for customer creation operations."""

    def test_create_customer_with_all_fields(self, db_session):
        """Test creating a customer with all fields."""
        service = CustomerService(db_session)
        customer_in = CustomerCreate(
            first_name="Jane",
            last_name="Smith",
            email="jane.smith@example.com",
            phone="555-1234"
        )

        customer = service.create_customer(customer_in)

        assert customer.first_name == "Jane"
        assert customer.last_name == "Smith"
        assert customer.email == "jane.smith@example.com"
        assert customer.phone == "555-1234"
        assert customer.user_id is not None

    def test_create_customer_with_provided_uuid(self, db_session):
        """Test creating a customer with provided UUID."""
        service = CustomerService(db_session)
        user_id = uuid.uuid4()
        customer_in = CustomerCreate(
            user_id=user_id,
            first_name="Custom"
        )

        customer = service.create_customer(customer_in)

        assert customer.user_id == user_id

    def test_create_customer_minimal(self, db_session):
        """Test creating a customer with minimal data."""
        service = CustomerService(db_session)
        customer_in = CustomerCreate()

        customer = service.create_customer(customer_in)

        assert customer.user_id is not None
        assert customer.first_name is None
        assert customer.last_name is None

    def test_create_customer_duplicate_uuid(self, db_session, sample_customer):
        """Test creating customer with duplicate UUID."""
        service = CustomerService(db_session)
        customer_in = CustomerCreate(
            user_id=sample_customer.user_id,
            first_name="Duplicate"
        )

        with pytest.raises(ValueError) as exc_info:
            service.create_customer(customer_in)

        assert "already exists" in str(exc_info.value)

    def test_create_customer_duplicate_email(self, db_session, sample_customer):
        """Test creating customer with duplicate email."""
        service = CustomerService(db_session)
        customer_in = CustomerCreate(
            first_name="Another",
            email="john.doe@example.com"
        )

        with pytest.raises(ValueError) as exc_info:
            service.create_customer(customer_in)

        assert "already exists" in str(exc_info.value)

    def test_create_anonymous_customer(self, db_session):
        """Test creating an anonymous customer."""
        service = CustomerService(db_session)
        customer = service.create_anonymous_customer()

        assert customer.user_id is not None
        assert customer.first_name is None
        assert customer.last_name is None


class TestCustomerServiceUpdate:
    """Test suite for customer update operations."""

    def test_update_customer(self, db_session, sample_customer):
        """Test updating a customer."""
        service = CustomerService(db_session)
        update_data = CustomerUpdate(
            first_name="Johnny",
            phone="555-9999"
        )

        updated = service.update_customer(sample_customer.id, update_data)

        assert updated.first_name == "Johnny"
        assert updated.phone == "555-9999"
        assert updated.last_name == "Doe"  # Unchanged

    def test_update_customer_not_found(self, db_session):
        """Test updating non-existent customer."""
        service = CustomerService(db_session)
        update_data = CustomerUpdate(first_name="Test")

        result = service.update_customer(999, update_data)

        assert result is None

    def test_update_customer_duplicate_email(self, db_session, sample_customer):
        """Test updating customer to duplicate email."""
        # Create another customer
        other = Customer(
            user_id=uuid.uuid4(),
            first_name="Other",
            email="other@example.com"
        )
        db_session.add(other)
        db_session.commit()

        service = CustomerService(db_session)
        update_data = CustomerUpdate(email="john.doe@example.com")

        with pytest.raises(ValueError) as exc_info:
            service.update_customer(other.id, update_data)

        assert "already exists" in str(exc_info.value)


class TestCustomerServiceDelete:
    """Test suite for customer delete operations."""

    def test_delete_customer(self, db_session, sample_customer):
        """Test deleting a customer."""
        service = CustomerService(db_session)
        result = service.delete_customer(sample_customer.id)

        assert result is True

        # Verify deletion
        customer = service.get_customer_by_id(sample_customer.id)
        assert customer is None

    def test_delete_customer_not_found(self, db_session):
        """Test deleting non-existent customer."""
        service = CustomerService(db_session)
        result = service.delete_customer(999)

        assert result is False


class TestCustomerServiceHelpers:
    """Test suite for customer service helper methods."""

    def test_check_uuid_exists_true(self, db_session, sample_customer):
        """Test checking if UUID exists when it does."""
        service = CustomerService(db_session)
        assert service.check_uuid_exists(sample_customer.user_id) is True

    def test_check_uuid_exists_false(self, db_session):
        """Test checking if UUID exists when it doesn't."""
        service = CustomerService(db_session)
        assert service.check_uuid_exists(uuid.uuid4()) is False

    def test_check_email_exists_true(self, db_session, sample_customer):
        """Test checking if email exists when it does."""
        service = CustomerService(db_session)
        assert service.check_email_exists("john.doe@example.com") is True

    def test_check_email_exists_false(self, db_session):
        """Test checking if email exists when it doesn't."""
        service = CustomerService(db_session)
        assert service.check_email_exists("nonexistent@example.com") is False

    def test_check_email_exists_exclude_id(self, db_session, sample_customer):
        """Test checking email exists with exclusion."""
        service = CustomerService(db_session)
        # Should return False when excluding the customer's own ID
        assert service.check_email_exists(
            "john.doe@example.com",
            exclude_id=sample_customer.id
        ) is False

