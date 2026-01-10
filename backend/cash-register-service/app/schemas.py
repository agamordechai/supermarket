"""
Cash Register Service - Pydantic Schemas

This module defines all request/response schemas for the Cash Register API.
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


# ============================================
# Supermarket Schemas
# ============================================

class SupermarketBase(BaseModel):
    """Base supermarket schema."""
    supermarket_id: str = Field(..., min_length=1, max_length=50)
    name: Optional[str] = Field(None, max_length=255)
    location: Optional[str] = Field(None, max_length=255)


class SupermarketCreate(SupermarketBase):
    """Schema for creating a supermarket."""
    pass


class SupermarketUpdate(BaseModel):
    """Schema for updating a supermarket."""
    name: Optional[str] = Field(None, max_length=255)
    location: Optional[str] = Field(None, max_length=255)


class SupermarketResponse(SupermarketBase):
    """Schema for supermarket response."""
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ============================================
# Product Schemas
# ============================================

class ProductBase(BaseModel):
    """Base product schema."""
    product_name: str = Field(..., min_length=1, max_length=255)
    unit_price: Decimal = Field(..., ge=0, decimal_places=2)
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=100)


class ProductCreate(ProductBase):
    """Schema for creating a product."""
    pass


class ProductUpdate(BaseModel):
    """Schema for updating a product."""
    product_name: Optional[str] = Field(None, min_length=1, max_length=255)
    unit_price: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=100)


class ProductResponse(ProductBase):
    """Schema for product response."""
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ============================================
# Customer Schemas
# ============================================

class CustomerBase(BaseModel):
    """Base customer schema."""
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    email: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)


class CustomerCreate(CustomerBase):
    """Schema for creating a customer."""
    user_id: Optional[UUID] = None  # If not provided, will be auto-generated


class CustomerUpdate(CustomerBase):
    """Schema for updating a customer."""
    pass


class CustomerResponse(CustomerBase):
    """Schema for customer response."""
    id: int
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ============================================
# Purchase Item Schemas
# ============================================

class PurchaseItemBase(BaseModel):
    """Base purchase item schema."""
    product_id: int
    quantity: int = Field(..., ge=1)
    unit_price: Decimal = Field(..., ge=0, decimal_places=2)


class PurchaseItemCreate(BaseModel):
    """Schema for creating a purchase item.

    Note: quantity is fixed at 1 - each product can only be purchased once per transaction.
    """
    product_id: int
    quantity: int = Field(1, ge=1, le=1)


class PurchaseItemResponse(PurchaseItemBase):
    """Schema for purchase item response."""
    id: int
    purchase_id: int
    subtotal: Decimal
    product_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ============================================
# Purchase Schemas
# ============================================

class PurchaseBase(BaseModel):
    """Base purchase schema."""
    supermarket_id: int
    customer_id: int
    timestamp: datetime


class PurchaseCreate(BaseModel):
    """Schema for creating a purchase."""
    supermarket_id: int
    customer_id: int
    items: list[PurchaseItemCreate]
    timestamp: Optional[datetime] = None  # If not provided, use current time


class PurchaseResponse(PurchaseBase):
    """Schema for purchase response."""
    id: int
    total_amount: Decimal
    created_at: datetime
    items: list[PurchaseItemResponse] = []

    model_config = ConfigDict(from_attributes=True)


class PurchaseSummary(BaseModel):
    """Schema for purchase summary (without items)."""
    id: int
    supermarket_id: int
    customer_id: int
    timestamp: datetime
    total_amount: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ============================================
# Pagination & List Schemas
# ============================================

class PaginationParams(BaseModel):
    """Pagination parameters."""
    skip: int = Field(0, ge=0)
    limit: int = Field(100, ge=1, le=1000)


class PaginatedResponse(BaseModel):
    """Generic paginated response."""
    total: int
    skip: int
    limit: int


class ProductListResponse(PaginatedResponse):
    """Paginated product list response."""
    items: list[ProductResponse]


class CustomerListResponse(PaginatedResponse):
    """Paginated customer list response."""
    items: list[CustomerResponse]


class PurchaseListResponse(PaginatedResponse):
    """Paginated purchase list response."""
    items: list[PurchaseSummary]


class SupermarketListResponse(PaginatedResponse):
    """Paginated supermarket list response."""
    items: list[SupermarketResponse]


# ============================================
# Health & Status Schemas
# ============================================

class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    service: str
    database: Optional[str] = None

