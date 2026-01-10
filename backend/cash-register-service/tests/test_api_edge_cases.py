"""
Additional API tests for edge cases and validation.
"""
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest


class TestCustomersAPIEdgeCases:
    """Test edge cases for customers endpoints."""

    def test_create_customer_empty_email(self, client):
        """Test creating customer with empty email string."""
        payload = {
            "first_name": "Test",
            "email": ""
        }
        response = client.post("/api/customers", json=payload)
        # Empty string should be treated as no email
        assert response.status_code in [201, 422]

    def test_list_customers_large_skip(self, client, sample_customer):
        """Test listing customers with skip larger than total."""
        response = client.get("/api/customers?skip=1000")
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 1

    def test_list_customers_zero_limit(self, client, sample_customer):
        """Test listing customers with limit of 1 (minimum)."""
        response = client.get("/api/customers?limit=1")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) <= 1

    def test_get_customer_invalid_id_format(self, client):
        """Test getting customer with invalid ID format."""
        response = client.get("/api/customers/invalid")
        assert response.status_code == 422

    def test_get_customer_by_uuid_invalid_format(self, client):
        """Test getting customer by invalid UUID format."""
        response = client.get("/api/customers/by-uuid/invalid-uuid")
        assert response.status_code == 422

    def test_update_customer_empty_payload(self, client, sample_customer):
        """Test updating customer with empty payload."""
        response = client.put(f"/api/customers/{sample_customer.id}", json={})
        assert response.status_code == 200


class TestProductsAPIEdgeCases:
    """Test edge cases for products endpoints."""

    def test_create_product_zero_price(self, client):
        """Test creating product with zero price."""
        payload = {
            "product_name": "free sample",
            "unit_price": 0.00
        }
        response = client.post("/api/products", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["unit_price"] == "0.00"

    def test_create_product_high_precision_price(self, client):
        """Test creating product with high precision price - should be rejected."""
        payload = {
            "product_name": "precision item",
            "unit_price": 1.999999
        }
        response = client.post("/api/products", json=payload)
        # High precision prices should be rejected due to decimal_places=2 constraint
        assert response.status_code == 422

    def test_list_products_with_category_filter(self, client, db_session):
        """Test listing products by category."""
        from shared.models import Product
        from decimal import Decimal

        # Create products with categories
        p1 = Product(product_name="milk", unit_price=Decimal("1.50"), category="dairy")
        p2 = Product(product_name="cheese", unit_price=Decimal("5.00"), category="dairy")
        p3 = Product(product_name="bread", unit_price=Decimal("2.00"), category="bakery")
        for p in [p1, p2, p3]:
            db_session.add(p)
        db_session.commit()

        response = client.get("/api/products?category=dairy")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2

    def test_get_product_by_name_special_chars(self, client, db_session):
        """Test getting product with special characters in name."""
        from shared.models import Product
        from decimal import Decimal

        p = Product(product_name="cheddar & swiss mix", unit_price=Decimal("5.00"))
        db_session.add(p)
        db_session.commit()

        response = client.get("/api/products/by-name/cheddar & swiss mix")
        assert response.status_code == 200


class TestPurchasesAPIEdgeCases:
    """Test edge cases for purchases endpoints."""

    def test_create_purchase_quantity_zero_rejected(self, client, sample_supermarket, sample_customer, sample_products):
        """Test that quantity of 0 is rejected."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [
                {"product_id": sample_products[0].id, "quantity": 0}
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 422  # Validation error

    def test_create_purchase_quantity_one_accepted(self, client, sample_supermarket, sample_customer, sample_products):
        """Test that quantity of 1 is accepted."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [
                {"product_id": sample_products[0].id, "quantity": 1}
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["items"][0]["quantity"] == 1

    def test_create_purchase_quantity_two_rejected(self, client, sample_supermarket, sample_customer, sample_products):
        """Test that quantity of 2 is rejected."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [
                {"product_id": sample_products[0].id, "quantity": 2}
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 422  # Validation error

    def test_create_purchase_quantity_large_rejected(self, client, sample_supermarket, sample_customer, sample_products):
        """Test that large quantity values are rejected."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [
                {"product_id": sample_products[0].id, "quantity": 9999}
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 422  # Validation error

    def test_create_purchase_quantity_negative_rejected(self, client, sample_supermarket, sample_customer, sample_products):
        """Test that negative quantity is rejected."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [
                {"product_id": sample_products[0].id, "quantity": -1}
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 422  # Validation error

    def test_create_purchase_quantity_default_is_one(self, client, sample_supermarket, sample_customer, sample_products):
        """Test that quantity defaults to 1 when not provided."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [
                {"product_id": sample_products[0].id}  # No quantity specified
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["items"][0]["quantity"] == 1

    def test_create_purchase_multiple_items_all_quantity_one(self, client, sample_supermarket, sample_customer, sample_products):
        """Test creating purchase with multiple items, each with quantity 1."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [
                {"product_id": sample_products[0].id, "quantity": 1},
                {"product_id": sample_products[1].id, "quantity": 1},
                {"product_id": sample_products[2].id, "quantity": 1},
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert len(data["items"]) == 3
        for item in data["items"]:
            assert item["quantity"] == 1

    def test_create_purchase_one_invalid_quantity_rejects_all(self, client, sample_supermarket, sample_customer, sample_products):
        """Test that if one item has invalid quantity, the entire purchase is rejected."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [
                {"product_id": sample_products[0].id, "quantity": 1},
                {"product_id": sample_products[1].id, "quantity": 2},  # Invalid
                {"product_id": sample_products[2].id, "quantity": 1},
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 422  # Validation error

    def test_create_purchase_multiple_same_product(self, client, sample_supermarket, sample_customer, sample_products):
        """Test creating purchase with same product listed twice (each with quantity 1)."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [
                {"product_id": sample_products[0].id, "quantity": 1},
                {"product_id": sample_products[0].id, "quantity": 1}
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert len(data["items"]) == 2

    def test_list_purchases_combined_filters(self, client, sample_purchase, sample_supermarket, sample_customer):
        """Test listing purchases with multiple filters."""
        response = client.get(
            f"/api/purchases?supermarket_id={sample_supermarket.id}&customer_id={sample_customer.id}"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1


class TestSupermarketsAPIEdgeCases:
    """Test edge cases for supermarkets endpoints."""

    def test_create_supermarket_long_name(self, client):
        """Test creating supermarket with very long name."""
        payload = {
            "supermarket_id": "SMKT_LONG",
            "name": "A" * 255,
            "location": "B" * 255
        }
        response = client.post("/api/supermarkets", json=payload)
        assert response.status_code == 201

    def test_update_supermarket_clear_location(self, client, sample_supermarket):
        """Test updating supermarket to clear location."""
        payload = {"location": None}
        response = client.put(f"/api/supermarkets/{sample_supermarket.id}", json=payload)
        assert response.status_code == 200


class TestPaginationEdgeCases:
    """Test pagination edge cases across all endpoints."""

    def test_customers_max_limit(self, client):
        """Test customers endpoint with maximum limit."""
        response = client.get("/api/customers?limit=1000")
        assert response.status_code == 200

    def test_products_max_limit(self, client):
        """Test products endpoint with maximum limit."""
        response = client.get("/api/products?limit=1000")
        assert response.status_code == 200

    def test_purchases_max_limit(self, client):
        """Test purchases endpoint with maximum limit."""
        response = client.get("/api/purchases?limit=1000")
        assert response.status_code == 200

    def test_supermarkets_max_limit(self, client):
        """Test supermarkets endpoint with maximum limit."""
        response = client.get("/api/supermarkets?limit=1000")
        assert response.status_code == 200

    def test_invalid_negative_skip(self, client):
        """Test endpoint with negative skip value."""
        response = client.get("/api/customers?skip=-1")
        assert response.status_code == 422  # Validation error

    def test_invalid_zero_limit(self, client):
        """Test endpoint with zero limit value."""
        response = client.get("/api/customers?limit=0")
        assert response.status_code == 422  # Validation error


class TestDataIntegrity:
    """Test data integrity across operations."""

    def test_purchase_total_calculation(self, client, sample_supermarket, sample_customer, sample_products):
        """Test that purchase total is calculated correctly."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [
                {"product_id": sample_products[0].id, "quantity": 1},  # 1 * 1.50 = 1.50
                {"product_id": sample_products[1].id, "quantity": 1},  # 1 * 2.00 = 2.00
                {"product_id": sample_products[2].id, "quantity": 1},  # 1 * 3.00 = 3.00
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 201
        data = response.json()
        # Total should be 1.50 + 2.00 + 3.00 = 6.50
        assert data["total_amount"] == "6.50"

    def test_purchase_subtotal_calculation(self, client, sample_supermarket, sample_customer, sample_products):
        """Test that purchase item subtotals are calculated correctly."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [
                {"product_id": sample_products[0].id, "quantity": 1},  # 1 * 1.50 = 1.50
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["items"][0]["subtotal"] == "1.50"
        assert data["items"][0]["unit_price"] == "1.50"

