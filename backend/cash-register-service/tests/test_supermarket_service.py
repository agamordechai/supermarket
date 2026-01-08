"""
Unit tests for Supermarket Service.
"""
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from app.services.supermarket_service import SupermarketService
from app.schemas import SupermarketCreate, SupermarketUpdate
from shared.models import Supermarket


class TestSupermarketServiceList:
    """Test suite for supermarket listing operations."""

    def test_list_supermarkets_empty(self, db_session):
        """Test listing supermarkets when none exist."""
        service = SupermarketService(db_session)
        supermarkets, total = service.list_supermarkets()

        assert supermarkets == []
        assert total == 0

    def test_list_supermarkets_with_data(self, db_session, sample_supermarket):
        """Test listing supermarkets with existing data."""
        service = SupermarketService(db_session)
        supermarkets, total = service.list_supermarkets()

        assert total == 1
        assert len(supermarkets) == 1
        assert supermarkets[0].supermarket_id == "SMKT001"

    def test_list_supermarkets_pagination(self, db_session):
        """Test supermarket listing with pagination."""
        # Create multiple supermarkets
        for i in range(5):
            sm = Supermarket(
                supermarket_id=f"SMKT{i:03d}",
                name=f"Supermarket {i}",
                location=f"Location {i}"
            )
            db_session.add(sm)
        db_session.commit()

        service = SupermarketService(db_session)

        # Get first page
        supermarkets, total = service.list_supermarkets(skip=0, limit=2)
        assert total == 5
        assert len(supermarkets) == 2

        # Get second page
        supermarkets, total = service.list_supermarkets(skip=2, limit=2)
        assert total == 5
        assert len(supermarkets) == 2


class TestSupermarketServiceGet:
    """Test suite for supermarket retrieval operations."""

    def test_get_supermarket_by_id(self, db_session, sample_supermarket):
        """Test getting supermarket by internal ID."""
        service = SupermarketService(db_session)
        supermarket = service.get_supermarket_by_id(sample_supermarket.id)

        assert supermarket is not None
        assert supermarket.supermarket_id == "SMKT001"

    def test_get_supermarket_by_id_not_found(self, db_session):
        """Test getting non-existent supermarket by ID."""
        service = SupermarketService(db_session)
        supermarket = service.get_supermarket_by_id(999)

        assert supermarket is None

    def test_get_supermarket_by_code(self, db_session, sample_supermarket):
        """Test getting supermarket by external code."""
        service = SupermarketService(db_session)
        supermarket = service.get_supermarket_by_code("SMKT001")

        assert supermarket is not None
        assert supermarket.name == "Test Supermarket"

    def test_get_supermarket_by_code_not_found(self, db_session):
        """Test getting non-existent supermarket by code."""
        service = SupermarketService(db_session)
        supermarket = service.get_supermarket_by_code("NONEXISTENT")

        assert supermarket is None


class TestSupermarketServiceCreate:
    """Test suite for supermarket creation operations."""

    def test_create_supermarket(self, db_session):
        """Test creating a supermarket with all fields."""
        service = SupermarketService(db_session)
        supermarket_in = SupermarketCreate(
            supermarket_id="SMKT002",
            name="New Supermarket",
            location="New Location"
        )

        supermarket = service.create_supermarket(supermarket_in)

        assert supermarket.supermarket_id == "SMKT002"
        assert supermarket.name == "New Supermarket"
        assert supermarket.location == "New Location"
        assert supermarket.id is not None

    def test_create_supermarket_minimal(self, db_session):
        """Test creating a supermarket with minimal data."""
        service = SupermarketService(db_session)
        supermarket_in = SupermarketCreate(
            supermarket_id="SMKT003",
            name="Minimal Store"
        )

        supermarket = service.create_supermarket(supermarket_in)

        assert supermarket.supermarket_id == "SMKT003"
        assert supermarket.name == "Minimal Store"
        assert supermarket.location is None

    def test_create_supermarket_duplicate_code(self, db_session, sample_supermarket):
        """Test creating supermarket with duplicate code."""
        service = SupermarketService(db_session)
        supermarket_in = SupermarketCreate(
            supermarket_id="SMKT001",
            name="Duplicate Store"
        )

        with pytest.raises(ValueError) as exc_info:
            service.create_supermarket(supermarket_in)

        assert "already exists" in str(exc_info.value)


class TestSupermarketServiceUpdate:
    """Test suite for supermarket update operations."""

    def test_update_supermarket_name(self, db_session, sample_supermarket):
        """Test updating a supermarket name."""
        service = SupermarketService(db_session)
        update_data = SupermarketUpdate(name="Updated Name")

        updated = service.update_supermarket(sample_supermarket.id, update_data)

        assert updated.name == "Updated Name"
        assert updated.location == "Test Location"  # Unchanged

    def test_update_supermarket_location(self, db_session, sample_supermarket):
        """Test updating a supermarket location."""
        service = SupermarketService(db_session)
        update_data = SupermarketUpdate(location="New Location")

        updated = service.update_supermarket(sample_supermarket.id, update_data)

        assert updated.location == "New Location"
        assert updated.name == "Test Supermarket"  # Unchanged

    def test_update_supermarket_multiple_fields(self, db_session, sample_supermarket):
        """Test updating multiple supermarket fields."""
        service = SupermarketService(db_session)
        update_data = SupermarketUpdate(
            name="Completely Updated Store",
            location="Completely New Location"
        )

        updated = service.update_supermarket(sample_supermarket.id, update_data)

        assert updated.name == "Completely Updated Store"
        assert updated.location == "Completely New Location"

    def test_update_supermarket_not_found(self, db_session):
        """Test updating non-existent supermarket."""
        service = SupermarketService(db_session)
        update_data = SupermarketUpdate(name="Test")

        result = service.update_supermarket(999, update_data)

        assert result is None


class TestSupermarketServiceDelete:
    """Test suite for supermarket delete operations."""

    def test_delete_supermarket(self, db_session, sample_supermarket):
        """Test deleting a supermarket."""
        service = SupermarketService(db_session)
        result = service.delete_supermarket(sample_supermarket.id)

        assert result is True

        # Verify deletion
        supermarket = service.get_supermarket_by_id(sample_supermarket.id)
        assert supermarket is None

    def test_delete_supermarket_not_found(self, db_session):
        """Test deleting non-existent supermarket."""
        service = SupermarketService(db_session)
        result = service.delete_supermarket(999)

        assert result is False


class TestSupermarketServiceHelpers:
    """Test suite for supermarket service helper methods."""

    def test_check_code_exists_true(self, db_session, sample_supermarket):
        """Test checking if supermarket code exists when it does."""
        service = SupermarketService(db_session)
        assert service.check_code_exists("SMKT001") is True

    def test_check_code_exists_false(self, db_session):
        """Test checking if supermarket code exists when it doesn't."""
        service = SupermarketService(db_session)
        assert service.check_code_exists("NONEXISTENT") is False

