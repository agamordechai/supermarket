"""
Unit tests for Product Service.
"""
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from decimal import Decimal

from app.services.product_service import ProductService
from app.schemas import ProductCreate, ProductUpdate
from shared.models import Product


class TestProductServiceList:
    """Test suite for product listing operations."""

    def test_list_products_empty(self, db_session):
        """Test listing products when none exist."""
        service = ProductService(db_session)
        products, total = service.list_products()

        assert products == []
        assert total == 0

    def test_list_products_with_data(self, db_session, sample_products):
        """Test listing products with existing data."""
        service = ProductService(db_session)
        products, total = service.list_products()

        assert total == 3
        assert len(products) == 3

    def test_list_products_pagination(self, db_session, sample_products):
        """Test product listing with pagination."""
        service = ProductService(db_session)

        # Get first page
        products, total = service.list_products(skip=0, limit=2)
        assert total == 3
        assert len(products) == 2

        # Get second page
        products, total = service.list_products(skip=2, limit=2)
        assert total == 3
        assert len(products) == 1

    def test_list_products_search(self, db_session, sample_products):
        """Test product search by name."""
        service = ProductService(db_session)
        products, total = service.list_products(search="milk")

        assert total == 1
        assert products[0].product_name == "milk"

    def test_list_products_search_partial(self, db_session, sample_products):
        """Test product search with partial match."""
        service = ProductService(db_session)
        products, total = service.list_products(search="rea")  # Partial match for "bread"

        assert total == 1
        assert products[0].product_name == "bread"

    def test_list_products_search_no_match(self, db_session, sample_products):
        """Test product search with no matching results."""
        service = ProductService(db_session)
        products, total = service.list_products(search="nonexistent")

        assert total == 0
        assert products == []

    def test_list_products_by_category(self, db_session):
        """Test listing products by category."""
        # Create products with categories
        products = [
            Product(product_name="milk", unit_price=Decimal("1.50"), category="dairy"),
            Product(product_name="cheese", unit_price=Decimal("5.00"), category="dairy"),
            Product(product_name="bread", unit_price=Decimal("2.00"), category="bakery"),
        ]
        for p in products:
            db_session.add(p)
        db_session.commit()

        service = ProductService(db_session)
        result, total = service.list_products(category="dairy")

        assert total == 2
        assert all(p.category == "dairy" for p in result)


class TestProductServiceGet:
    """Test suite for product retrieval operations."""

    def test_get_product_by_id(self, db_session, sample_products):
        """Test getting product by internal ID."""
        service = ProductService(db_session)
        product = service.get_product_by_id(sample_products[0].id)

        assert product is not None
        assert product.product_name == "milk"

    def test_get_product_by_id_not_found(self, db_session):
        """Test getting non-existent product by ID."""
        service = ProductService(db_session)
        product = service.get_product_by_id(999)

        assert product is None

    def test_get_product_by_name(self, db_session, sample_products):
        """Test getting product by name."""
        service = ProductService(db_session)
        product = service.get_product_by_name("bread")

        assert product is not None
        assert product.product_name == "bread"

    def test_get_product_by_name_case_insensitive(self, db_session, sample_products):
        """Test getting product by name is case insensitive."""
        service = ProductService(db_session)
        product = service.get_product_by_name("BREAD")

        assert product is not None
        assert product.product_name == "bread"

    def test_get_product_by_name_trimmed(self, db_session, sample_products):
        """Test getting product by name with extra whitespace."""
        service = ProductService(db_session)
        product = service.get_product_by_name("  bread  ")

        assert product is not None
        assert product.product_name == "bread"

    def test_get_product_by_name_not_found(self, db_session, sample_products):
        """Test getting non-existent product by name."""
        service = ProductService(db_session)
        product = service.get_product_by_name("nonexistent")

        assert product is None

    def test_get_products_by_ids(self, db_session, sample_products):
        """Test getting multiple products by IDs."""
        service = ProductService(db_session)
        ids = [sample_products[0].id, sample_products[1].id]
        products_dict = service.get_products_by_ids(ids)

        assert len(products_dict) == 2
        assert sample_products[0].id in products_dict
        assert sample_products[1].id in products_dict

    def test_get_products_by_ids_partial(self, db_session, sample_products):
        """Test getting products by IDs with some not found."""
        service = ProductService(db_session)
        ids = [sample_products[0].id, 999]
        products_dict = service.get_products_by_ids(ids)

        assert len(products_dict) == 1
        assert sample_products[0].id in products_dict


class TestProductServiceCreate:
    """Test suite for product creation operations."""

    def test_create_product(self, db_session):
        """Test creating a product with all fields."""
        service = ProductService(db_session)
        product_in = ProductCreate(
            product_name="Cheese",
            unit_price=Decimal("5.00"),
            description="Cheddar cheese",
            category="dairy"
        )

        product = service.create_product(product_in)

        assert product.product_name == "cheese"  # Normalized
        assert product.unit_price == Decimal("5.00")
        assert product.description == "Cheddar cheese"
        assert product.category == "dairy"

    def test_create_product_name_normalized(self, db_session):
        """Test that product name is normalized on creation."""
        service = ProductService(db_session)
        product_in = ProductCreate(
            product_name="  ORANGE Juice  ",
            unit_price=Decimal("2.80")
        )

        product = service.create_product(product_in)

        assert product.product_name == "orange juice"

    def test_create_product_minimal(self, db_session):
        """Test creating a product with minimal data."""
        service = ProductService(db_session)
        product_in = ProductCreate(
            product_name="water",
            unit_price=Decimal("0.99")
        )

        product = service.create_product(product_in)

        assert product.product_name == "water"
        assert product.unit_price == Decimal("0.99")
        assert product.description is None
        assert product.category is None

    def test_create_product_duplicate_name(self, db_session, sample_products):
        """Test creating product with duplicate name."""
        service = ProductService(db_session)
        product_in = ProductCreate(
            product_name="milk",
            unit_price=Decimal("2.00")
        )

        with pytest.raises(ValueError) as exc_info:
            service.create_product(product_in)

        assert "already exists" in str(exc_info.value)

    def test_create_product_duplicate_name_case_insensitive(self, db_session, sample_products):
        """Test creating product with duplicate name (case insensitive)."""
        service = ProductService(db_session)
        product_in = ProductCreate(
            product_name="MILK",
            unit_price=Decimal("2.00")
        )

        with pytest.raises(ValueError) as exc_info:
            service.create_product(product_in)

        assert "already exists" in str(exc_info.value)


class TestProductServiceUpdate:
    """Test suite for product update operations."""

    def test_update_product_price(self, db_session, sample_products):
        """Test updating a product price."""
        service = ProductService(db_session)
        update_data = ProductUpdate(unit_price=Decimal("1.99"))

        updated = service.update_product(sample_products[0].id, update_data)

        assert updated.unit_price == Decimal("1.99")
        assert updated.product_name == "milk"  # Unchanged

    def test_update_product_name(self, db_session, sample_products):
        """Test updating a product name."""
        service = ProductService(db_session)
        update_data = ProductUpdate(product_name="whole milk")

        updated = service.update_product(sample_products[0].id, update_data)

        assert updated.product_name == "whole milk"

    def test_update_product_name_normalized(self, db_session, sample_products):
        """Test that product name is normalized on update."""
        service = ProductService(db_session)
        update_data = ProductUpdate(product_name="  WHOLE MILK  ")

        updated = service.update_product(sample_products[0].id, update_data)

        assert updated.product_name == "whole milk"

    def test_update_product_not_found(self, db_session):
        """Test updating non-existent product."""
        service = ProductService(db_session)
        update_data = ProductUpdate(unit_price=Decimal("1.99"))

        result = service.update_product(999, update_data)

        assert result is None

    def test_update_product_duplicate_name(self, db_session, sample_products):
        """Test updating product to duplicate name."""
        service = ProductService(db_session)
        update_data = ProductUpdate(product_name="bread")  # Already exists

        with pytest.raises(ValueError) as exc_info:
            service.update_product(sample_products[0].id, update_data)

        assert "already exists" in str(exc_info.value)

    def test_update_product_multiple_fields(self, db_session, sample_products):
        """Test updating multiple product fields."""
        service = ProductService(db_session)
        update_data = ProductUpdate(
            unit_price=Decimal("2.50"),
            description="Fresh organic milk",
            category="dairy"
        )

        updated = service.update_product(sample_products[0].id, update_data)

        assert updated.unit_price == Decimal("2.50")
        assert updated.description == "Fresh organic milk"
        assert updated.category == "dairy"


class TestProductServiceDelete:
    """Test suite for product delete operations."""

    def test_delete_product(self, db_session, sample_products):
        """Test deleting a product."""
        service = ProductService(db_session)
        result = service.delete_product(sample_products[0].id)

        assert result is True

        # Verify deletion
        product = service.get_product_by_id(sample_products[0].id)
        assert product is None

    def test_delete_product_not_found(self, db_session):
        """Test deleting non-existent product."""
        service = ProductService(db_session)
        result = service.delete_product(999)

        assert result is False


class TestProductServiceHelpers:
    """Test suite for product service helper methods."""

    def test_check_product_name_exists_true(self, db_session, sample_products):
        """Test checking if product name exists when it does."""
        service = ProductService(db_session)
        assert service.check_product_name_exists("milk") is True

    def test_check_product_name_exists_false(self, db_session):
        """Test checking if product name exists when it doesn't."""
        service = ProductService(db_session)
        assert service.check_product_name_exists("nonexistent") is False

    def test_check_product_name_exists_case_insensitive(self, db_session, sample_products):
        """Test checking product name exists is case insensitive."""
        service = ProductService(db_session)
        assert service.check_product_name_exists("MILK") is True

    def test_check_product_name_exists_exclude_id(self, db_session, sample_products):
        """Test checking product name exists with exclusion."""
        service = ProductService(db_session)
        # Should return False when excluding the product's own ID
        assert service.check_product_name_exists(
            "milk",
            exclude_id=sample_products[0].id
        ) is False

