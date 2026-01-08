"""
Product Service - Business Logic Layer
"""
from typing import Optional

from sqlalchemy.orm import Session

from app.models import Product
from app.schemas import ProductCreate, ProductUpdate


class ProductService:
    """Service class for product-related business logic."""

    def __init__(self, db: Session):
        self.db = db

    def list_products(
        self,
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        search: Optional[str] = None,
    ) -> tuple[list[Product], int]:
        """
        List products with pagination and optional filtering.

        Returns:
            Tuple of (products list, total count)
        """
        query = self.db.query(Product)

        if category:
            query = query.filter(Product.category == category)

        if search:
            query = query.filter(Product.product_name.ilike(f"%{search}%"))

        total = query.count()
        products = query.offset(skip).limit(limit).all()
        return products, total

    def get_product_by_id(self, product_id: int) -> Optional[Product]:
        """Get a product by its internal ID."""
        return self.db.query(Product).filter(Product.id == product_id).first()

    def get_product_by_name(self, product_name: str) -> Optional[Product]:
        """Get a product by its name (case-insensitive, trimmed)."""
        return self.db.query(Product).filter(
            Product.product_name == product_name.lower().strip()
        ).first()

    def get_products_by_ids(self, product_ids: list[int]) -> dict[int, Product]:
        """
        Get multiple products by their IDs.

        Returns:
            Dictionary mapping product_id to Product
        """
        products = self.db.query(Product).filter(Product.id.in_(product_ids)).all()
        return {p.id: p for p in products}

    def check_product_name_exists(
        self,
        product_name: str,
        exclude_id: Optional[int] = None,
    ) -> bool:
        """Check if a product with the given name exists."""
        normalized_name = product_name.lower().strip()
        query = self.db.query(Product).filter(Product.product_name == normalized_name)
        if exclude_id is not None:
            query = query.filter(Product.id != exclude_id)
        return query.first() is not None

    def create_product(self, product_in: ProductCreate) -> Product:
        """
        Create a new product.

        Args:
            product_in: Product creation data

        Returns:
            The created product

        Raises:
            ValueError: If product name already exists
        """
        # Normalize product name
        product_name = product_in.product_name.lower().strip()

        # Check if product already exists
        if self.check_product_name_exists(product_name):
            raise ValueError(f"Product '{product_name}' already exists")

        product = Product(
            product_name=product_name,
            unit_price=product_in.unit_price,
            description=product_in.description,
            category=product_in.category,
        )
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product

    def update_product(
        self,
        product_id: int,
        product_in: ProductUpdate,
    ) -> Optional[Product]:
        """
        Update an existing product.

        Args:
            product_id: The product's internal ID
            product_in: Update data

        Returns:
            The updated product or None if not found

        Raises:
            ValueError: If product name already exists for another product
        """
        product = self.get_product_by_id(product_id)
        if not product:
            return None

        update_data = product_in.model_dump(exclude_unset=True)

        # Normalize product name if provided
        if "product_name" in update_data and update_data["product_name"]:
            update_data["product_name"] = update_data["product_name"].lower().strip()
            # Check for duplicate name
            if self.check_product_name_exists(update_data["product_name"], exclude_id=product_id):
                raise ValueError(f"Product '{update_data['product_name']}' already exists")

        for field, value in update_data.items():
            setattr(product, field, value)

        self.db.commit()
        self.db.refresh(product)
        return product

    def delete_product(self, product_id: int) -> bool:
        """
        Delete a product.

        Returns:
            True if deleted, False if not found
        """
        product = self.get_product_by_id(product_id)
        if not product:
            return False

        self.db.delete(product)
        self.db.commit()
        return True

    def list_categories(self) -> list[str]:
        """List all unique product categories."""
        categories = self.db.query(Product.category).filter(
            Product.category.isnot(None)
        ).distinct().all()
        return [c[0] for c in categories if c[0]]

