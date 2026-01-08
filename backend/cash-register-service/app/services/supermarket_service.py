"""
Supermarket Service - Business Logic Layer
"""
from typing import Optional

from sqlalchemy.orm import Session

from app.models import Supermarket
from app.schemas import SupermarketCreate, SupermarketUpdate


class SupermarketService:
    """Service class for supermarket-related business logic."""

    def __init__(self, db: Session):
        self.db = db

    def list_supermarkets(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[Supermarket], int]:
        """
        List supermarkets with pagination.

        Returns:
            Tuple of (supermarkets list, total count)
        """
        total = self.db.query(Supermarket).count()
        supermarkets = self.db.query(Supermarket).offset(skip).limit(limit).all()
        return supermarkets, total

    def get_supermarket_by_id(self, supermarket_id: int) -> Optional[Supermarket]:
        """Get a supermarket by its internal ID."""
        return self.db.query(Supermarket).filter(Supermarket.id == supermarket_id).first()

    def get_supermarket_by_code(self, code: str) -> Optional[Supermarket]:
        """Get a supermarket by its external code (e.g., SMKT001)."""
        return self.db.query(Supermarket).filter(Supermarket.supermarket_id == code).first()

    def check_code_exists(self, code: str) -> bool:
        """Check if a supermarket with the given code exists."""
        return self.db.query(Supermarket).filter(Supermarket.supermarket_id == code).first() is not None

    def create_supermarket(self, supermarket_in: SupermarketCreate) -> Supermarket:
        """
        Create a new supermarket.

        Args:
            supermarket_in: Supermarket creation data

        Returns:
            The created supermarket

        Raises:
            ValueError: If supermarket code already exists
        """
        # Check if supermarket_id already exists
        if self.check_code_exists(supermarket_in.supermarket_id):
            raise ValueError(f"Supermarket with ID '{supermarket_in.supermarket_id}' already exists")

        supermarket = Supermarket(
            supermarket_id=supermarket_in.supermarket_id,
            name=supermarket_in.name,
            location=supermarket_in.location,
        )
        self.db.add(supermarket)
        self.db.commit()
        self.db.refresh(supermarket)
        return supermarket

    def update_supermarket(
        self,
        supermarket_id: int,
        supermarket_in: SupermarketUpdate,
    ) -> Optional[Supermarket]:
        """
        Update an existing supermarket.

        Args:
            supermarket_id: The supermarket's internal ID
            supermarket_in: Update data

        Returns:
            The updated supermarket or None if not found
        """
        supermarket = self.get_supermarket_by_id(supermarket_id)
        if not supermarket:
            return None

        update_data = supermarket_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(supermarket, field, value)

        self.db.commit()
        self.db.refresh(supermarket)
        return supermarket

    def delete_supermarket(self, supermarket_id: int) -> bool:
        """
        Delete a supermarket.

        Returns:
            True if deleted, False if not found
        """
        supermarket = self.get_supermarket_by_id(supermarket_id)
        if not supermarket:
            return False

        self.db.delete(supermarket)
        self.db.commit()
        return True

