"""
Tests for Products API endpoints.
"""
import pytest
from decimal import Decimal


class TestProductsAPI:
    """Test suite for products endpoints."""

    def test_list_products_empty(self, client):
        """Test listing products when none exist."""
        response = client.get("/api/products")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []

    def test_list_products(self, client, sample_products):
        """Test listing products."""
        response = client.get("/api/products")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert len(data["items"]) == 3

    def test_list_products_pagination(self, client, sample_products):
        """Test product listing with pagination."""
        response = client.get("/api/products?skip=1&limit=1")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert len(data["items"]) == 1
        assert data["skip"] == 1
        assert data["limit"] == 1

    def test_list_products_search(self, client, sample_products):
        """Test product search."""
        response = client.get("/api/products?search=milk")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["product_name"] == "milk"

    def test_get_product(self, client, sample_products):
        """Test getting a single product."""
        product = sample_products[0]
        response = client.get(f"/api/products/{product.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["product_name"] == "milk"
        assert data["unit_price"] == "1.50"

    def test_get_product_not_found(self, client):
        """Test getting a non-existent product."""
        response = client.get("/api/products/999")
        assert response.status_code == 404

    def test_get_product_by_name(self, client, sample_products):
        """Test getting product by name."""
        response = client.get("/api/products/by-name/bread")
        assert response.status_code == 200
        data = response.json()
        assert data["product_name"] == "bread"

    def test_create_product(self, client):
        """Test creating a new product."""
        payload = {
            "product_name": "cheese",
            "unit_price": 5.00,
            "description": "Cheddar cheese",
            "category": "dairy"
        }
        response = client.post("/api/products", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["product_name"] == "cheese"
        assert data["unit_price"] == "5.00"
        assert data["category"] == "dairy"

    def test_create_product_duplicate(self, client, sample_products):
        """Test creating a product with duplicate name."""
        payload = {
            "product_name": "milk",
            "unit_price": 2.00
        }
        response = client.post("/api/products", json=payload)
        assert response.status_code == 400

    def test_create_product_normalized_name(self, client):
        """Test that product names are normalized (lowercase, trimmed)."""
        payload = {
            "product_name": "  ORANGE Juice  ",
            "unit_price": 2.80
        }
        response = client.post("/api/products", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["product_name"] == "orange juice"

    def test_update_product(self, client, sample_products):
        """Test updating a product."""
        product = sample_products[0]
        payload = {"unit_price": 1.99}
        response = client.put(f"/api/products/{product.id}", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["unit_price"] == "1.99"

    def test_delete_product(self, client, sample_products):
        """Test deleting a product."""
        product = sample_products[0]
        response = client.delete(f"/api/products/{product.id}")
        assert response.status_code == 204

        # Verify deletion
        response = client.get(f"/api/products/{product.id}")
        assert response.status_code == 404

