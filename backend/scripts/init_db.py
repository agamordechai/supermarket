#!/usr/bin/env python3
"""
Database initialization and CSV data loading script.
This script loads data from CSV files into the PostgreSQL database.
"""
import csv
import os
import sys
from datetime import datetime
from decimal import Decimal
from uuid import UUID

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from shared.database import (
    Base, Supermarket, Product, Customer, Purchase, PurchaseItem,
    DATABASE_URL
)


def get_or_create_supermarket(session, supermarket_id: str) -> Supermarket:
    """Get existing supermarket or create new one."""
    supermarket = session.query(Supermarket).filter_by(supermarket_id=supermarket_id).first()
    if not supermarket:
        supermarket = Supermarket(
            supermarket_id=supermarket_id,
            name=f"Supermarket {supermarket_id[-3:]}",
        )
        session.add(supermarket)
        session.flush()
    return supermarket


def get_or_create_customer(session, user_id: str) -> Customer:
    """Get existing customer or create new one."""
    user_uuid = UUID(user_id)
    customer = session.query(Customer).filter_by(user_id=user_uuid).first()
    if not customer:
        customer = Customer(user_id=user_uuid)
        session.add(customer)
        session.flush()
    return customer


def get_product_by_name(session, product_name: str) -> Product:
    """Get product by name."""
    return session.query(Product).filter_by(product_name=product_name.strip().lower()).first()


def load_products(session, csv_path: str):
    """Load products from CSV file."""
    print(f"Loading products from {csv_path}...")

    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            product_name = row['product_name'].strip().lower()
            unit_price = Decimal(row['unit_price'])

            existing = session.query(Product).filter_by(product_name=product_name).first()
            if existing:
                existing.unit_price = unit_price
            else:
                product = Product(product_name=product_name, unit_price=unit_price)
                session.add(product)

    session.commit()
    count = session.query(Product).count()
    print(f"Loaded {count} products.")


def load_purchases(session, csv_path: str):
    """Load purchases from CSV file."""
    print(f"Loading purchases from {csv_path}...")

    # Create a product cache for faster lookups
    products = {p.product_name: p for p in session.query(Product).all()}

    loaded_count = 0
    skipped_count = 0

    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                # Get or create supermarket
                supermarket = get_or_create_supermarket(session, row['supermarket_id'])

                # Get or create customer
                customer = get_or_create_customer(session, row['user_id'])

                # Parse timestamp
                timestamp = datetime.fromisoformat(row['timestamp'])

                # Parse total amount
                total_amount = Decimal(row['total_amount'])

                # Create purchase
                purchase = Purchase(
                    supermarket_id=supermarket.id,
                    customer_id=customer.id,
                    timestamp=timestamp,
                    total_amount=total_amount
                )
                session.add(purchase)
                session.flush()

                # Parse items and create purchase items
                items_list = row['items_list'].split(',')
                for item_name in items_list:
                    item_name = item_name.strip().lower()
                    product = products.get(item_name)

                    if product:
                        purchase_item = PurchaseItem(
                            purchase_id=purchase.id,
                            product_id=product.id,
                            quantity=1,
                            unit_price=product.unit_price,
                            subtotal=product.unit_price
                        )
                        session.add(purchase_item)
                    else:
                        print(f"Warning: Product '{item_name}' not found, skipping item.")

                loaded_count += 1

                # Commit in batches
                if loaded_count % 500 == 0:
                    session.commit()
                    print(f"  Processed {loaded_count} purchases...")

            except Exception as e:
                print(f"Error processing row: {row}. Error: {e}")
                skipped_count += 1
                session.rollback()

    session.commit()
    print(f"Loaded {loaded_count} purchases ({skipped_count} skipped).")
    print(f"Total customers: {session.query(Customer).count()}")
    print(f"Total purchase items: {session.query(PurchaseItem).count()}")


def main():
    """Main function to initialize database and load data."""
    print("=" * 50)
    print("Supermarket Database Initialization")
    print("=" * 50)

    # Create engine and session
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        # Create tables
        print("\nCreating database tables...")
        Base.metadata.create_all(engine)
        print("Tables created successfully.")

        # Determine data directory
        data_dir = os.environ.get('DATA_DIR', '/app/data')
        if not os.path.exists(data_dir):
            data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data')

        products_csv = os.path.join(data_dir, 'products_list.csv')
        purchases_csv = os.path.join(data_dir, 'purchases.csv')

        # Load products
        if os.path.exists(products_csv):
            load_products(session, products_csv)
        else:
            print(f"Warning: Products file not found: {products_csv}")

        # Load purchases
        if os.path.exists(purchases_csv):
            load_purchases(session, purchases_csv)
        else:
            print(f"Warning: Purchases file not found: {purchases_csv}")

        print("\n" + "=" * 50)
        print("Database initialization completed successfully!")
        print("=" * 50)

    except Exception as e:
        print(f"Error during initialization: {e}")
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()

