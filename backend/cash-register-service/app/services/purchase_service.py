"""
Purchase Service - Business Logic Layer
"""
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session, joinedload

from app.models import Purchase, PurchaseItem, Product, Customer, Supermarket
from app.schemas import PurchaseCreate, PurchaseItemResponse, PurchaseResponse


class PurchaseService:
    """Service class for purchase-related business logic."""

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

        Returns:
            Tuple of (purchases list, total count)
        """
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
        return purchases, total

    def get_purchase_by_id(self, purchase_id: int) -> Optional[Purchase]:
        """Get a purchase by its ID (without items loaded)."""
        return self.db.query(Purchase).filter(Purchase.id == purchase_id).first()

    def get_purchase_with_items(self, purchase_id: int) -> Optional[Purchase]:
        """Get a purchase by its ID with all items and products loaded."""
        return self.db.query(Purchase).options(
            joinedload(Purchase.items).joinedload(PurchaseItem.product)
        ).filter(Purchase.id == purchase_id).first()

    def get_customer_by_id(self, customer_id: int) -> Optional[Customer]:
        """Get a customer by ID."""
        return self.db.query(Customer).filter(Customer.id == customer_id).first()

    def get_supermarket_by_id(self, supermarket_id: int) -> Optional[Supermarket]:
        """Get a supermarket by ID."""
        return self.db.query(Supermarket).filter(Supermarket.id == supermarket_id).first()

    def get_products_by_ids(self, product_ids: list[int]) -> dict[int, Product]:
        """Get products by their IDs as a dictionary."""
        products = self.db.query(Product).filter(Product.id.in_(product_ids)).all()
        return {p.id: p for p in products}

    def build_purchase_response(self, purchase: Purchase) -> PurchaseResponse:
        """Build a PurchaseResponse from a Purchase with items loaded."""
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

        This simulates a cash register transaction:
        - Validates supermarket and customer exist
        - Validates all products exist
        - Calculates prices and totals
        - Creates the purchase and all items

        Args:
            purchase_in: Purchase creation data

        Returns:
            The created purchase with items

        Raises:
            ValueError: If validation fails (supermarket, customer, products not found, or no items)
        """
        # Validate supermarket exists
        supermarket = self.get_supermarket_by_id(purchase_in.supermarket_id)
        if not supermarket:
            raise ValueError("Supermarket not found")

        # Validate customer exists
        customer = self.get_customer_by_id(purchase_in.customer_id)
        if not customer:
            raise ValueError("Customer not found")

        # Validate items are provided
        if not purchase_in.items:
            raise ValueError("At least one item is required")

        # Fetch all products and validate
        product_ids = [item.product_id for item in purchase_in.items]
        products_dict = self.get_products_by_ids(product_ids)

        # Check all products exist
        missing_products = set(product_ids) - set(products_dict.keys())
        if missing_products:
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

        Returns:
            True if deleted, False if not found
        """
        purchase = self.get_purchase_by_id(purchase_id)
        if not purchase:
            return False

        self.db.delete(purchase)
        self.db.commit()
        return True

    def get_customer_purchase_history(
        self,
        customer_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[Purchase], int, bool]:
        """
        Get purchase history for a specific customer.

        Returns:
            Tuple of (purchases list, total count, customer_exists)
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

        Returns:
            Tuple of (purchases list, total count, supermarket_exists)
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

