"""
Tests for Customers API endpoints.
"""
import pytest
import uuid


class TestCustomersAPI:
    """Test suite for customers endpoints."""

    def test_list_customers_empty(self, client):
        """Test listing customers when none exist."""
        response = client.get("/api/customers")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []

    def test_list_customers(self, client, sample_customer):
        """Test listing customers."""
        response = client.get("/api/customers")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["first_name"] == "John"

    def test_list_customers_search(self, client, sample_customer):
        """Test customer search by name."""
        response = client.get("/api/customers?search=John")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    def test_list_customers_search_email(self, client, sample_customer):
        """Test customer search by email."""
        response = client.get("/api/customers?search=john.doe")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    def test_get_customer(self, client, sample_customer):
        """Test getting a single customer."""
        response = client.get(f"/api/customers/{sample_customer.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["first_name"] == "John"
        assert data["last_name"] == "Doe"

    def test_get_customer_not_found(self, client):
        """Test getting a non-existent customer."""
        response = client.get("/api/customers/999")
        assert response.status_code == 404

    def test_get_customer_by_uuid(self, client, sample_customer):
        """Test getting customer by UUID."""
        response = client.get(f"/api/customers/by-uuid/{sample_customer.user_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["first_name"] == "John"

    def test_create_customer(self, client):
        """Test creating a new customer with details."""
        payload = {
            "first_name": "Jane",
            "last_name": "Smith",
            "email": "jane.smith@example.com",
            "phone": "555-1234"
        }
        response = client.post("/api/customers", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["first_name"] == "Jane"
        assert data["last_name"] == "Smith"
        assert "user_id" in data  # UUID should be auto-generated

    def test_create_customer_with_uuid(self, client):
        """Test creating a customer with provided UUID."""
        user_id = str(uuid.uuid4())
        payload = {
            "user_id": user_id,
            "first_name": "Custom"
        }
        response = client.post("/api/customers", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["user_id"] == user_id

    def test_create_new_anonymous_customer(self, client):
        """Test creating a new anonymous customer."""
        response = client.post("/api/customers/new")
        assert response.status_code == 201
        data = response.json()
        assert "user_id" in data
        assert data["first_name"] is None
        assert data["last_name"] is None

    def test_create_customer_duplicate_email(self, client, sample_customer):
        """Test creating customer with duplicate email."""
        payload = {
            "first_name": "Another",
            "email": "john.doe@example.com"
        }
        response = client.post("/api/customers", json=payload)
        assert response.status_code == 400

    def test_update_customer(self, client, sample_customer):
        """Test updating a customer."""
        payload = {"first_name": "Johnny", "phone": "555-9999"}
        response = client.put(f"/api/customers/{sample_customer.id}", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["first_name"] == "Johnny"
        assert data["phone"] == "555-9999"

    def test_delete_customer(self, client, sample_customer):
        """Test deleting a customer."""
        response = client.delete(f"/api/customers/{sample_customer.id}")
        assert response.status_code == 204

        # Verify deletion
        response = client.get(f"/api/customers/{sample_customer.id}")
        assert response.status_code == 404

