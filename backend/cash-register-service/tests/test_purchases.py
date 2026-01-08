"""
Tests for Purchases API endpoints.
"""
import pytest
from datetime import datetime, timezone


class TestPurchasesAPI:
    """Test suite for purchases endpoints."""

    def test_list_purchases_empty(self, client):
        """Test listing purchases when none exist."""
        response = client.get("/api/purchases")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []

    def test_list_purchases(self, client, sample_purchase):
        """Test listing purchases."""
        response = client.get("/api/purchases")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1

    def test_list_purchases_filter_by_supermarket(self, client, sample_purchase, sample_supermarket):
        """Test filtering purchases by supermarket."""
        response = client.get(f"/api/purchases?supermarket_id={sample_supermarket.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    def test_list_purchases_filter_by_customer(self, client, sample_purchase, sample_customer):
        """Test filtering purchases by customer."""
        response = client.get(f"/api/purchases?customer_id={sample_customer.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    def test_get_purchase(self, client, sample_purchase):
        """Test getting a single purchase with items."""
        response = client.get(f"/api/purchases/{sample_purchase.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_purchase.id
        assert "items" in data
        assert len(data["items"]) == 2

    def test_get_purchase_not_found(self, client):
        """Test getting a non-existent purchase."""
        response = client.get("/api/purchases/999")
        assert response.status_code == 404

    def test_create_purchase(self, client, sample_supermarket, sample_customer, sample_products):
        """Test creating a new purchase."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [
                {"product_id": sample_products[0].id, "quantity": 2},
                {"product_id": sample_products[1].id, "quantity": 1},
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["supermarket_id"] == sample_supermarket.id
        assert data["customer_id"] == sample_customer.id
        assert len(data["items"]) == 2
        # Total should be 2*1.50 + 1*2.00 = 5.00
        assert data["total_amount"] == "5.00"

    def test_create_purchase_with_timestamp(self, client, sample_supermarket, sample_customer, sample_products):
        """Test creating a purchase with custom timestamp."""
        timestamp = "2025-06-15T14:30:00"
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "timestamp": timestamp,
            "items": [
                {"product_id": sample_products[0].id, "quantity": 1},
            ]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert "2025-06-15" in data["timestamp"]

    def test_create_purchase_invalid_supermarket(self, client, sample_customer, sample_products):
        """Test creating purchase with non-existent supermarket."""
        payload = {
            "supermarket_id": 999,
            "customer_id": sample_customer.id,
            "items": [{"product_id": sample_products[0].id, "quantity": 1}]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 404

    def test_create_purchase_invalid_customer(self, client, sample_supermarket, sample_products):
        """Test creating purchase with non-existent customer."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": 999,
            "items": [{"product_id": sample_products[0].id, "quantity": 1}]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 404

    def test_create_purchase_invalid_product(self, client, sample_supermarket, sample_customer):
        """Test creating purchase with non-existent product."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": [{"product_id": 999, "quantity": 1}]
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 404

    def test_create_purchase_empty_items(self, client, sample_supermarket, sample_customer):
        """Test creating purchase with no items."""
        payload = {
            "supermarket_id": sample_supermarket.id,
            "customer_id": sample_customer.id,
            "items": []
        }
        response = client.post("/api/purchases", json=payload)
        assert response.status_code == 400

    def test_delete_purchase(self, client, sample_purchase):
        """Test deleting a purchase."""
        response = client.delete(f"/api/purchases/{sample_purchase.id}")
        assert response.status_code == 204

        # Verify deletion
        response = client.get(f"/api/purchases/{sample_purchase.id}")
        assert response.status_code == 404

    def test_get_customer_purchase_history(self, client, sample_purchase, sample_customer):
        """Test getting customer purchase history."""
        response = client.get(f"/api/purchases/customer/{sample_customer.id}/history")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    def test_get_supermarket_transactions(self, client, sample_purchase, sample_supermarket):
        """Test getting supermarket transactions."""
        response = client.get(f"/api/purchases/supermarket/{sample_supermarket.id}/transactions")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

