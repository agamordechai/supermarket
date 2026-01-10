"""
Unit tests for Purchase Service.
"""
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from decimal import Decimal
from datetime import datetime, timezone, timedelta

from app.services.purchase_service import PurchaseService
from app.schemas import PurchaseCreate, PurchaseItemCreate
from shared.models import Purchase, PurchaseItem, Product, Customer, Supermarket


class TestPurchaseServiceList:
    """Test suite for purchase listing operations."""

    def test_list_purchases_empty(self, db_session):
        """Test listing purchases when none exist."""
        service = PurchaseService(db_session)
        purchases, total = service.list_purchases()

        assert purchases == []
        assert total == 0

    def test_list_purchases_with_data(self, db_session, sample_purchase):
        """Test listing purchases with existing data."""
        service = PurchaseService(db_session)
        purchases, total = service.list_purchases()

        assert total == 1
        assert len(purchases) == 1

    def test_list_purchases_pagination(self, db_session, sample_supermarket, sample_customer, sample_products):
        """Test purchase listing with pagination."""
        # Create multiple purchases
        for i in range(5):
            purchase = Purchase(
                supermarket_id=sample_supermarket.id,
                customer_id=sample_customer.id,
                timestamp=datetime.now(timezone.utc) - timedelta(days=i),
                total_amount=Decimal("10.00")
            )
            db_session.add(purchase)
        db_session.commit()

        service = PurchaseService(db_session)

        # Get first page
        purchases, total = service.list_purchases(skip=0, limit=2)
        assert total == 5
        assert len(purchases) == 2

        # Get second page
        purchases, total = service.list_purchases(skip=2, limit=2)
        assert total == 5
        assert len(purchases) == 2

    def test_list_purchases_filter_by_supermarket(self, db_session, sample_purchase, sample_supermarket):
        """Test filtering purchases by supermarket."""
        service = PurchaseService(db_session)
        purchases, total = service.list_purchases(supermarket_id=sample_supermarket.id)

        assert total == 1

        # Filter by non-existent supermarket
        purchases, total = service.list_purchases(supermarket_id=999)
        assert total == 0

    def test_list_purchases_filter_by_customer(self, db_session, sample_purchase, sample_customer):
        """Test filtering purchases by customer."""
        service = PurchaseService(db_session)
        purchases, total = service.list_purchases(customer_id=sample_customer.id)

        assert total == 1

        # Filter by non-existent customer
        purchases, total = service.list_purchases(customer_id=999)
        assert total == 0

    def test_list_purchases_filter_by_date_range(self, db_session, sample_supermarket, sample_customer, sample_products):
        """Test filtering purchases by date range."""
        now = datetime.now(timezone.utc)

        # Create purchases across different dates
        for i in range(5):
            purchase = Purchase(
                supermarket_id=sample_supermarket.id,
                customer_id=sample_customer.id,
                timestamp=now - timedelta(days=i),
                total_amount=Decimal("10.00")
            )
            db_session.add(purchase)
        db_session.commit()

        service = PurchaseService(db_session)

        # Get purchases from last 2 days
        start_date = now - timedelta(days=2)
        purchases, total = service.list_purchases(start_date=start_date)
        assert total == 3  # Today, yesterday, 2 days ago

    def test_list_purchases_ordered_by_timestamp_desc(self, db_session, sample_supermarket, sample_customer):
        """Test that purchases are ordered by timestamp descending."""
        now = datetime.now(timezone.utc)

        # Create purchases with specific timestamps
        older = Purchase(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            timestamp=now - timedelta(days=2),
            total_amount=Decimal("10.00")
        )
        newer = Purchase(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            timestamp=now,
            total_amount=Decimal("20.00")
        )
        db_session.add(older)
        db_session.add(newer)
        db_session.commit()

        service = PurchaseService(db_session)
        purchases, total = service.list_purchases()

        assert total == 2
        assert purchases[0].total_amount == Decimal("20.00")  # Newer first
        assert purchases[1].total_amount == Decimal("10.00")  # Older second


class TestPurchaseServiceGet:
    """Test suite for purchase retrieval operations."""

    def test_get_purchase_by_id(self, db_session, sample_purchase):
        """Test getting purchase by internal ID."""
        service = PurchaseService(db_session)
        purchase = service.get_purchase_by_id(sample_purchase.id)

        assert purchase is not None
        assert purchase.id == sample_purchase.id

    def test_get_purchase_by_id_not_found(self, db_session):
        """Test getting non-existent purchase by ID."""
        service = PurchaseService(db_session)
        purchase = service.get_purchase_by_id(999)

        assert purchase is None

    def test_get_purchase_with_items(self, db_session, sample_purchase):
        """Test getting purchase with items loaded."""
        service = PurchaseService(db_session)
        purchase = service.get_purchase_with_items(sample_purchase.id)

        assert purchase is not None
        assert len(purchase.items) == 2

    def test_get_purchase_with_items_not_found(self, db_session):
        """Test getting non-existent purchase with items."""
        service = PurchaseService(db_session)
        purchase = service.get_purchase_with_items(999)

        assert purchase is None


class TestPurchaseServiceCreate:
    """Test suite for purchase creation operations."""

    def test_create_purchase(self, db_session, sample_supermarket, sample_customer, sample_products):
        """Test creating a purchase."""
        service = PurchaseService(db_session)
        purchase_in = PurchaseCreate(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            items=[
                PurchaseItemCreate(product_id=sample_products[0].id, quantity=1),
                PurchaseItemCreate(product_id=sample_products[1].id, quantity=1),
            ]
        )

        response = service.create_purchase(purchase_in)

        assert response.supermarket_id == sample_supermarket.id
        assert response.customer_id == sample_customer.id
        assert len(response.items) == 2
        # Total: 1*1.50 + 1*2.00 = 3.50
        assert response.total_amount == Decimal("3.50")

    def test_create_purchase_with_timestamp(self, db_session, sample_supermarket, sample_customer, sample_products):
        """Test creating a purchase with custom timestamp."""
        service = PurchaseService(db_session)
        custom_time = datetime(2025, 6, 15, 14, 30, 0, tzinfo=timezone.utc)
        purchase_in = PurchaseCreate(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            timestamp=custom_time,
            items=[
                PurchaseItemCreate(product_id=sample_products[0].id, quantity=1),
            ]
        )

        response = service.create_purchase(purchase_in)

        assert response.timestamp.year == 2025
        assert response.timestamp.month == 6
        assert response.timestamp.day == 15

    def test_create_purchase_calculates_subtotals(self, db_session, sample_supermarket, sample_customer, sample_products):
        """Test that purchase creation calculates subtotals correctly."""
        service = PurchaseService(db_session)
        purchase_in = PurchaseCreate(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            items=[
                PurchaseItemCreate(product_id=sample_products[0].id, quantity=1),  # 1 * 1.50 = 1.50
            ]
        )

        response = service.create_purchase(purchase_in)

        assert response.items[0].unit_price == Decimal("1.50")
        assert response.items[0].subtotal == Decimal("1.50")
        assert response.total_amount == Decimal("1.50")

    def test_create_purchase_invalid_supermarket(self, db_session, sample_customer, sample_products):
        """Test creating purchase with non-existent supermarket."""
        service = PurchaseService(db_session)
        purchase_in = PurchaseCreate(
            supermarket_id=999,
            customer_id=sample_customer.id,
            items=[
                PurchaseItemCreate(product_id=sample_products[0].id, quantity=1),
            ]
        )

        with pytest.raises(ValueError) as exc_info:
            service.create_purchase(purchase_in)

        assert "Supermarket not found" in str(exc_info.value)

    def test_create_purchase_invalid_customer(self, db_session, sample_supermarket, sample_products):
        """Test creating purchase with non-existent customer."""
        service = PurchaseService(db_session)
        purchase_in = PurchaseCreate(
            supermarket_id=sample_supermarket.id,
            customer_id=999,
            items=[
                PurchaseItemCreate(product_id=sample_products[0].id, quantity=1),
            ]
        )

        with pytest.raises(ValueError) as exc_info:
            service.create_purchase(purchase_in)

        assert "Customer not found" in str(exc_info.value)

    def test_create_purchase_invalid_product(self, db_session, sample_supermarket, sample_customer):
        """Test creating purchase with non-existent product."""
        service = PurchaseService(db_session)
        purchase_in = PurchaseCreate(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            items=[
                PurchaseItemCreate(product_id=999, quantity=1),
            ]
        )

        with pytest.raises(ValueError) as exc_info:
            service.create_purchase(purchase_in)

        assert "Products not found" in str(exc_info.value)

    def test_create_purchase_empty_items(self, db_session, sample_supermarket, sample_customer):
        """Test creating purchase with no items."""
        service = PurchaseService(db_session)
        purchase_in = PurchaseCreate(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            items=[]
        )

        with pytest.raises(ValueError) as exc_info:
            service.create_purchase(purchase_in)

        assert "At least one item is required" in str(exc_info.value)

    def test_create_purchase_multiple_missing_products(self, db_session, sample_supermarket, sample_customer):
        """Test creating purchase with multiple non-existent products."""
        service = PurchaseService(db_session)
        purchase_in = PurchaseCreate(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            items=[
                PurchaseItemCreate(product_id=998, quantity=1),
                PurchaseItemCreate(product_id=999, quantity=1),
            ]
        )

        with pytest.raises(ValueError) as exc_info:
            service.create_purchase(purchase_in)

        assert "Products not found" in str(exc_info.value)


class TestPurchaseServiceQuantityValidation:
    """Test suite for purchase item quantity validation."""

    def test_quantity_one_accepted(self, db_session, sample_supermarket, sample_customer, sample_products):
        """Test that quantity of 1 is accepted and purchase is created."""
        service = PurchaseService(db_session)
        purchase_in = PurchaseCreate(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            items=[
                PurchaseItemCreate(product_id=sample_products[0].id, quantity=1),
            ]
        )

        response = service.create_purchase(purchase_in)

        assert response.id is not None
        assert len(response.items) == 1
        assert response.items[0].quantity == 1

    def test_quantity_zero_rejected_by_schema(self, db_session, sample_supermarket, sample_customer, sample_products):
        """Test that quantity of 0 is rejected by the schema."""
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            PurchaseCreate(
                supermarket_id=sample_supermarket.id,
                customer_id=sample_customer.id,
                items=[
                    PurchaseItemCreate(product_id=sample_products[0].id, quantity=0),
                ]
            )

    def test_quantity_two_rejected_by_schema(self, db_session, sample_supermarket, sample_customer, sample_products):
        """Test that quantity of 2 is rejected by the schema."""
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            PurchaseCreate(
                supermarket_id=sample_supermarket.id,
                customer_id=sample_customer.id,
                items=[
                    PurchaseItemCreate(product_id=sample_products[0].id, quantity=2),
                ]
            )

    def test_quantity_negative_rejected_by_schema(self, db_session, sample_supermarket, sample_customer, sample_products):
        """Test that negative quantity is rejected by the schema."""
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            PurchaseCreate(
                supermarket_id=sample_supermarket.id,
                customer_id=sample_customer.id,
                items=[
                    PurchaseItemCreate(product_id=sample_products[0].id, quantity=-1),
                ]
            )

    def test_multiple_products_each_quantity_one(self, db_session, sample_supermarket, sample_customer, sample_products):
        """Test purchase with multiple products each having quantity 1."""
        service = PurchaseService(db_session)
        purchase_in = PurchaseCreate(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            items=[
                PurchaseItemCreate(product_id=sample_products[0].id, quantity=1),
                PurchaseItemCreate(product_id=sample_products[1].id, quantity=1),
                PurchaseItemCreate(product_id=sample_products[2].id, quantity=1),
            ]
        )

        response = service.create_purchase(purchase_in)

        assert len(response.items) == 3
        for item in response.items:
            assert item.quantity == 1
        # Total: 1.50 + 2.00 + 3.00 = 6.50
        assert response.total_amount == Decimal("6.50")

    def test_quantity_defaults_to_one(self, db_session, sample_supermarket, sample_customer, sample_products):
        """Test that quantity defaults to 1 when not explicitly provided."""
        service = PurchaseService(db_session)
        # Create item without explicit quantity
        item = PurchaseItemCreate(product_id=sample_products[0].id)
        assert item.quantity == 1  # Verify default

        purchase_in = PurchaseCreate(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            items=[item]
        )

        response = service.create_purchase(purchase_in)

        assert response.items[0].quantity == 1


class TestPurchaseServiceDelete:
    """Test suite for purchase delete operations."""

    def test_delete_purchase(self, db_session, sample_purchase):
        """Test deleting a purchase."""
        service = PurchaseService(db_session)
        result = service.delete_purchase(sample_purchase.id)

        assert result is True

        # Verify deletion
        purchase = service.get_purchase_by_id(sample_purchase.id)
        assert purchase is None

    def test_delete_purchase_not_found(self, db_session):
        """Test deleting non-existent purchase."""
        service = PurchaseService(db_session)
        result = service.delete_purchase(999)

        assert result is False


class TestPurchaseServiceHelpers:
    """Test suite for purchase service helper methods."""

    def test_get_customer_by_id(self, db_session, sample_customer):
        """Test getting customer by ID."""
        service = PurchaseService(db_session)
        customer = service.get_customer_by_id(sample_customer.id)

        assert customer is not None
        assert customer.first_name == "John"

    def test_get_customer_by_id_not_found(self, db_session):
        """Test getting non-existent customer."""
        service = PurchaseService(db_session)
        customer = service.get_customer_by_id(999)

        assert customer is None

    def test_get_supermarket_by_id(self, db_session, sample_supermarket):
        """Test getting supermarket by ID."""
        service = PurchaseService(db_session)
        supermarket = service.get_supermarket_by_id(sample_supermarket.id)

        assert supermarket is not None
        assert supermarket.supermarket_id == "SMKT001"

    def test_get_supermarket_by_id_not_found(self, db_session):
        """Test getting non-existent supermarket."""
        service = PurchaseService(db_session)
        supermarket = service.get_supermarket_by_id(999)

        assert supermarket is None

    def test_get_products_by_ids(self, db_session, sample_products):
        """Test getting multiple products by IDs."""
        service = PurchaseService(db_session)
        ids = [sample_products[0].id, sample_products[1].id]
        products_dict = service.get_products_by_ids(ids)

        assert len(products_dict) == 2
        assert sample_products[0].id in products_dict
        assert sample_products[1].id in products_dict

    def test_build_purchase_response(self, db_session, sample_purchase):
        """Test building purchase response from model."""
        service = PurchaseService(db_session)

        # Load purchase with items
        purchase = service.get_purchase_with_items(sample_purchase.id)
        response = service.build_purchase_response(purchase)

        assert response.id == sample_purchase.id
        assert response.supermarket_id == sample_purchase.supermarket_id
        assert response.customer_id == sample_purchase.customer_id
        assert len(response.items) == 2


class TestPurchaseServiceCustomerHistory:
    """Test suite for customer purchase history operations."""

    def test_get_customer_purchase_history(self, db_session, sample_customer, sample_supermarket, sample_products):
        """Test getting customer purchase history."""
        # Create multiple purchases for customer
        for i in range(3):
            purchase = Purchase(
                supermarket_id=sample_supermarket.id,
                customer_id=sample_customer.id,
                timestamp=datetime.now(timezone.utc) - timedelta(days=i),
                total_amount=Decimal("10.00")
            )
            db_session.add(purchase)
        db_session.commit()

        service = PurchaseService(db_session)
        purchases, total = service.list_purchases(customer_id=sample_customer.id)

        assert total == 3
        assert all(p.customer_id == sample_customer.id for p in purchases)

    def test_get_supermarket_transactions(self, db_session, sample_supermarket, sample_customer):
        """Test getting supermarket transactions."""
        # Create multiple purchases for supermarket
        for i in range(3):
            purchase = Purchase(
                supermarket_id=sample_supermarket.id,
                customer_id=sample_customer.id,
                timestamp=datetime.now(timezone.utc) - timedelta(days=i),
                total_amount=Decimal("10.00")
            )
            db_session.add(purchase)
        db_session.commit()

        service = PurchaseService(db_session)
        purchases, total = service.list_purchases(supermarket_id=sample_supermarket.id)

        assert total == 3
        assert all(p.supermarket_id == sample_supermarket.id for p in purchases)

