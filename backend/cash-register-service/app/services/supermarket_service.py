"""
Supermarket Service - Business Logic Layer
"""
import logging
from typing import Optional

from sqlalchemy.orm import Session

from app.models import Supermarket
from app.schemas import SupermarketCreate, SupermarketUpdate

# Setup logger for this module
logger = logging.getLogger("cash-register-service.services.supermarket")


class SupermarketService:
    """
    Service class for supermarket-related business logic.

    Manages supermarket location and store operations for the cash register system.
    Handles supermarket CRUD operations and location identification using internal IDs
    and external codes.

    Parameters
    ----------
    db : Session
        SQLAlchemy database session for executing queries.

    Attributes
    ----------
    db : Session
        The database session used for all database operations.

    Notes
    -----
    Each supermarket has both an internal database ID and an external code (e.g., 'SMKT001')
    for location identification. External codes must be unique.

    Examples
    --------
    >>> from sqlalchemy.orm import Session
    >>> service = SupermarketService(db)
    >>> supermarkets, total = service.list_supermarkets(skip=0, limit=100)
    >>> store = service.get_supermarket_by_code('SMKT001')
    """

    def __init__(self, db: Session):
        self.db = db

    def list_supermarkets(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[Supermarket], int]:
        """
        List supermarkets with pagination.

        Retrieves a paginated list of all supermarket locations.

        Parameters
        ----------
        skip : int, default=0
            Number of records to skip for pagination (offset).
        limit : int, default=100
            Maximum number of records to return per page.

        Returns
        -------
        tuple[list[Supermarket], int]
            A tuple containing:
            - List of Supermarket objects
            - Total count of all supermarkets

        Examples
        --------
        >>> service = SupermarketService(db)
        >>> supermarkets, total = service.list_supermarkets(skip=0, limit=50)
        >>> print(f"Found {total} locations, showing {len(supermarkets)}")
        """
        logger.debug(f"Listing supermarkets: skip={skip}, limit={limit}")
        total = self.db.query(Supermarket).count()
        supermarkets = self.db.query(Supermarket).offset(skip).limit(limit).all()
        logger.info(f"Retrieved {len(supermarkets)} supermarkets (total: {total})")
        return supermarkets, total

    def get_supermarket_by_id(self, supermarket_id: int) -> Optional[Supermarket]:
        """
        Get a supermarket by its internal ID.

        Parameters
        ----------
        supermarket_id : int
            The internal database ID of the supermarket.

        Returns
        -------
        Supermarket or None
            The Supermarket object if found, None otherwise.

        Examples
        --------
        >>> supermarket = service.get_supermarket_by_id(3)
        >>> if supermarket:
        ...     print(f"Store: {supermarket.name} at {supermarket.location}")
        """
        return self.db.query(Supermarket).filter(Supermarket.id == supermarket_id).first()

    def get_supermarket_by_code(self, code: str) -> Optional[Supermarket]:
        """
        Get a supermarket by its external code (e.g., SMKT001).

        Parameters
        ----------
        code : str
            The external code identifier for the supermarket.

        Returns
        -------
        Supermarket or None
            The Supermarket object if found, None otherwise.

        Examples
        --------
        >>> supermarket = service.get_supermarket_by_code('SMKT001')
        >>> if supermarket:
        ...     print(f"Found: {supermarket.name}")
        """
        return self.db.query(Supermarket).filter(Supermarket.supermarket_id == code).first()

    def check_code_exists(self, code: str) -> bool:
        """
        Check if a supermarket with the given code exists.

        Parameters
        ----------
        code : str
            The external code to check.

        Returns
        -------
        bool
            True if a supermarket with this code exists, False otherwise.

        Examples
        --------
        >>> exists = service.check_code_exists('SMKT001')
        """
        return self.db.query(Supermarket).filter(Supermarket.supermarket_id == code).first() is not None

    def create_supermarket(self, supermarket_in: SupermarketCreate) -> Supermarket:
        """
        Create a new supermarket.

        Creates a supermarket location with a unique external code.

        Parameters
        ----------
        supermarket_in : SupermarketCreate
            Supermarket creation data containing:
            - supermarket_id : str - External code (must be unique)
            - name : str - Store name
            - location : str, optional - Physical location/address

        Returns
        -------
        Supermarket
            The created supermarket object with all fields populated.

        Raises
        ------
        ValueError
            If supermarket code already exists.

        Examples
        --------
        >>> from app.schemas import SupermarketCreate
        >>> store_data = SupermarketCreate(
        ...     supermarket_id='SMKT001',
        ...     name='Downtown Store',
        ...     location='123 Main St'
        ... )
        >>> supermarket = service.create_supermarket(store_data)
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

        Updates one or more supermarket fields. Only provided fields are updated
        (partial updates).

        Parameters
        ----------
        supermarket_id : int
            The internal ID of the supermarket to update.
        supermarket_in : SupermarketUpdate
            Update data containing only fields to be changed.

        Returns
        -------
        Supermarket or None
            The updated Supermarket object, or None if supermarket not found.

        Examples
        --------
        >>> from app.schemas import SupermarketUpdate
        >>> update_data = SupermarketUpdate(name='New Store Name')
        >>> updated = service.update_supermarket(3, update_data)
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

        Permanently removes a supermarket location from the database.

        Parameters
        ----------
        supermarket_id : int
            The internal ID of the supermarket to delete.

        Returns
        -------
        bool
            True if supermarket was deleted, False if supermarket not found.

        Examples
        --------
        >>> deleted = service.delete_supermarket(3)
        >>> if deleted:
        ...     print("Supermarket removed")
        """
        supermarket = self.get_supermarket_by_id(supermarket_id)
        if not supermarket:
            return False

        self.db.delete(supermarket)
        self.db.commit()
        return True

