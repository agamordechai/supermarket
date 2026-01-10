"""
Products API Router

Provides endpoints for product catalog management including creation, listing,
lookup, updates, deletion, and category management. Supports filtering by
category and product name search.

Features
--------
- Product CRUD operations
- Lookup by internal ID or product name
- Pagination and search functionality
- Category management and listing
- Automatic name normalization

Notes
-----
All endpoints require a database session via dependency injection. Product names
are normalized (lowercase, trimmed) and must be unique. Categories are optional
and can be used to organize products.

Examples
--------
Common endpoint patterns::

    GET /api/products
    GET /api/products/{product_id}
    GET /api/products/by-name/{product_name}
    GET /api/products/categories/list
    POST /api/products
    PUT /api/products/{product_id}
    DELETE /api/products/{product_id}
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.models import get_db
from app.schemas import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
)
from app.services import ProductService

router = APIRouter(prefix="/products", tags=["products"])


def get_product_service(db: Session = Depends(get_db)) -> ProductService:
    """
    Dependency to get product service instance.

    FastAPI dependency that provides a ProductService instance configured with
    the current database session.

    Parameters
    ----------
    db : Session
        SQLAlchemy database session provided by FastAPI dependency injection.

    Returns
    -------
    ProductService
        A service instance ready to execute product operations.

    Examples
    --------
    This dependency is used internally in endpoint handlers::

        @router.get("/products")
        def list_products(service: ProductService = Depends(get_product_service)):
            return service.list_products()
    """
    return ProductService(db)


@router.get("", response_model=ProductListResponse)
def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[str] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search by product name"),
    service: ProductService = Depends(get_product_service),
):
    """
    List all products with pagination and optional filtering.

    Retrieves a paginated list of products with optional filtering by category
    and text search by product name.

    Parameters
    ----------
    skip : int, default=0
        Number of records to skip for pagination. Range: >= 0.
    limit : int, default=100
        Maximum records to return per page. Range: 1-1000.
    category : str, optional
        Filter by exact category match (case-sensitive).
    search : str, optional
        Search string for product names (case-insensitive partial matching).
    service : ProductService
        Injected product service instance.

    Returns
    -------
    ProductListResponse
        Paginated list response containing:
        - total : int - Total matching products (before pagination)
        - skip : int - Number of skipped records
        - limit : int - Maximum records requested
        - items : list[Product] - Product records for this page

    Examples
    --------
    To list all products::

        GET /api/products

    To list with custom pagination::

        GET /api/products?skip=20&limit=50

    To filter by category::

        GET /api/products?category=Dairy

    To search for products::

        GET /api/products?search=bread

    Response::

        {
            "total": 500,
            "skip": 0,
            "limit": 100,
            "items": [
                {
                    "id": 1,
                    "product_name": "fresh bread",
                    "unit_price": "3.99",
                    "description": "Freshly baked daily",
                    "category": "Bakery",
                    "created_at": "2025-01-08T10:00:00",
                    "updated_at": "2025-01-08T10:00:00"
                },
                ...
            ]
        }
    """
    products, total = service.list_products(
        skip=skip, limit=limit, category=category, search=search
    )

    return ProductListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=products,
    )


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):
    """
    Get a product by ID.

    Retrieves a single product's complete information by internal ID.

    Parameters
    ----------
    product_id : int
        The internal ID of the product to retrieve.
    service : ProductService
        Injected product service instance.

    Returns
    -------
    ProductResponse
        Product object with all fields.

    Raises
    ------
    404 Not Found
        If product with given ID does not exist.

    Examples
    --------
    To fetch product details::

        GET /api/products/42

    Response::

        {
            "id": 42,
            "product_name": "fresh bread",
            "unit_price": "3.99",
            "description": "Freshly baked daily",
            "category": "Bakery",
            "created_at": "2025-01-08T10:00:00",
            "updated_at": "2025-01-08T10:00:00"
        }
    """
    product = service.get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/by-name/{product_name}", response_model=ProductResponse)
def get_product_by_name(
    product_name: str,
    service: ProductService = Depends(get_product_service),
):
    """
    Get a product by name.

    Retrieves a product by name (case-insensitive, whitespace trimmed).

    Parameters
    ----------
    product_name : str
        The product name to search for. Will be normalized before lookup.
    service : ProductService
        Injected product service instance.

    Returns
    -------
    ProductResponse
        Product object with all fields.

    Raises
    ------
    404 Not Found
        If product with given name does not exist.

    Notes
    -----
    Product names are normalized (lowercase, whitespace trimmed) before comparison.
    'Fresh Bread', 'fresh bread', and ' FRESH BREAD ' all match the same product.

    Examples
    --------
    To fetch product by name::

        GET /api/products/by-name/Fresh%20Bread

    Response::

        {
            "id": 42,
            "product_name": "fresh bread",
            "unit_price": "3.99",
            "description": "Freshly baked daily",
            "category": "Bakery",
            "created_at": "2025-01-08T10:00:00",
            "updated_at": "2025-01-08T10:00:00"
        }
    """
    product = service.get_product_by_name(product_name)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("", response_model=ProductResponse, status_code=201)
def create_product(
    product_in: ProductCreate,
    service: ProductService = Depends(get_product_service),
):
    """
    Create a new product.

    Creates a new product with automatic name normalization. Product names
    must be unique.

    Parameters
    ----------
    product_in : ProductCreate
        Product creation data:
        - product_name : str - Name of the product (will be normalized)
        - unit_price : Decimal - Price per unit
        - description : str, optional
        - category : str, optional

    Returns
    -------
    ProductResponse
        The created product object with all fields populated.

    Raises
    ------
    400 Bad Request
        If product name already exists (after normalization).
    422 Unprocessable Entity
        If request body validation fails.

    Examples
    --------
    To create a new product::

        POST /api/products
        {
            "product_name": "Fresh Bread",
            "unit_price": "3.99",
            "description": "Freshly baked daily",
            "category": "Bakery"
        }

    Response (201 Created)::

        {
            "id": 1,
            "product_name": "fresh bread",
            "unit_price": "3.99",
            "description": "Freshly baked daily",
            "category": "Bakery",
            "created_at": "2025-01-10T10:00:00",
            "updated_at": "2025-01-10T10:00:00"
        }
    """
    try:
        product = service.create_product(product_in)
        return product
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_in: ProductUpdate,
    service: ProductService = Depends(get_product_service),
):
    """
    Update a product.

    Updates one or more product fields. Only provided fields are updated
    (partial updates). Product name is normalized if provided.

    Parameters
    ----------
    product_id : int
        The ID of the product to update.
    product_in : ProductUpdate
        Update data with fields to change. All fields are optional.

    Returns
    -------
    ProductResponse
        The updated product object.

    Raises
    ------
    404 Not Found
        If product with given ID does not exist.
    400 Bad Request
        If product name already exists for another product.

    Examples
    --------
    To update a product's price::

        PUT /api/products/42
        {
            "unit_price": "4.99"
        }

    Response::

        {
            "id": 42,
            "product_name": "fresh bread",
            "unit_price": "4.99",
            "description": "Freshly baked daily",
            "category": "Bakery",
            "created_at": "2025-01-08T10:00:00",
            "updated_at": "2025-01-10T15:30:00"
        }
    """
    try:
        product = service.update_product(product_id, product_in)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{product_id}", status_code=204)
def delete_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):
    """
    Delete a product.

    Permanently removes a product from the database.

    Parameters
    ----------
    product_id : int
        The ID of the product to delete.

    Raises
    ------
    404 Not Found
        If product with given ID does not exist.

    Returns
    -------
    None
        No content returned on successful deletion (status 204).

    Examples
    --------
    To delete a product::

        DELETE /api/products/42

    Response (204 No Content)::

        (empty response body)
    """
    if not service.delete_product(product_id):
        raise HTTPException(status_code=404, detail="Product not found")
    return None


@router.get("/categories/list", response_model=list[str])
def list_categories(
    service: ProductService = Depends(get_product_service),
):
    """
    List all unique product categories.

    Retrieves all unique category names used by products in the database.

    Parameters
    ----------
    service : ProductService
        Injected product service instance.

    Returns
    -------
    list[str]
        List of unique category names (excluding null/None values).

    Examples
    --------
    To fetch available categories::

        GET /api/products/categories/list

    Response::

        ["Bakery", "Dairy", "Fresh Produce", "Beverages", "Frozen Foods"]
    """
    return service.list_categories()
