"""
Purchase Service - Business Logic Layer
"""
import logging
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session, joinedload

from app.models import Purchase, PurchaseItem, Product, Customer, Supermarket
from app.schemas import PurchaseCreate, PurchaseItemResponse, PurchaseResponse

# Setup logger for this module
logger = logging.getLogger("cash-register-service.services.purchase")


class PurchaseService:
    """
    Service class for purchase-related business logic.

    Manages purchase transactions and order fulfillment for the cash register system.
    Handles purchase creation with full validation, multi-item baskets, and purchase
    history tracking.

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
    Purchase creation validates all entities (supermarket, customer, products) and
    automatically calculates totals. Purchases are immutable after creation; deletion
    removes entire transactions including all items. Supports comprehensive filtering
    and history queries for both customers and supermarket locations.

    Examples
    --------
    >>> from sqlalchemy.orm import Session
    >>> service = PurchaseService(db)
    >>> purchases, total = service.list_purchases(skip=0, limit=100)
    >>> response = service.create_purchase(purchase_in)
    """

    def __init__(self, db: Session):
        self.db = db

    def list_purchases(
        self,
        skip: int = 0,
        limit: int = 100,
        supermarket_id: Optional[int] = None,
        customer_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> tuple[list[Purchase], int]:
        """
        List purchases with pagination and optional filtering.

        Retrieves a paginated list of purchases with flexible filtering by
        supermarket, customer, and date range. Results are ordered by timestamp
        (newest first).

        Parameters
        ----------
        skip : int, default=0
            Number of records to skip for pagination (offset).
        limit : int, default=100
            Maximum number of records to return per page.
        supermarket_id : int, optional
            Filter by specific supermarket location.
        customer_id : int, optional
            Filter by specific customer.
        start_date : datetime, optional
            Filter purchases from this date (inclusive).
        end_date : datetime, optional
            Filter purchases up to this date (inclusive).

        Returns
        -------
        tuple[list[Purchase], int]
            A tuple containing:
            - List of Purchase objects matching the criteria
            - Total count of matching purchases (before pagination)

        Notes
        -----
        Filters can be combined. Results are ordered by timestamp descending
        (newest purchases first).

        Examples
        --------
        >>> service = PurchaseService(db)
        >>> purchases, total = service.list_purchases(skip=0, limit=50)
        >>> # Filter by customer
        >>> customer_purchases, total = service.list_purchases(customer_id=5)
        >>> # Filter by supermarket and date range
        >>> from datetime import datetime
        >>> purchases, total = service.list_purchases(
        ...     supermarket_id=2,
        ...     start_date=datetime(2024, 1, 1),
        ...     end_date=datetime(2024, 1, 31)
        ... )
        """
        logger.debug(
            f"Listing purchases: skip={skip}, limit={limit}, "
            f"supermarket_id={supermarket_id}, customer_id={customer_id}"
        )
        query = self.db.query(Purchase)

        if supermarket_id:
            query = query.filter(Purchase.supermarket_id == supermarket_id)

        if customer_id:
            query = query.filter(Purchase.customer_id == customer_id)

        if start_date:
            query = query.filter(Purchase.timestamp >= start_date)

        if end_date:
            query = query.filter(Purchase.timestamp <= end_date)

        total = query.count()
        purchases = query.order_by(Purchase.timestamp.desc()).offset(skip).limit(limit).all()
        logger.info(f"Retrieved {len(purchases)} purchases (total: {total})")
        return purchases, total

    def get_purchase_by_id(self, purchase_id: int) -> Optional[Purchase]:
        """
        Get a purchase by its ID (without items loaded).

        Parameters
        ----------
        purchase_id : int
            The internal ID of the purchase.

        Returns
        -------
        Purchase or None
            The Purchase object if found, None otherwise. Note: items are not loaded.

        Notes
        -----
        Use get_purchase_with_items() if you need purchase items included.

        Examples
        --------
        >>> purchase = service.get_purchase_by_id(100)
        """
        return self.db.query(Purchase).filter(Purchase.id == purchase_id).first()

    def get_purchase_with_items(self, purchase_id: int) -> Optional[Purchase]:
        """
        Get a purchase by its ID with all items and products loaded.

        Parameters
        ----------
        purchase_id : int
            The internal ID of the purchase.

        Returns
        -------
        Purchase or None
            The Purchase object with all items and related products loaded, or None if not found.

        Notes
        -----
        This uses eager loading (joinedload) for efficiency. Use for displaying complete
        purchase details.

        Examples
        --------
        >>> purchase = service.get_purchase_with_items(100)
        >>> if purchase:
        ...     for item in purchase.items:
        ...         print(f"{item.product.product_name}: {item.quantity}")
        """
        return self.db.query(Purchase).options(
            joinedload(Purchase.items).joinedload(PurchaseItem.product)
        ).filter(Purchase.id == purchase_id).first()

    def get_customer_by_id(self, customer_id: int) -> Optional[Customer]:
        """
        Get a customer by ID.

        Parameters
        ----------
        customer_id : int
            Customer internal ID.

        Returns
        -------
        Customer or None
            The Customer object if found, None otherwise.
        """
        return self.db.query(Customer).filter(Customer.id == customer_id).first()

    def get_supermarket_by_id(self, supermarket_id: int) -> Optional[Supermarket]:
        """
        Get a supermarket by ID.

        Parameters
        ----------
        supermarket_id : int
            Supermarket internal ID.

        Returns
        -------
        Supermarket or None
            The Supermarket object if found, None otherwise.
        """
        return self.db.query(Supermarket).filter(Supermarket.id == supermarket_id).first()

    def get_products_by_ids(self, product_ids: list[int]) -> dict[int, Product]:
        """
        Get products by their IDs as a dictionary.

        Parameters
        ----------
        product_ids : list[int]
            List of product IDs to retrieve.

        Returns
        -------
        dict[int, Product]
            Dictionary mapping product_id to Product object.
        """
        products = self.db.query(Product).filter(Product.id.in_(product_ids)).all()
        return {p.id: p for p in products}

    def build_purchase_response(self, purchase: Purchase) -> PurchaseResponse:
        """
        Build a PurchaseResponse from a Purchase with items loaded.

        Constructs a complete response object with all items and product information,
        suitable for API responses.

        Parameters
        ----------
        purchase : Purchase
            A Purchase object with items already loaded (use get_purchase_with_items).

        Returns
        -------
        PurchaseResponse
            A complete purchase response with all items and product details.

        Examples
        --------
        >>> purchase = service.get_purchase_with_items(100)
        >>> response = service.build_purchase_response(purchase)
        """
        items = []
        for item in purchase.items:
            items.append(PurchaseItemResponse(
                id=item.id,
                purchase_id=item.purchase_id,
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price=item.unit_price,
                subtotal=item.subtotal,
                product_name=item.product.product_name if item.product else None,
            ))

        return PurchaseResponse(
            id=purchase.id,
            supermarket_id=purchase.supermarket_id,
            customer_id=purchase.customer_id,
            timestamp=purchase.timestamp,
            total_amount=purchase.total_amount,
            created_at=purchase.created_at,
            items=items,
        )

    def create_purchase(self, purchase_in: PurchaseCreate) -> PurchaseResponse:
        """
        Create a new purchase transaction.

        Simulates a complete cash register transaction with comprehensive validation
        and automatic price calculation. Validates all entities and creates purchase
        with items atomically.

        Parameters
        ----------
        purchase_in : PurchaseCreate
            Purchase creation data containing:
            - supermarket_id : int - Location of purchase
            - customer_id : int - Customer making the purchase
            - items : list[PurchaseItemCreate] - Items being purchased
            - timestamp : datetime, optional - Transaction time (defaults to now)

        Returns
        -------
        PurchaseResponse
            Complete purchase response with all items, calculated totals, and
            product details.

        Raises
        ------
        ValueError
            If supermarket not found, customer not found, products not found,
            or no items provided.

        Notes
        -----
        - All validations occur before any database writes
        - Unit prices are fetched from current product records
        - Totals are calculated automatically from item prices
        - Timestamp defaults to current UTC time if not provided
        - Transaction is atomic; either all or nothing is created
        - Each item can only have a quantity of 1 (one unit per product)

        Examples
        --------
        >>> from app.schemas import PurchaseCreate, PurchaseItemCreate
        >>> items = [
        ...     PurchaseItemCreate(product_id=1, quantity=1),
        ...     PurchaseItemCreate(product_id=5, quantity=1)
        ... ]
        >>> purchase_data = PurchaseCreate(
        ...     supermarket_id=1,
        ...     customer_id=10,
        ...     items=items
        ... )
        >>> response = service.create_purchase(purchase_data)
        """
        logger.info(
            f"Creating purchase: supermarket_id={purchase_in.supermarket_id}, "
            f"customer_id={purchase_in.customer_id}, items={len(purchase_in.items)}"
        )

        # Validate supermarket exists
        supermarket = self.get_supermarket_by_id(purchase_in.supermarket_id)
        if not supermarket:
            logger.warning(f"Purchase creation failed: supermarket {purchase_in.supermarket_id} not found")
            raise ValueError("Supermarket not found")

        # Validate customer exists
        customer = self.get_customer_by_id(purchase_in.customer_id)
        if not customer:
            logger.warning(f"Purchase creation failed: customer {purchase_in.customer_id} not found")
            raise ValueError("Customer not found")

        # Validate items are provided
        if not purchase_in.items:
            logger.warning("Purchase creation failed: no items provided")
            raise ValueError("At least one item is required")

        # Fetch all products and validate
        product_ids = [item.product_id for item in purchase_in.items]
        products_dict = self.get_products_by_ids(product_ids)

        # Check all products exist
        missing_products = set(product_ids) - set(products_dict.keys())
        if missing_products:
            logger.warning(f"Purchase creation failed: products not found: {list(missing_products)}")
            raise ValueError(f"Products not found: {list(missing_products)}")

        # Use provided timestamp or current time
        timestamp = purchase_in.timestamp or datetime.now(timezone.utc)

        # Calculate total and create purchase items
        total_amount = Decimal("0.00")
        purchase_items_data = []

        for item_in in purchase_in.items:
            product = products_dict[item_in.product_id]
            unit_price = product.unit_price
            subtotal = unit_price * item_in.quantity
            total_amount += subtotal

            purchase_items_data.append({
                "product_id": item_in.product_id,
                "quantity": item_in.quantity,
                "unit_price": unit_price,
                "subtotal": subtotal,
            })

        # Create purchase
        purchase = Purchase(
            supermarket_id=purchase_in.supermarket_id,
            customer_id=purchase_in.customer_id,
            timestamp=timestamp,
            total_amount=total_amount,
        )
        self.db.add(purchase)
        self.db.flush()  # Get the purchase ID

        # Create purchase items
        items_response = []
        for item_data in purchase_items_data:
            purchase_item = PurchaseItem(
                purchase_id=purchase.id,
                product_id=item_data["product_id"],
                quantity=item_data["quantity"],
                unit_price=item_data["unit_price"],
                subtotal=item_data["subtotal"],
            )
            self.db.add(purchase_item)
            self.db.flush()

            product = products_dict[item_data["product_id"]]
            items_response.append(PurchaseItemResponse(
                id=purchase_item.id,
                purchase_id=purchase.id,
                product_id=item_data["product_id"],
                quantity=item_data["quantity"],
                unit_price=item_data["unit_price"],
                subtotal=item_data["subtotal"],
                product_name=product.product_name,
            ))

        self.db.commit()
        self.db.refresh(purchase)

        logger.info(
            f"Purchase created successfully: id={purchase.id}, "
            f"total_amount={purchase.total_amount}, items={len(items_response)}"
        )

        return PurchaseResponse(
            id=purchase.id,
            supermarket_id=purchase.supermarket_id,
            customer_id=purchase.customer_id,
            timestamp=purchase.timestamp,
            total_amount=purchase.total_amount,
            created_at=purchase.created_at,
            items=items_response,
        )

    def delete_purchase(self, purchase_id: int) -> bool:
        """
        Delete a purchase and all its items.

        Permanently removes a complete transaction including all items.

        Parameters
        ----------
        purchase_id : int
            The internal ID of the purchase to delete.

        Returns
        -------
        bool
            True if purchase was deleted, False if purchase not found.

        Examples
        --------
        >>> deleted = service.delete_purchase(100)
        >>> if deleted:
        ...     print("Transaction removed")
        """
        logger.info(f"Attempting to delete purchase: id={purchase_id}")
        purchase = self.get_purchase_by_id(purchase_id)
        if not purchase:
            logger.warning(f"Delete failed: purchase {purchase_id} not found")
            return False

        self.db.delete(purchase)
        self.db.commit()
        logger.info(f"Purchase deleted successfully: id={purchase_id}")
        return True

    def get_customer_purchase_history(
        self,
        customer_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[Purchase], int, bool]:
        """
        Get purchase history for a specific customer.

        Retrieves all purchases by a customer with pagination, ordered by
        timestamp (newest first).

        Parameters
        ----------
        customer_id : int
            The customer ID to fetch history for.
        skip : int, default=0
            Number of records to skip for pagination.
        limit : int, default=100
            Maximum number of records to return.

        Returns
        -------
        tuple[list[Purchase], int, bool]
            A tuple containing:
            - List of Purchase objects
            - Total count of customer's purchases
            - Boolean indicating if customer exists

        Notes
        -----
        If customer doesn't exist, returns empty list, 0 count, and False flag.

        Examples
        --------
        >>> purchases, total, exists = service.get_customer_purchase_history(
        ...     customer_id=5,
        ...     skip=0,
        ...     limit=20
        ... )
        >>> if exists:
        ...     print(f"Customer has {total} purchases")
        """
        # Validate customer exists
        customer = self.get_customer_by_id(customer_id)
        if not customer:
            return [], 0, False

        query = self.db.query(Purchase).filter(Purchase.customer_id == customer_id)
        total = query.count()
        purchases = query.order_by(Purchase.timestamp.desc()).offset(skip).limit(limit).all()
        return purchases, total, True

    def get_supermarket_transactions(
        self,
        supermarket_id: int,
        skip: int = 0,
        limit: int = 100,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> tuple[list[Purchase], int, bool]:
        """
        Get all transactions for a specific supermarket.

        Retrieves all purchases at a location with optional date filtering and
        pagination, ordered by timestamp (newest first).

        Parameters
        ----------
        supermarket_id : int
            The supermarket location ID.
        skip : int, default=0
            Number of records to skip for pagination.
        limit : int, default=100
            Maximum number of records to return.
        start_date : datetime, optional
            Filter transactions from this date (inclusive).
        end_date : datetime, optional
            Filter transactions up to this date (inclusive).

        Returns
        -------
        tuple[list[Purchase], int, bool]
            A tuple containing:
            - List of Purchase objects matching criteria
            - Total count of matching transactions
            - Boolean indicating if supermarket exists

        Notes
        -----
        If supermarket doesn't exist, returns empty list, 0 count, and False flag.
        Date filters can be used independently or together.

        Examples
        --------
        >>> from datetime import datetime
        >>> purchases, total, exists = service.get_supermarket_transactions(
        ...     supermarket_id=1,
        ...     start_date=datetime(2024, 1, 1),
        ...     end_date=datetime(2024, 1, 31)
        ... )
        >>> if exists:
        ...     print(f"Location had {total} transactions in January")
        """
        # Validate supermarket exists
        supermarket = self.get_supermarket_by_id(supermarket_id)
        if not supermarket:
            return [], 0, False

        query = self.db.query(Purchase).filter(Purchase.supermarket_id == supermarket_id)

        if start_date:
            query = query.filter(Purchase.timestamp >= start_date)
        if end_date:
            query = query.filter(Purchase.timestamp <= end_date)

        total = query.count()
        purchases = query.order_by(Purchase.timestamp.desc()).offset(skip).limit(limit).all()
        return purchases, total, True

