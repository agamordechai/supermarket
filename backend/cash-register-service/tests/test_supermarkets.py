"""
Tests for Supermarkets API endpoints.
"""
import pytest


class TestSupermarketsAPI:
    """Test suite for supermarkets endpoints."""

    def test_list_supermarkets_empty(self, client):
        """Test listing supermarkets when none exist."""
        response = client.get("/api/supermarkets")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []

    def test_list_supermarkets(self, client, sample_supermarket):
        """Test listing supermarkets."""
        response = client.get("/api/supermarkets")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["supermarket_id"] == "SMKT001"

    def test_get_supermarket(self, client, sample_supermarket):
        """Test getting a single supermarket."""
        response = client.get(f"/api/supermarkets/{sample_supermarket.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["supermarket_id"] == "SMKT001"
        assert data["name"] == "Test Supermarket"

    def test_get_supermarket_not_found(self, client):
        """Test getting a non-existent supermarket."""
        response = client.get("/api/supermarkets/999")
        assert response.status_code == 404

    def test_get_supermarket_by_code(self, client, sample_supermarket):
        """Test getting supermarket by external code."""
        response = client.get("/api/supermarkets/by-code/SMKT001")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Test Supermarket"

    def test_create_supermarket(self, client):
        """Test creating a new supermarket."""
        payload = {
            "supermarket_id": "SMKT002",
            "name": "New Supermarket",
            "location": "New Location"
        }
        response = client.post("/api/supermarkets", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["supermarket_id"] == "SMKT002"
        assert data["name"] == "New Supermarket"
        assert "id" in data

    def test_create_supermarket_duplicate(self, client, sample_supermarket):
        """Test creating a supermarket with duplicate ID."""
        payload = {
            "supermarket_id": "SMKT001",
            "name": "Duplicate Store"
        }
        response = client.post("/api/supermarkets", json=payload)
        assert response.status_code == 400

    def test_update_supermarket(self, client, sample_supermarket):
        """Test updating a supermarket."""
        payload = {"name": "Updated Name", "location": "Updated Location"}
        response = client.put(f"/api/supermarkets/{sample_supermarket.id}", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"
        assert data["location"] == "Updated Location"

    def test_delete_supermarket(self, client, sample_supermarket):
        """Test deleting a supermarket."""
        response = client.delete(f"/api/supermarkets/{sample_supermarket.id}")
        assert response.status_code == 204

        # Verify deletion
        response = client.get(f"/api/supermarkets/{sample_supermarket.id}")
        assert response.status_code == 404

