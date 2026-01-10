"""
Product Service - Business Logic Layer
"""
import logging
from typing import Optional

from sqlalchemy.orm import Session

from app.models import Product
from app.schemas import ProductCreate, ProductUpdate

# Setup logger for this module
logger = logging.getLogger("cash-register-service.services.product")


class ProductService:
    """
    Service class for product-related business logic.

    Manages product inventory and catalog operations for the cash register system.
    Handles product CRUD operations, category management, and product lookups with
    automatic name normalization.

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
    Product names are automatically normalized to lowercase and trimmed. Names must be
    unique. Categories are optional and can be used to organize products. Products with
    the same normalized name are considered duplicates.

    Examples
    --------
    >>> from sqlalchemy.orm import Session
    >>> service = ProductService(db)
    >>> products, total = service.list_products(skip=0, limit=100)
    >>> categories = service.list_categories()
    """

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

        Retrieves a paginated list of products with optional filtering by category
        and/or text search.

        Parameters
        ----------
        skip : int, default=0
            Number of records to skip for pagination (offset).
        limit : int, default=100
            Maximum number of records to return per page.
        category : str, optional
            Filter by exact category match (case-sensitive).
        search : str, optional
            Search string for product names (case-insensitive partial matching).

        Returns
        -------
        tuple[list[Product], int]
            A tuple containing:
            - List of Product objects matching the criteria
            - Total count of matching products (before pagination)

        Notes
        -----
        Search performs case-insensitive partial matching on product_name.
        Category filter uses exact matching. Filters can be combined.

        Examples
        --------
        >>> service = ProductService(db)
        >>> products, total = service.list_products(skip=0, limit=20)
        >>> dairy_products, total = service.list_products(category='Dairy')
        >>> milk_products, total = service.list_products(search='milk')
        """
        logger.debug(f"Listing products: skip={skip}, limit={limit}, category={category}, search={search}")
        query = self.db.query(Product)

        if category:
            query = query.filter(Product.category == category)

        if search:
            query = query.filter(Product.product_name.ilike(f"%{search}%"))

        total = query.count()
        products = query.offset(skip).limit(limit).all()
        logger.info(f"Retrieved {len(products)} products (total: {total})")
        return products, total

    def get_product_by_id(self, product_id: int) -> Optional[Product]:
        """
        Get a product by its internal ID.

        Parameters
        ----------
        product_id : int
            The internal database ID of the product.

        Returns
        -------
        Product or None
            The Product object if found, None otherwise.

        Examples
        --------
        >>> product = service.get_product_by_id(42)
        >>> if product:
        ...     print(f"Product: {product.product_name} - ${product.unit_price}")
        """
        return self.db.query(Product).filter(Product.id == product_id).first()

    def get_product_by_name(self, product_name: str) -> Optional[Product]:
        """
        Get a product by its name (case-insensitive, trimmed).

        Parameters
        ----------
        product_name : str
            The product name to search for. Will be normalized to lowercase and trimmed.

        Returns
        -------
        Product or None
            The Product object if found, None otherwise.

        Notes
        -----
        Name comparison is case-insensitive. Input is normalized (lowercase, whitespace trimmed)
        before comparison to match database normalization.

        Examples
        --------
        >>> product = service.get_product_by_name('Fresh Bread')
        >>> # Also matches 'fresh bread' or ' FRESH BREAD '
        """
        return self.db.query(Product).filter(
            Product.product_name == product_name.lower().strip()
        ).first()

    def get_products_by_ids(self, product_ids: list[int]) -> dict[int, Product]:
        """
        Get multiple products by their IDs.

        Parameters
        ----------
        product_ids : list[int]
            List of product IDs to retrieve.

        Returns
        -------
        dict[int, Product]
            Dictionary mapping product_id to Product object. Only found products
            are included in the dictionary.

        Notes
        -----
        If some IDs don't exist, they are simply not included in the returned dict.
        Use set difference to find missing IDs if needed.

        Examples
        --------
        >>> ids = [1, 2, 3, 99]
        >>> products = service.get_products_by_ids(ids)
        >>> missing = set(ids) - set(products.keys())
        """
        products = self.db.query(Product).filter(Product.id.in_(product_ids)).all()
        return {p.id: p for p in products}

    def check_product_name_exists(
        self,
        product_name: str,
        exclude_id: Optional[int] = None,
    ) -> bool:
        """
        Check if a product with the given name exists.

        Parameters
        ----------
        product_name : str
            The product name to check. Will be normalized to lowercase and trimmed.
        exclude_id : int, optional
            If provided, excludes the product with this ID from the check.
            Useful for update operations.

        Returns
        -------
        bool
            True if another product with this name exists, False otherwise.

        Examples
        --------
        >>> exists = service.check_product_name_exists('milk')
        >>> # When updating product 5, check if name is unique excluding product 5
        >>> is_unique = not service.check_product_name_exists('newname', exclude_id=5)
        """
        normalized_name = product_name.lower().strip()
        query = self.db.query(Product).filter(Product.product_name == normalized_name)
        if exclude_id is not None:
            query = query.filter(Product.id != exclude_id)
        return query.first() is not None

    def create_product(self, product_in: ProductCreate) -> Product:
        """
        Create a new product.

        Creates a product record with automatic name normalization (lowercase, trimmed).
        Product names must be unique.

        Parameters
        ----------
        product_in : ProductCreate
            Product creation data containing:
            - product_name : str - Name of the product (will be normalized)
            - unit_price : Decimal - Price per unit
            - description : str, optional - Product description
            - category : str, optional - Product category

        Returns
        -------
        Product
            The created product object with all fields populated.

        Raises
        ------
        ValueError
            If product name already exists (after normalization).

        Examples
        --------
        >>> from app.schemas import ProductCreate
        >>> from decimal import Decimal
        >>> product_data = ProductCreate(
        ...     product_name='Fresh Bread',
        ...     unit_price=Decimal('3.99'),
        ...     category='Bakery'
        ... )
        >>> product = service.create_product(product_data)
        """
        logger.info(f"Creating product: name={product_in.product_name}, price={product_in.unit_price}")

        # Normalize product name
        product_name = product_in.product_name.lower().strip()

        # Check if product already exists
        if self.check_product_name_exists(product_name):
            logger.warning(f"Product creation failed: '{product_name}' already exists")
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
        logger.info(f"Product created successfully: id={product.id}, name={product.product_name}")
        return product

    def update_product(
        self,
        product_id: int,
        product_in: ProductUpdate,
    ) -> Optional[Product]:
        """
        Update an existing product.

        Updates one or more product fields with automatic name normalization.
        Only provided fields are updated (partial updates).

        Parameters
        ----------
        product_id : int
            The internal ID of the product to update.
        product_in : ProductUpdate
            Update data containing only fields to be changed.

        Returns
        -------
        Product or None
            The updated Product object, or None if product not found.

        Raises
        ------
        ValueError
            If product name already exists for another product (after normalization).

        Examples
        --------
        >>> from app.schemas import ProductUpdate
        >>> from decimal import Decimal
        >>> update_data = ProductUpdate(unit_price=Decimal('4.99'))
        >>> updated = service.update_product(42, update_data)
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

        Permanently removes a product from the database.

        Parameters
        ----------
        product_id : int
            The internal ID of the product to delete.

        Returns
        -------
        bool
            True if product was deleted, False if product not found.

        Examples
        --------
        >>> deleted = service.delete_product(42)
        >>> if deleted:
        ...     print("Product removed")
        """
        product = self.get_product_by_id(product_id)
        if not product:
            return False

        self.db.delete(product)
        self.db.commit()
        return True

    def list_categories(self) -> list[str]:
        """
        List all unique product categories.

        Returns
        -------
        list[str]
            List of unique category names (excluding null/None values).
            Categories are sorted by their first occurrence.

        Examples
        --------
        >>> categories = service.list_categories()
        >>> print(f"Available categories: {', '.join(categories)}")
        """
        categories = self.db.query(Product.category).filter(
            Product.category.isnot(None)
        ).distinct().all()
        return [c[0] for c in categories if c[0]]

