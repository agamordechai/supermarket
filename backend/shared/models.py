"""
SQLAlchemy models for the supermarket microservices system.

This module defines all database models used across services:
- Supermarket: Store locations
- Product: Products with pricing
- Customer: Customers with UUID identifiers
- Purchase: Transaction records
- PurchaseItem: Individual items in a purchase
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column, Integer, String, Numeric, DateTime,
    ForeignKey, Text, Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, declarative_base

# Base class for all models
Base = declarative_base()


def utc_now():
    """Return current UTC datetime."""
    return datetime.now(timezone.utc)


class Supermarket(Base):
    """
    Supermarket/Store location model.

    Represents a physical supermarket location in the chain.
    """
    __tablename__ = "supermarkets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    supermarket_id = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="External supermarket identifier (e.g., SMKT001)"
    )
    name = Column(String(255), nullable=True, comment="Supermarket display name")
    location = Column(String(255), nullable=True, comment="Physical location/address")
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    # Relationships
    purchases = relationship(
        "Purchase",
        back_populates="supermarket",
        lazy="dynamic"
    )

    def __repr__(self):
        return f"<Supermarket(id={self.id}, supermarket_id='{self.supermarket_id}', name='{self.name}')>"

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "supermarket_id": self.supermarket_id,
            "name": self.name,
            "location": self.location,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Product(Base):
    """
    Product model with pricing information.

    Represents a product available for purchase.
    """
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_name = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
        comment="Product name (unique identifier)"
    )
    unit_price = Column(
        Numeric(10, 2),
        nullable=False,
        comment="Current unit price"
    )
    description = Column(Text, nullable=True, comment="Product description")
    category = Column(String(100), nullable=True, index=True, comment="Product category")
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    # Relationships
    purchase_items = relationship(
        "PurchaseItem",
        back_populates="product",
        lazy="dynamic"
    )

    def __repr__(self):
        return f"<Product(id={self.id}, product_name='{self.product_name}', unit_price={self.unit_price})>"

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "product_name": self.product_name,
            "unit_price": float(self.unit_price),
            "description": self.description,
            "category": self.category,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Customer(Base):
    """
    Customer model with unique user ID.

    Represents a customer who makes purchases.
    """
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(
        UUID(as_uuid=True),
        unique=True,
        nullable=False,
        index=True,
        default=uuid.uuid4,
        comment="External UUID for the customer"
    )
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    email = Column(String(255), unique=True, nullable=True, index=True)
    phone = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    # Relationships
    purchases = relationship(
        "Purchase",
        back_populates="customer",
        lazy="dynamic"
    )

    def __repr__(self):
        return f"<Customer(id={self.id}, user_id='{self.user_id}')>"

    @property
    def full_name(self):
        """Get full name if available."""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.first_name or self.last_name or None

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "user_id": str(self.user_id),
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "phone": self.phone,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Purchase(Base):
    """
    Purchase/Transaction model.

    Represents a single purchase transaction at a supermarket.
    """
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    supermarket_id = Column(
        Integer,
        ForeignKey("supermarkets.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    customer_id = Column(
        Integer,
        ForeignKey("customers.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    timestamp = Column(
        DateTime,
        nullable=False,
        index=True,
        comment="When the purchase was made"
    )
    total_amount = Column(
        Numeric(10, 2),
        nullable=False,
        comment="Total purchase amount"
    )
    created_at = Column(DateTime, default=utc_now, nullable=False)

    # Relationships
    supermarket = relationship("Supermarket", back_populates="purchases")
    customer = relationship("Customer", back_populates="purchases")
    items = relationship(
        "PurchaseItem",
        back_populates="purchase",
        cascade="all, delete-orphan",
        lazy="joined"
    )

    # Composite indexes for common queries
    __table_args__ = (
        Index('ix_purchases_supermarket_timestamp', 'supermarket_id', 'timestamp'),
        Index('ix_purchases_customer_timestamp', 'customer_id', 'timestamp'),
        Index('ix_purchases_timestamp_desc', timestamp.desc()),
    )

    def __repr__(self):
        return f"<Purchase(id={self.id}, total_amount={self.total_amount}, timestamp='{self.timestamp}')>"

    def to_dict(self, include_items: bool = False):
        """Convert to dictionary."""
        result = {
            "id": self.id,
            "supermarket_id": self.supermarket_id,
            "customer_id": self.customer_id,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "total_amount": float(self.total_amount),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_items:
            result["items"] = [item.to_dict() for item in self.items]
        return result


class PurchaseItem(Base):
    """
    Individual items within a purchase.

    Represents a single line item in a purchase transaction.
    """
    __tablename__ = "purchase_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    purchase_id = Column(
        Integer,
        ForeignKey("purchases.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    product_id = Column(
        Integer,
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(
        Numeric(10, 2),
        nullable=False,
        comment="Price at time of purchase (may differ from current product price)"
    )
    subtotal = Column(
        Numeric(10, 2),
        nullable=False,
        comment="quantity * unit_price"
    )

    # Relationships
    purchase = relationship("Purchase", back_populates="items")
    product = relationship("Product", back_populates="purchase_items")

    # Index for analytics queries
    __table_args__ = (
        Index('ix_purchase_items_product_purchase', 'product_id', 'purchase_id'),
    )

    def __repr__(self):
        return f"<PurchaseItem(id={self.id}, product_id={self.product_id}, quantity={self.quantity})>"

    def to_dict(self):
        """Convert to dictionary."""
        return {
            "id": self.id,
            "purchase_id": self.purchase_id,
            "product_id": self.product_id,
            "quantity": self.quantity,
            "unit_price": float(self.unit_price),
            "subtotal": float(self.subtotal),
            "product_name": self.product.product_name if self.product else None,
        }

