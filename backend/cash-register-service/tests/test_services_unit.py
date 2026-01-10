"""
Unit tests for services using mocks.
These tests isolate the service layer by mocking database interactions.
"""
import pytest
from unittest.mock import Mock
from decimal import Decimal
from datetime import datetime, timezone
import uuid

from app.services.customer_service import CustomerService
from app.services.product_service import ProductService
from app.services.purchase_service import PurchaseService
from app.services.supermarket_service import SupermarketService
from app.schemas import (
    CustomerCreate, CustomerUpdate,
    ProductCreate, ProductUpdate,
    PurchaseCreate, PurchaseItemCreate,
    SupermarketCreate, SupermarketUpdate,
)


class TestCustomerServiceUnit:
    """Unit tests for CustomerService with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = CustomerService(self.mock_db)

    def test_list_customers_calls_query(self):
        """Test that list_customers queries the database."""
        mock_query = Mock()
        mock_query.count.return_value = 0
        mock_query.offset.return_value.limit.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        customers, total = self.service.list_customers()

        self.mock_db.query.assert_called()
        assert total == 0
        assert customers == []

    def test_list_customers_with_search_applies_filter(self):
        """Test that search parameter applies filter."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 1
        mock_query.offset.return_value.limit.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        self.service.list_customers(search="test")

        mock_query.filter.assert_called()

    def test_list_customers_applies_pagination(self):
        """Test that pagination parameters are applied."""
        mock_query = Mock()
        mock_query.count.return_value = 10
        mock_offset = Mock()
        mock_query.offset.return_value = mock_offset
        mock_offset.limit.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        self.service.list_customers(skip=5, limit=10)

        mock_query.offset.assert_called_with(5)
        mock_offset.limit.assert_called_with(10)

    def test_get_customer_by_id_returns_customer(self):
        """Test getting customer by ID."""
        mock_customer = Mock()
        mock_customer.id = 1
        mock_customer.first_name = "John"

        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_customer
        self.mock_db.query.return_value = mock_query

        result = self.service.get_customer_by_id(1)

        assert result == mock_customer
        assert result.first_name == "John"

    def test_get_customer_by_id_not_found(self):
        """Test getting non-existent customer."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        result = self.service.get_customer_by_id(999)

        assert result is None

    def test_get_customer_by_uuid(self):
        """Test getting customer by UUID."""
        test_uuid = uuid.uuid4()
        mock_customer = Mock()
        mock_customer.user_id = test_uuid

        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_customer
        self.mock_db.query.return_value = mock_query

        result = self.service.get_customer_by_uuid(test_uuid)

        assert result == mock_customer

    def test_get_customer_by_email(self):
        """Test getting customer by email."""
        mock_customer = Mock()
        mock_customer.email = "test@example.com"

        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_customer
        self.mock_db.query.return_value = mock_query

        result = self.service.get_customer_by_email("test@example.com")

        assert result == mock_customer

    def test_create_customer_adds_to_db(self):
        """Test that create_customer adds customer to database."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        customer_in = CustomerCreate(
            first_name="Jane",
            last_name="Doe",
            email="jane@example.com"
        )

        self.service.create_customer(customer_in)

        self.mock_db.add.assert_called_once()
        self.mock_db.commit.assert_called_once()
        self.mock_db.refresh.assert_called_once()

    def test_create_customer_generates_uuid(self):
        """Test that create_customer generates UUID if not provided."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        customer_in = CustomerCreate(first_name="Test")

        self.service.create_customer(customer_in)

        # Verify add was called with a customer object
        call_args = self.mock_db.add.call_args
        created_customer = call_args[0][0]
        assert created_customer.user_id is not None

    def test_create_customer_duplicate_uuid_raises(self):
        """Test that duplicate UUID raises ValueError."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = Mock()  # Existing customer
        self.mock_db.query.return_value = mock_query

        customer_in = CustomerCreate(user_id=uuid.uuid4())

        with pytest.raises(ValueError) as exc_info:
            self.service.create_customer(customer_in)

        assert "already exists" in str(exc_info.value)

    def test_create_customer_duplicate_email_raises(self):
        """Test that duplicate email raises ValueError."""
        # First query for UUID returns None, second for email returns existing
        mock_query = Mock()
        mock_query.filter.return_value.first.side_effect = [None, Mock()]
        self.mock_db.query.return_value = mock_query

        customer_in = CustomerCreate(email="existing@example.com")

        with pytest.raises(ValueError) as exc_info:
            self.service.create_customer(customer_in)

        assert "already exists" in str(exc_info.value)

    def test_update_customer_commits_changes(self):
        """Test that update_customer commits changes."""
        mock_customer = Mock()
        mock_customer.id = 1

        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_customer
        self.mock_db.query.return_value = mock_query

        update_data = CustomerUpdate(first_name="Updated")
        self.service.update_customer(1, update_data)

        self.mock_db.commit.assert_called()
        self.mock_db.refresh.assert_called()

    def test_update_customer_not_found_returns_none(self):
        """Test update returns None for non-existent customer."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        result = self.service.update_customer(999, CustomerUpdate())

        assert result is None

    def test_delete_customer_removes_from_db(self):
        """Test that delete_customer removes customer."""
        mock_customer = Mock()
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_customer
        self.mock_db.query.return_value = mock_query

        result = self.service.delete_customer(1)

        assert result is True
        self.mock_db.delete.assert_called_with(mock_customer)
        self.mock_db.commit.assert_called()

    def test_delete_customer_not_found_returns_false(self):
        """Test delete returns False for non-existent customer."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        result = self.service.delete_customer(999)

        assert result is False
        self.mock_db.delete.assert_not_called()

    def test_create_anonymous_customer(self):
        """Test creating anonymous customer."""
        self.service.create_anonymous_customer()

        self.mock_db.add.assert_called_once()
        self.mock_db.commit.assert_called_once()

        created_customer = self.mock_db.add.call_args[0][0]
        assert created_customer.user_id is not None

    def test_check_uuid_exists_true(self):
        """Test check_uuid_exists returns True when exists."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = Mock()
        self.mock_db.query.return_value = mock_query

        result = self.service.check_uuid_exists(uuid.uuid4())

        assert result is True

    def test_check_uuid_exists_false(self):
        """Test check_uuid_exists returns False when not exists."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        result = self.service.check_uuid_exists(uuid.uuid4())

        assert result is False

    def test_check_email_exists_with_exclude(self):
        """Test check_email_exists with exclusion."""
        mock_query = Mock()
        mock_filter1 = Mock()
        mock_filter2 = Mock()
        mock_query.filter.return_value = mock_filter1
        mock_filter1.filter.return_value = mock_filter2
        mock_filter2.first.return_value = None
        self.mock_db.query.return_value = mock_query

        result = self.service.check_email_exists("test@example.com", exclude_id=1)

        assert result is False
        # Should have two filter calls (email and exclude_id)
        mock_query.filter.assert_called()
        mock_filter1.filter.assert_called()


class TestProductServiceUnit:
    """Unit tests for ProductService with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = ProductService(self.mock_db)

    def test_list_products_basic(self):
        """Test basic product listing."""
        mock_query = Mock()
        mock_query.count.return_value = 2
        mock_query.offset.return_value.limit.return_value.all.return_value = [Mock(), Mock()]
        self.mock_db.query.return_value = mock_query

        products, total = self.service.list_products()

        assert total == 2
        assert len(products) == 2

    def test_list_products_with_category_filter(self):
        """Test product listing with category filter."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 1
        mock_query.offset.return_value.limit.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        self.service.list_products(category="dairy")

        mock_query.filter.assert_called()

    def test_list_products_with_search(self):
        """Test product listing with search."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 1
        mock_query.offset.return_value.limit.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        self.service.list_products(search="milk")

        mock_query.filter.assert_called()

    def test_get_product_by_id(self):
        """Test getting product by ID."""
        mock_product = Mock()
        mock_product.id = 1
        mock_product.product_name = "milk"

        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_product
        self.mock_db.query.return_value = mock_query

        result = self.service.get_product_by_id(1)

        assert result == mock_product

    def test_get_product_by_name_normalizes(self):
        """Test that get_product_by_name normalizes input."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        self.service.get_product_by_name("  MILK  ")

        # Should normalize to lowercase and stripped
        mock_query.filter.assert_called()

    def test_get_products_by_ids(self):
        """Test getting multiple products by IDs."""
        mock_product1 = Mock()
        mock_product1.id = 1
        mock_product2 = Mock()
        mock_product2.id = 2

        mock_query = Mock()
        mock_query.filter.return_value.all.return_value = [mock_product1, mock_product2]
        self.mock_db.query.return_value = mock_query

        result = self.service.get_products_by_ids([1, 2])

        assert len(result) == 2
        assert 1 in result
        assert 2 in result

    def test_create_product_normalizes_name(self):
        """Test that create_product normalizes product name."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        product_in = ProductCreate(
            product_name="  MILK  ",
            unit_price=Decimal("1.50")
        )

        self.service.create_product(product_in)

        created_product = self.mock_db.add.call_args[0][0]
        assert created_product.product_name == "milk"

    def test_create_product_duplicate_raises(self):
        """Test that duplicate product name raises ValueError."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = Mock()
        self.mock_db.query.return_value = mock_query

        product_in = ProductCreate(
            product_name="existing",
            unit_price=Decimal("1.00")
        )

        with pytest.raises(ValueError) as exc_info:
            self.service.create_product(product_in)

        assert "already exists" in str(exc_info.value)

    def test_update_product_normalizes_name(self):
        """Test that update_product normalizes product name."""
        mock_product = Mock()
        mock_product.id = 1

        # Create a mock for each query call
        # First query is for get_product_by_id (returns the product)
        # Second query is for check_product_name_exists (returns None to indicate no duplicate)
        mock_query_get = Mock()
        mock_query_get.filter.return_value.first.return_value = mock_product

        mock_query_check = Mock()
        # check_product_name_exists filters and checks first() is not None
        mock_query_check.filter.return_value.filter.return_value.first.return_value = None

        self.mock_db.query.side_effect = [mock_query_get, mock_query_check]

        update_data = ProductUpdate(product_name="  NEW NAME  ")
        self.service.update_product(1, update_data)

        assert mock_product.product_name == "new name"

    def test_delete_product(self):
        """Test deleting a product."""
        mock_product = Mock()
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_product
        self.mock_db.query.return_value = mock_query

        result = self.service.delete_product(1)

        assert result is True
        self.mock_db.delete.assert_called_with(mock_product)

    def test_list_categories(self):
        """Test listing categories."""
        mock_query = Mock()
        mock_query.filter.return_value.distinct.return_value.all.return_value = [
            ("dairy",), ("bakery",), (None,)
        ]
        self.mock_db.query.return_value = mock_query

        result = self.service.list_categories()

        assert "dairy" in result
        assert "bakery" in result
        assert None not in result


class TestSupermarketServiceUnit:
    """Unit tests for SupermarketService with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = SupermarketService(self.mock_db)

    def test_list_supermarkets(self):
        """Test listing supermarkets."""
        mock_query = Mock()
        mock_query.count.return_value = 3
        mock_query.offset.return_value.limit.return_value.all.return_value = [Mock(), Mock(), Mock()]
        self.mock_db.query.return_value = mock_query

        supermarkets, total = self.service.list_supermarkets()

        assert total == 3
        assert len(supermarkets) == 3

    def test_get_supermarket_by_id(self):
        """Test getting supermarket by ID."""
        mock_sm = Mock()
        mock_sm.id = 1

        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_sm
        self.mock_db.query.return_value = mock_query

        result = self.service.get_supermarket_by_id(1)

        assert result == mock_sm

    def test_get_supermarket_by_code(self):
        """Test getting supermarket by external code."""
        mock_sm = Mock()
        mock_sm.supermarket_id = "SMKT001"

        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_sm
        self.mock_db.query.return_value = mock_query

        result = self.service.get_supermarket_by_code("SMKT001")

        assert result == mock_sm

    def test_create_supermarket(self):
        """Test creating a supermarket."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        sm_in = SupermarketCreate(
            supermarket_id="SMKT002",
            name="New Store",
            location="New Location"
        )

        self.service.create_supermarket(sm_in)

        self.mock_db.add.assert_called_once()
        self.mock_db.commit.assert_called_once()

    def test_create_supermarket_duplicate_raises(self):
        """Test that duplicate code raises ValueError."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = Mock()
        self.mock_db.query.return_value = mock_query

        sm_in = SupermarketCreate(
            supermarket_id="EXISTING",
            name="Duplicate"
        )

        with pytest.raises(ValueError) as exc_info:
            self.service.create_supermarket(sm_in)

        assert "already exists" in str(exc_info.value)

    def test_update_supermarket(self):
        """Test updating a supermarket."""
        mock_sm = Mock()
        mock_sm.id = 1
        mock_sm.name = "Old Name"

        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_sm
        self.mock_db.query.return_value = mock_query

        update_data = SupermarketUpdate(name="New Name")
        self.service.update_supermarket(1, update_data)

        assert mock_sm.name == "New Name"
        self.mock_db.commit.assert_called()

    def test_delete_supermarket(self):
        """Test deleting a supermarket."""
        mock_sm = Mock()
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_sm
        self.mock_db.query.return_value = mock_query

        result = self.service.delete_supermarket(1)

        assert result is True
        self.mock_db.delete.assert_called_with(mock_sm)


class TestPurchaseServiceUnit:
    """Unit tests for PurchaseService with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = PurchaseService(self.mock_db)

    def test_list_purchases_basic(self):
        """Test basic purchase listing."""
        mock_query = Mock()
        mock_query.count.return_value = 2
        mock_query.order_by.return_value.offset.return_value.limit.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        purchases, total = self.service.list_purchases()

        assert total == 2

    def test_list_purchases_with_filters(self):
        """Test purchase listing with filters."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 1
        mock_query.order_by.return_value.offset.return_value.limit.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        now = datetime.now(timezone.utc)
        self.service.list_purchases(
            supermarket_id=1,
            customer_id=1,
            start_date=now,
            end_date=now
        )

        # Should have multiple filter calls
        assert mock_query.filter.call_count >= 1

    def test_get_purchase_by_id(self):
        """Test getting purchase by ID."""
        mock_purchase = Mock()
        mock_purchase.id = 1

        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_purchase
        self.mock_db.query.return_value = mock_query

        result = self.service.get_purchase_by_id(1)

        assert result == mock_purchase

    def test_get_purchase_with_items_uses_joinedload(self):
        """Test that get_purchase_with_items uses joinedload."""
        mock_query = Mock()
        mock_query.options.return_value = mock_query
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        self.service.get_purchase_with_items(1)

        mock_query.options.assert_called()

    def test_create_purchase_validates_supermarket(self):
        """Test that create_purchase validates supermarket exists."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        purchase_in = PurchaseCreate(
            supermarket_id=999,
            customer_id=1,
            items=[PurchaseItemCreate(product_id=1, quantity=1)]
        )

        with pytest.raises(ValueError) as exc_info:
            self.service.create_purchase(purchase_in)

        assert "Supermarket not found" in str(exc_info.value)

    def test_create_purchase_validates_customer(self):
        """Test that create_purchase validates customer exists."""
        mock_supermarket = Mock()
        mock_query = Mock()
        # First query for supermarket succeeds, second for customer fails
        mock_query.filter.return_value.first.side_effect = [mock_supermarket, None]
        self.mock_db.query.return_value = mock_query

        purchase_in = PurchaseCreate(
            supermarket_id=1,
            customer_id=999,
            items=[PurchaseItemCreate(product_id=1, quantity=1)]
        )

        with pytest.raises(ValueError) as exc_info:
            self.service.create_purchase(purchase_in)

        assert "Customer not found" in str(exc_info.value)

    def test_create_purchase_validates_items_not_empty(self):
        """Test that create_purchase validates items are provided."""
        mock_supermarket = Mock()
        mock_customer = Mock()
        mock_query = Mock()
        mock_query.filter.return_value.first.side_effect = [mock_supermarket, mock_customer]
        self.mock_db.query.return_value = mock_query

        purchase_in = PurchaseCreate(
            supermarket_id=1,
            customer_id=1,
            items=[]
        )

        with pytest.raises(ValueError) as exc_info:
            self.service.create_purchase(purchase_in)

        assert "At least one item is required" in str(exc_info.value)

    def test_create_purchase_validates_products_exist(self):
        """Test that create_purchase validates all products exist."""
        mock_supermarket = Mock()
        mock_customer = Mock()
        mock_query = Mock()

        def side_effect_filter(*args, **kwargs):
            mock_filter = Mock()
            mock_filter.first.side_effect = [mock_supermarket, mock_customer]
            mock_filter.all.return_value = []  # No products found
            return mock_filter

        mock_query.filter.side_effect = side_effect_filter
        self.mock_db.query.return_value = mock_query

        purchase_in = PurchaseCreate(
            supermarket_id=1,
            customer_id=1,
            items=[PurchaseItemCreate(product_id=999, quantity=1)]
        )

        with pytest.raises(ValueError) as exc_info:
            self.service.create_purchase(purchase_in)

        assert "Products not found" in str(exc_info.value)

    def test_delete_purchase(self):
        """Test deleting a purchase."""
        mock_purchase = Mock()
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = mock_purchase
        self.mock_db.query.return_value = mock_query

        result = self.service.delete_purchase(1)

        assert result is True
        self.mock_db.delete.assert_called_with(mock_purchase)

    def test_get_customer_purchase_history_validates_customer(self):
        """Test that get_customer_purchase_history validates customer."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        purchases, total, exists = self.service.get_customer_purchase_history(999)

        assert exists is False
        assert purchases == []
        assert total == 0

    def test_get_supermarket_transactions_validates_supermarket(self):
        """Test that get_supermarket_transactions validates supermarket."""
        mock_query = Mock()
        mock_query.filter.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        purchases, total, exists = self.service.get_supermarket_transactions(999)

        assert exists is False
        assert purchases == []
        assert total == 0

    def test_build_purchase_response(self):
        """Test building purchase response from model."""
        mock_item = Mock()
        mock_item.id = 1
        mock_item.purchase_id = 1
        mock_item.product_id = 1
        mock_item.quantity = 2
        mock_item.unit_price = Decimal("1.50")
        mock_item.subtotal = Decimal("3.00")
        mock_item.product = Mock()
        mock_item.product.product_name = "milk"

        mock_purchase = Mock()
        mock_purchase.id = 1
        mock_purchase.supermarket_id = 1
        mock_purchase.customer_id = 1
        mock_purchase.timestamp = datetime.now(timezone.utc)
        mock_purchase.total_amount = Decimal("3.00")
        mock_purchase.created_at = datetime.now(timezone.utc)
        mock_purchase.items = [mock_item]

        response = self.service.build_purchase_response(mock_purchase)

        assert response.id == 1
        assert len(response.items) == 1
        assert response.items[0].product_name == "milk"


class TestPurchaseItemCreateSchemaValidation:
    """Unit tests for PurchaseItemCreate schema quantity validation."""

    def test_quantity_one_is_valid(self):
        """Test that quantity of 1 is valid."""
        item = PurchaseItemCreate(product_id=1, quantity=1)
        assert item.quantity == 1

    def test_quantity_defaults_to_one(self):
        """Test that quantity defaults to 1 when not provided."""
        item = PurchaseItemCreate(product_id=1)
        assert item.quantity == 1

    def test_quantity_zero_is_invalid(self):
        """Test that quantity of 0 raises validation error."""
        from pydantic import ValidationError
        with pytest.raises(ValidationError) as exc_info:
            PurchaseItemCreate(product_id=1, quantity=0)
        assert "quantity" in str(exc_info.value).lower()

    def test_quantity_two_is_invalid(self):
        """Test that quantity of 2 raises validation error."""
        from pydantic import ValidationError
        with pytest.raises(ValidationError) as exc_info:
            PurchaseItemCreate(product_id=1, quantity=2)
        assert "quantity" in str(exc_info.value).lower()

    def test_quantity_large_number_is_invalid(self):
        """Test that large quantity raises validation error."""
        from pydantic import ValidationError
        with pytest.raises(ValidationError) as exc_info:
            PurchaseItemCreate(product_id=1, quantity=100)
        assert "quantity" in str(exc_info.value).lower()

    def test_quantity_negative_is_invalid(self):
        """Test that negative quantity raises validation error."""
        from pydantic import ValidationError
        with pytest.raises(ValidationError) as exc_info:
            PurchaseItemCreate(product_id=1, quantity=-1)
        assert "quantity" in str(exc_info.value).lower()

    def test_multiple_items_with_quantity_one(self):
        """Test creating multiple PurchaseItemCreate with quantity 1."""
        items = [
            PurchaseItemCreate(product_id=1, quantity=1),
            PurchaseItemCreate(product_id=2, quantity=1),
            PurchaseItemCreate(product_id=3, quantity=1),
        ]
        for item in items:
            assert item.quantity == 1

    def test_purchase_create_with_valid_items(self):
        """Test PurchaseCreate accepts items with quantity 1."""
        purchase = PurchaseCreate(
            supermarket_id=1,
            customer_id=1,
            items=[
                PurchaseItemCreate(product_id=1, quantity=1),
                PurchaseItemCreate(product_id=2, quantity=1),
            ]
        )
        assert len(purchase.items) == 2
        for item in purchase.items:
            assert item.quantity == 1

    def test_purchase_create_with_invalid_item_quantity(self):
        """Test PurchaseCreate rejects items with quantity > 1."""
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            PurchaseCreate(
                supermarket_id=1,
                customer_id=1,
                items=[
                    PurchaseItemCreate(product_id=1, quantity=2),
                ]
            )


