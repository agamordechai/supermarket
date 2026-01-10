"""
Pytest configuration and fixtures for Analytics Service tests.
"""
import os
import pytest
from decimal import Decimal
from datetime import datetime, timezone, timedelta
import uuid as uuid_module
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
def sample_data(db_session):
    """Create comprehensive sample data for analytics testing."""
    # Create supermarkets
    supermarkets = []
    for i, code in enumerate(["SMKT001", "SMKT002", "SMKT003"], 1):
        sm = Supermarket(
            supermarket_id=code,
            name=f"Supermarket {i}",
            location=f"Location {i}"
        )
        db_session.add(sm)
        supermarkets.append(sm)
    db_session.flush()

    # Create products
    products = []
    product_data = [
        ("milk", Decimal("1.50")),
        ("bread", Decimal("2.00")),
        ("eggs", Decimal("3.00")),
        ("cheese", Decimal("5.00")),
        ("yogurt", Decimal("1.20")),
    ]
    for name, price in product_data:
        p = Product(product_name=name, unit_price=price)
        db_session.add(p)
        products.append(p)
    db_session.flush()

    # Create customers with varying purchase counts
    customers = []
    for i in range(5):
        c = Customer(
            user_id=uuid_module.uuid4(),
            first_name=f"Customer{i}",
            last_name=f"Test{i}"
        )
        db_session.add(c)
        customers.append(c)
    db_session.flush()

    # Create purchases
    now = datetime.now(timezone.utc)
    purchases = []

    # Customer 0: 5 purchases (loyal)
    for j in range(5):
        p = Purchase(
            supermarket_id=supermarkets[0].id,
            customer_id=customers[0].id,
            timestamp=now - timedelta(days=j),
            total_amount=Decimal("6.50")
        )
        db_session.add(p)
        db_session.flush()
        # Add items
        item = PurchaseItem(
            purchase_id=p.id,
            product_id=products[0].id,
            quantity=2,
            unit_price=products[0].unit_price,
            subtotal=products[0].unit_price * 2
        )
        db_session.add(item)
        item = PurchaseItem(
            purchase_id=p.id,
            product_id=products[1].id,
            quantity=1,
            unit_price=products[1].unit_price,
            subtotal=products[1].unit_price
        )
        db_session.add(item)
        purchases.append(p)

    # Customer 1: 3 purchases (loyal)
    for j in range(3):
        p = Purchase(
            supermarket_id=supermarkets[1].id,
            customer_id=customers[1].id,
            timestamp=now - timedelta(days=j * 2),
            total_amount=Decimal("5.00")
        )
        db_session.add(p)
        db_session.flush()
        item = PurchaseItem(
            purchase_id=p.id,
            product_id=products[2].id,
            quantity=1,
            unit_price=products[2].unit_price,
            subtotal=products[2].unit_price
        )
        db_session.add(item)
        purchases.append(p)

    # Customer 2: 2 purchases (not loyal)
    for j in range(2):
        p = Purchase(
            supermarket_id=supermarkets[2].id,
            customer_id=customers[2].id,
            timestamp=now - timedelta(days=j * 3),
            total_amount=Decimal("3.50")
        )
        db_session.add(p)
        db_session.flush()
        item = PurchaseItem(
            purchase_id=p.id,
            product_id=products[0].id,
            quantity=1,
            unit_price=products[0].unit_price,
            subtotal=products[0].unit_price
        )
        db_session.add(item)
        purchases.append(p)

    # Customer 3: 1 purchase
    p = Purchase(
        supermarket_id=supermarkets[0].id,
        customer_id=customers[3].id,
        timestamp=now,
        total_amount=Decimal("5.00")
    )
    db_session.add(p)
    db_session.flush()
    item = PurchaseItem(
        purchase_id=p.id,
        product_id=products[3].id,
        quantity=1,
        unit_price=products[3].unit_price,
        subtotal=products[3].unit_price
    )
    db_session.add(item)
    purchases.append(p)

    db_session.commit()

    return {
        "supermarkets": supermarkets,
        "products": products,
        "customers": customers,
        "purchases": purchases,
    }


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
    customer = Customer(
        user_id=uuid_module.uuid4(),
        first_name="John",
        last_name="Doe",
        email="john.doe@example.com"
    )
    db_session.add(customer)
    db_session.commit()
    db_session.refresh(customer)
    return customer


@pytest.fixture
def sample_data_with_categories(db_session):
    """Create sample data with product categories for testing."""
    now = datetime.now(timezone.utc)

    # Create supermarket
    supermarket = Supermarket(
        supermarket_id="SMKT001",
        name="Test Supermarket",
        location="Test Location"
    )
    db_session.add(supermarket)
    db_session.flush()

    # Create products with categories
    products = [
        Product(product_name="milk", unit_price=Decimal("1.50"), category="dairy"),
        Product(product_name="cheese", unit_price=Decimal("5.00"), category="dairy"),
        Product(product_name="bread", unit_price=Decimal("2.00"), category="bakery"),
        Product(product_name="croissant", unit_price=Decimal("3.00"), category="bakery"),
        Product(product_name="apple", unit_price=Decimal("0.50"), category="produce"),
    ]
    for p in products:
        db_session.add(p)
    db_session.flush()

    # Create customer
    customer = Customer(
        user_id=uuid_module.uuid4(),
        first_name="Test",
        last_name="Customer"
    )
    db_session.add(customer)
    db_session.flush()

    # Create purchases with items from different categories
    purchase = Purchase(
        supermarket_id=supermarket.id,
        customer_id=customer.id,
        timestamp=now,
        total_amount=Decimal("12.00")
    )
    db_session.add(purchase)
    db_session.flush()

    # Add items from each category
    for product in products:
        item = PurchaseItem(
            purchase_id=purchase.id,
            product_id=product.id,
            quantity=1,
            unit_price=product.unit_price,
            subtotal=product.unit_price
        )
        db_session.add(item)

    db_session.commit()

    return {
        "supermarket": supermarket,
        "products": products,
        "customer": customer,
        "purchase": purchase,
    }

