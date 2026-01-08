"""
Unit tests for Analytics Service.
"""
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from decimal import Decimal
from datetime import datetime, date, timezone, timedelta
import uuid as uuid_module

from app.services.analytics_service import AnalyticsService
from shared.models import Purchase, PurchaseItem, Product, Customer, Supermarket


class TestAnalyticsDashboard:
    """Test suite for dashboard summary operations."""

    def test_dashboard_summary_empty(self, db_session):
        """Test dashboard with no data."""
        service = AnalyticsService(db_session)
        summary = service.get_dashboard_summary()

        assert summary.total_revenue_today == Decimal("0")
        assert summary.transactions_today == 0
        assert summary.total_revenue_this_week == Decimal("0")
        assert summary.transactions_this_week == 0

    def test_dashboard_summary_with_data(self, db_session, sample_data):
        """Test dashboard with sample data."""
        service = AnalyticsService(db_session)
        summary = service.get_dashboard_summary()

        # Should have some revenue and transactions
        assert summary.total_revenue_today >= Decimal("0")
        assert summary.transactions_today >= 0
        assert summary.active_customers_this_month >= 0


class TestAnalyticsSalesSummary:
    """Test suite for sales summary operations."""

    def test_sales_summary_empty(self, db_session):
        """Test sales summary with no data."""
        service = AnalyticsService(db_session)
        summary = service.get_sales_summary()

        assert summary.total_revenue == Decimal("0")
        assert summary.total_transactions == 0
        assert summary.total_items_sold == 0
        assert summary.average_transaction_value == Decimal("0.00")

    def test_sales_summary_with_data(self, db_session, sample_data):
        """Test sales summary with sample data."""
        service = AnalyticsService(db_session)
        summary = service.get_sales_summary()

        assert summary.total_revenue > Decimal("0")
        assert summary.total_transactions > 0
        assert summary.total_items_sold > 0
        assert summary.average_transaction_value > Decimal("0")

    def test_sales_summary_with_date_filter(self, db_session, sample_data):
        """Test sales summary with date filters."""
        service = AnalyticsService(db_session)

        # Filter to a date range
        start_date = datetime.now(timezone.utc) - timedelta(days=1)
        summary = service.get_sales_summary(start_date=start_date)

        assert summary.period_start == start_date

    def test_sales_summary_with_supermarket_filter(self, db_session, sample_data):
        """Test sales summary filtered by supermarket."""
        service = AnalyticsService(db_session)

        # Filter by supermarket
        summary = service.get_sales_summary(supermarket_id=1)

        # Should have data (customer 0 makes purchases at supermarket 1)
        assert summary.total_transactions >= 0


class TestAnalyticsDailySales:
    """Test suite for daily sales operations."""

    def test_daily_sales_empty(self, db_session):
        """Test daily sales with no data."""
        service = AnalyticsService(db_session)
        response = service.get_daily_sales()

        assert response.data == []
        assert response.total_days == 0

    def test_daily_sales_with_data(self, db_session, sample_data):
        """Test daily sales with sample data."""
        service = AnalyticsService(db_session)
        response = service.get_daily_sales()

        assert response.total_days > 0
        assert len(response.data) > 0

        # Each day should have revenue and transaction count
        for day in response.data:
            assert day.revenue is not None
            assert day.transaction_count is not None

    def test_daily_sales_with_date_range(self, db_session, sample_data):
        """Test daily sales with date range filter."""
        service = AnalyticsService(db_session)

        today = date.today()
        start_date = today - timedelta(days=7)
        response = service.get_daily_sales(start_date=start_date, end_date=today)

        assert all(start_date <= d.date <= today for d in response.data)


class TestAnalyticsHourlySales:
    """Test suite for hourly sales operations."""

    def test_hourly_sales_empty(self, db_session):
        """Test hourly sales with no data."""
        service = AnalyticsService(db_session)
        response = service.get_hourly_sales()

        assert response.data == []

    def test_hourly_sales_with_data(self, db_session, sample_data):
        """Test hourly sales with sample data."""
        service = AnalyticsService(db_session)
        response = service.get_hourly_sales(target_date=date.today())

        # Check structure of response
        for hour_data in response.data:
            assert 0 <= hour_data.hour <= 23
            assert hour_data.revenue is not None
            assert hour_data.transaction_count >= 0


class TestAnalyticsWeekdaySales:
    """Test suite for weekday sales operations."""

    def test_weekday_sales_empty(self, db_session):
        """Test weekday sales with no data."""
        service = AnalyticsService(db_session)
        response = service.get_weekday_sales()

        assert response.data == []
        assert response.busiest_day == "N/A"
        assert response.quietest_day == "N/A"

    def test_weekday_sales_with_data(self, db_session, sample_data):
        """Test weekday sales with sample data."""
        service = AnalyticsService(db_session)
        response = service.get_weekday_sales()

        assert len(response.data) > 0

        # Check weekday names are valid
        valid_names = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        for weekday in response.data:
            assert weekday.weekday_name in valid_names
            assert 0 <= weekday.weekday <= 6


class TestAnalyticsTopProducts:
    """Test suite for top products operations."""

    def test_top_products_empty(self, db_session):
        """Test top products with no data."""
        service = AnalyticsService(db_session)
        response = service.get_top_products()

        assert response.products == []

    def test_top_products_with_data(self, db_session, sample_data):
        """Test top products with sample data."""
        service = AnalyticsService(db_session)
        response = service.get_top_products()

        assert len(response.products) > 0

        # Check product data
        for product in response.products:
            assert product.product_name is not None
            assert product.total_quantity > 0
            assert product.total_revenue > Decimal("0")

    def test_top_products_limit(self, db_session, sample_data):
        """Test top products with limit."""
        service = AnalyticsService(db_session)
        response = service.get_top_products(limit=2)

        assert len(response.products) <= 2

    def test_top_products_with_date_filter(self, db_session, sample_data):
        """Test top products with date filter."""
        service = AnalyticsService(db_session)

        start_date = datetime.now(timezone.utc) - timedelta(days=7)
        response = service.get_top_products(start_date=start_date)

        assert response.period_start == start_date

    def test_top_products_sorted_by_quantity(self, db_session, sample_data):
        """Test that top products are sorted by quantity descending."""
        service = AnalyticsService(db_session)
        response = service.get_top_products()

        if len(response.products) >= 2:
            for i in range(len(response.products) - 1):
                assert response.products[i].total_quantity >= response.products[i + 1].total_quantity


class TestAnalyticsCategorySales:
    """Test suite for category sales operations."""

    def test_category_sales_empty(self, db_session):
        """Test category sales with no data."""
        service = AnalyticsService(db_session)
        response = service.get_category_sales()

        assert response.categories == []

    def test_category_sales_with_data(self, db_session, sample_data_with_categories):
        """Test category sales with categorized products."""
        service = AnalyticsService(db_session)
        response = service.get_category_sales()

        assert len(response.categories) > 0

        # Check category data
        for category in response.categories:
            assert category.category is not None
            assert category.total_quantity >= 0


class TestAnalyticsUniqueCustomers:
    """Test suite for unique customers count operations."""

    def test_unique_customers_empty(self, db_session):
        """Test unique customers count with no data."""
        service = AnalyticsService(db_session)
        result = service.get_unique_customers_count()

        assert result["unique_customers"] == 0

    def test_unique_customers_with_data(self, db_session, sample_data):
        """Test unique customers count with sample data."""
        service = AnalyticsService(db_session)
        result = service.get_unique_customers_count()

        # Sample data has 4 customers who made purchases
        assert result["unique_customers"] == 4

    def test_unique_customers_with_date_filter(self, db_session, sample_data):
        """Test unique customers count with date filter."""
        service = AnalyticsService(db_session)

        start_date = datetime.now(timezone.utc) - timedelta(days=1)
        result = service.get_unique_customers_count(start_date=start_date)

        assert "unique_customers" in result


class TestAnalyticsLoyalCustomers:
    """Test suite for loyal customers operations."""

    def test_loyal_customers_empty(self, db_session):
        """Test loyal customers with no data."""
        service = AnalyticsService(db_session)
        response = service.get_loyal_customers()

        assert response.customers == []

    def test_loyal_customers_with_data(self, db_session, sample_data):
        """Test loyal customers with sample data."""
        service = AnalyticsService(db_session)
        response = service.get_loyal_customers(min_purchases=3)

        # Sample data: Customer 0 has 5 purchases, Customer 1 has 3 purchases
        assert len(response.customers) == 2

        # Check customer data
        for customer in response.customers:
            assert customer.total_purchases >= 3

    def test_loyal_customers_custom_threshold(self, db_session, sample_data):
        """Test loyal customers with custom threshold."""
        service = AnalyticsService(db_session)
        response = service.get_loyal_customers(min_purchases=5)

        # Only Customer 0 has 5+ purchases
        assert len(response.customers) == 1
        assert response.customers[0].total_purchases >= 5

    def test_loyal_customers_sorted_by_purchases(self, db_session, sample_data):
        """Test that loyal customers are sorted by purchase count."""
        service = AnalyticsService(db_session)
        response = service.get_loyal_customers(min_purchases=3)

        if len(response.customers) >= 2:
            for i in range(len(response.customers) - 1):
                assert response.customers[i].total_purchases >= response.customers[i + 1].total_purchases


class TestAnalyticsTopCustomers:
    """Test suite for top customers operations."""

    def test_top_customers_empty(self, db_session):
        """Test top customers with no data."""
        service = AnalyticsService(db_session)
        response = service.get_top_customers()

        assert response.customers == []

    def test_top_customers_by_spent(self, db_session, sample_data):
        """Test top customers by total spent."""
        service = AnalyticsService(db_session)
        response = service.get_top_customers(by="spent")

        assert len(response.customers) > 0

        # Check that customers are sorted by spent
        if len(response.customers) >= 2:
            for i in range(len(response.customers) - 1):
                assert response.customers[i].total_spent >= response.customers[i + 1].total_spent

    def test_top_customers_by_purchases(self, db_session, sample_data):
        """Test top customers by number of purchases."""
        service = AnalyticsService(db_session)
        response = service.get_top_customers(by="purchases")

        assert len(response.customers) > 0

        # Check that customers are sorted by purchases
        if len(response.customers) >= 2:
            for i in range(len(response.customers) - 1):
                assert response.customers[i].total_purchases >= response.customers[i + 1].total_purchases

    def test_top_customers_limit(self, db_session, sample_data):
        """Test top customers with limit."""
        service = AnalyticsService(db_session)
        response = service.get_top_customers(limit=2)

        assert len(response.customers) <= 2


class TestAnalyticsSupermarketComparison:
    """Test suite for supermarket comparison operations."""

    def test_supermarket_comparison_empty(self, db_session):
        """Test supermarket comparison with no data."""
        # Create supermarkets but no purchases
        for i in range(3):
            sm = Supermarket(
                supermarket_id=f"SMKT00{i}",
                name=f"Supermarket {i}",
                location=f"Location {i}"
            )
            db_session.add(sm)
        db_session.commit()

        service = AnalyticsService(db_session)
        response = service.compare_supermarkets()

        assert len(response.supermarkets) == 3
        # All should have zero revenue
        for sm in response.supermarkets:
            assert sm.total_revenue == Decimal("0")

    def test_supermarket_comparison_with_data(self, db_session, sample_data):
        """Test supermarket comparison with sample data."""
        service = AnalyticsService(db_session)
        response = service.compare_supermarkets()

        assert len(response.supermarkets) == 3

        # Check supermarket data
        for sm in response.supermarkets:
            assert sm.supermarket_name is not None
            assert sm.total_revenue >= Decimal("0")

    def test_supermarket_comparison_sorted_by_revenue(self, db_session, sample_data):
        """Test that supermarkets are sorted by revenue descending."""
        service = AnalyticsService(db_session)
        response = service.compare_supermarkets()

        if len(response.supermarkets) >= 2:
            for i in range(len(response.supermarkets) - 1):
                assert response.supermarkets[i].total_revenue >= response.supermarkets[i + 1].total_revenue


class TestAnalyticsBasketMetrics:
    """Test suite for basket metrics operations."""

    def test_basket_metrics_empty(self, db_session):
        """Test basket metrics with no data."""
        service = AnalyticsService(db_session)
        metrics = service.get_basket_metrics()

        assert metrics.average_basket_size == Decimal("0.00")
        assert metrics.average_basket_value == Decimal("0.00")
        assert metrics.max_basket_size == 0
        assert metrics.min_basket_size == 0

    def test_basket_metrics_with_data(self, db_session, sample_data):
        """Test basket metrics with sample data."""
        service = AnalyticsService(db_session)
        metrics = service.get_basket_metrics()

        assert metrics.average_basket_size > Decimal("0")
        assert metrics.average_basket_value > Decimal("0")
        assert metrics.max_basket_size >= metrics.min_basket_size

    def test_basket_metrics_calculations(self, db_session, sample_supermarket, sample_customer, sample_products):
        """Test basket metrics calculations."""
        # Create purchases with known basket sizes
        purchase1 = Purchase(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            timestamp=datetime.now(timezone.utc),
            total_amount=Decimal("10.00")
        )
        db_session.add(purchase1)
        db_session.flush()

        # Add 3 items to purchase 1
        for i in range(3):
            item = PurchaseItem(
                purchase_id=purchase1.id,
                product_id=sample_products[0].id,
                quantity=1,
                unit_price=sample_products[0].unit_price,
                subtotal=sample_products[0].unit_price
            )
            db_session.add(item)

        purchase2 = Purchase(
            supermarket_id=sample_supermarket.id,
            customer_id=sample_customer.id,
            timestamp=datetime.now(timezone.utc),
            total_amount=Decimal("20.00")
        )
        db_session.add(purchase2)
        db_session.flush()

        # Add 5 items to purchase 2
        for i in range(5):
            item = PurchaseItem(
                purchase_id=purchase2.id,
                product_id=sample_products[0].id,
                quantity=1,
                unit_price=sample_products[0].unit_price,
                subtotal=sample_products[0].unit_price
            )
            db_session.add(item)

        db_session.commit()

        service = AnalyticsService(db_session)
        metrics = service.get_basket_metrics()

        assert metrics.min_basket_size == 3
        assert metrics.max_basket_size == 5
        assert metrics.average_basket_size == Decimal("4.00")

