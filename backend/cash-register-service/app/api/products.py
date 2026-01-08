"""
Products API Router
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
    """Dependency to get product service instance."""
    return ProductService(db)


@router.get("", response_model=ProductListResponse)
def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[str] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search by product name"),
    service: ProductService = Depends(get_product_service),
):
    """List all products with pagination and optional filtering."""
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
    """Get a product by ID."""
    product = service.get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/by-name/{product_name}", response_model=ProductResponse)
def get_product_by_name(
    product_name: str,
    service: ProductService = Depends(get_product_service),
):
    """Get a product by name."""
    product = service.get_product_by_name(product_name)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("", response_model=ProductResponse, status_code=201)
def create_product(
    product_in: ProductCreate,
    service: ProductService = Depends(get_product_service),
):
    """Create a new product."""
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
    """Update a product."""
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
    """Delete a product."""
    if not service.delete_product(product_id):
        raise HTTPException(status_code=404, detail="Product not found")
    return None


@router.get("/categories/list", response_model=list[str])
def list_categories(
    service: ProductService = Depends(get_product_service),
):
    """List all unique product categories."""
    return service.list_categories()
