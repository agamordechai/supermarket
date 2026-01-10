"""
Pytest configuration and fixtures for Cash Register Service tests.
"""
import os
import pytest
from decimal import Decimal
from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

# Set test environment
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["POSTGRES_HOST"] = "localhost"

import sys
from pathlib import Path
# Add backend directory to path for shared module access
backend_dir = Path(__file__).resolve().parent.parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from shared.models import Base, Supermarket, Product, Customer, Purchase, PurchaseItem
from shared.connection import get_db


# Create test database engine
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database override."""
    from app.main import app

    app.dependency_overrides[get_db] = lambda: db_session

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_supermarket(db_session):
    """Create a sample supermarket for testing."""
    supermarket = Supermarket(
        supermarket_id="SMKT001",
        name="Test Supermarket",
        location="Test Location"
    )
    db_session.add(supermarket)
    db_session.commit()
    db_session.refresh(supermarket)
    return supermarket


@pytest.fixture
def sample_products(db_session):
    """Create sample products for testing."""
    products = [
        Product(product_name="milk", unit_price=Decimal("1.50")),
        Product(product_name="bread", unit_price=Decimal("2.00")),
        Product(product_name="eggs", unit_price=Decimal("3.00")),
    ]
    for product in products:
        db_session.add(product)
    db_session.commit()
    for product in products:
        db_session.refresh(product)
    return products


@pytest.fixture
def sample_customer(db_session):
    """Create a sample customer for testing."""
    import uuid
    customer = Customer(
        user_id=uuid.uuid4(),
        first_name="John",
        last_name="Doe",
        email="john.doe@example.com"
    )
    db_session.add(customer)
    db_session.commit()
    db_session.refresh(customer)
    return customer


@pytest.fixture
def sample_purchase(db_session, sample_supermarket, sample_customer, sample_products):
    """Create a sample purchase for testing."""
    purchase = Purchase(
        supermarket_id=sample_supermarket.id,
        customer_id=sample_customer.id,
        timestamp=datetime.now(timezone.utc),
        total_amount=Decimal("6.50")
    )
    db_session.add(purchase)
    db_session.flush()

    # Add purchase items
    for product in sample_products[:2]:  # Add first two products
        item = PurchaseItem(
            purchase_id=purchase.id,
            product_id=product.id,
            quantity=1,
            unit_price=product.unit_price,
            subtotal=product.unit_price
        )
        db_session.add(item)

    db_session.commit()
    db_session.refresh(purchase)
    return purchase

