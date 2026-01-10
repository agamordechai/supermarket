"""
Additional API tests for analytics edge cases.
"""
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from datetime import datetime, date, timedelta, timezone


class TestDashboardEdgeCases:
    """Test edge cases for dashboard endpoint."""

    def test_dashboard_no_data(self, client):
        """Test dashboard with completely empty database."""
        response = client.get("/api/analytics/dashboard")
        assert response.status_code == 200
        data = response.json()
        assert data["total_revenue_today"] == "0.00"
        assert data["transactions_today"] == 0
        assert data["top_product_today"] is None


class TestSalesAnalyticsEdgeCases:
    """Test edge cases for sales analytics endpoints."""

    def test_sales_summary_future_date(self, client, sample_data):
        """Test sales summary with future start date."""
        future_date = datetime.now() + timedelta(days=30)
        response = client.get(f"/api/analytics/sales/summary?start_date={future_date.strftime('%Y-%m-%dT%H:%M:%S')}")
        assert response.status_code == 200
        data = response.json()
        assert data["total_transactions"] == 0

    def test_sales_summary_reversed_dates(self, client, sample_data):
        """Test sales summary with end date before start date."""
        start = datetime.now()
        end = start - timedelta(days=7)
        response = client.get(
            f"/api/analytics/sales/summary?start_date={start.strftime('%Y-%m-%dT%H:%M:%S')}&end_date={end.strftime('%Y-%m-%dT%H:%M:%S')}"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total_transactions"] == 0

    def test_daily_sales_single_day(self, client, sample_data):
        """Test daily sales for just one day."""
        today = date.today()
        response = client.get(
            f"/api/analytics/sales/daily?start_date={today.isoformat()}&end_date={today.isoformat()}"
        )
        assert response.status_code == 200

    def test_hourly_sales_no_data_for_date(self, client, sample_data):
        """Test hourly sales for a date with no transactions."""
        past_date = date.today() - timedelta(days=100)
        response = client.get(f"/api/analytics/sales/hourly?target_date={past_date.isoformat()}")
        assert response.status_code == 200
        data = response.json()
        assert data["data"] == []

    def test_weekday_sales_full_range(self, client, sample_data):
        """Test weekday sales analysis."""
        response = client.get("/api/analytics/sales/weekday")
        assert response.status_code == 200
        data = response.json()
        # Should have busiest and quietest day info
        assert "busiest_day" in data
        assert "quietest_day" in data


class TestProductAnalyticsEdgeCases:
    """Test edge cases for product analytics endpoints."""

    def test_top_products_min_limit(self, client, sample_data):
        """Test top products with minimum limit."""
        response = client.get("/api/analytics/products/top?limit=1")
        assert response.status_code == 200
        data = response.json()
        assert len(data["products"]) <= 1

    def test_top_products_max_limit(self, client, sample_data):
        """Test top products with maximum limit."""
        response = client.get("/api/analytics/products/top?limit=100")
        assert response.status_code == 200

    def test_top_products_with_supermarket_filter(self, client, sample_data):
        """Test top products filtered by supermarket."""
        response = client.get("/api/analytics/products/top?supermarket_id=1")
        assert response.status_code == 200

    def test_category_sales_no_categories(self, client, db_session):
        """Test category sales when products have no categories."""
        # Products without categories should show as "Uncategorized"
        response = client.get("/api/analytics/products/categories")
        assert response.status_code == 200


class TestCustomerAnalyticsEdgeCases:
    """Test edge cases for customer analytics endpoints."""

    def test_unique_customers_with_date_range(self, client, sample_data):
        """Test unique customers count with date filter."""
        start = datetime.now() - timedelta(days=1)
        response = client.get(
            f"/api/analytics/customers/unique-count?start_date={start.strftime('%Y-%m-%dT%H:%M:%S')}"
        )
        assert response.status_code == 200
        data = response.json()
        assert "unique_customers" in data

    def test_loyal_customers_high_threshold(self, client, sample_data):
        """Test loyal customers with very high threshold."""
        response = client.get("/api/analytics/customers/loyal?min_purchases=100")
        assert response.status_code == 200
        data = response.json()
        assert data["customers"] == []

    def test_loyal_customers_threshold_one(self, client, sample_data):
        """Test loyal customers with threshold of 1."""
        response = client.get("/api/analytics/customers/loyal?min_purchases=1")
        assert response.status_code == 200
        data = response.json()
        # All customers with purchases should be included
        assert len(data["customers"]) >= 4

    def test_top_customers_by_invalid_field(self, client, sample_data):
        """Test top customers sorted by default when invalid field specified."""
        response = client.get("/api/analytics/customers/top?by=invalid")
        assert response.status_code == 200
        # Should default to sorting by spent

    def test_top_customers_with_all_filters(self, client, sample_data):
        """Test top customers with all filters."""
        start = datetime.now() - timedelta(days=7)
        end = datetime.now()
        response = client.get(
            f"/api/analytics/customers/top?limit=5&by=purchases&start_date={start.strftime('%Y-%m-%dT%H:%M:%S')}&end_date={end.strftime('%Y-%m-%dT%H:%M:%S')}"
        )
        assert response.status_code == 200


class TestSupermarketAnalyticsEdgeCases:
    """Test edge cases for supermarket analytics endpoints."""

    def test_supermarket_comparison_with_filters(self, client, sample_data):
        """Test supermarket comparison with date filters."""
        start = datetime.now() - timedelta(days=7)
        response = client.get(
            f"/api/analytics/supermarkets/comparison?start_date={start.strftime('%Y-%m-%dT%H:%M:%S')}"
        )
        assert response.status_code == 200
        data = response.json()
        assert "supermarkets" in data


class TestBasketAnalyticsEdgeCases:
    """Test edge cases for basket analytics endpoints."""

    def test_basket_metrics_empty_db(self, client):
        """Test basket metrics with no purchases."""
        response = client.get("/api/analytics/basket/metrics")
        assert response.status_code == 200
        data = response.json()
        assert data["average_basket_size"] == "0.00"
        assert data["average_basket_value"] == "0.00"

    def test_basket_metrics_with_date_filter(self, client, sample_data):
        """Test basket metrics with date filter."""
        start = datetime.now() - timedelta(days=7)
        response = client.get(
            f"/api/analytics/basket/metrics?start_date={start.strftime('%Y-%m-%dT%H:%M:%S')}"
        )
        assert response.status_code == 200


class TestAnalyticsResponseFormats:
    """Test response format consistency."""

    def test_dashboard_response_structure(self, client, sample_data):
        """Test dashboard response has all expected fields."""
        response = client.get("/api/analytics/dashboard")
        assert response.status_code == 200
        data = response.json()

        expected_fields = [
            "total_revenue_today",
            "total_revenue_this_week",
            "total_revenue_this_month",
            "transactions_today",
            "transactions_this_week",
            "transactions_this_month",
            "active_customers_this_month",
            "top_product_today",
        ]
        for field in expected_fields:
            assert field in data, f"Missing field: {field}"

    def test_sales_summary_response_structure(self, client, sample_data):
        """Test sales summary response has all expected fields."""
        response = client.get("/api/analytics/sales/summary")
        assert response.status_code == 200
        data = response.json()

        expected_fields = [
            "total_revenue",
            "total_transactions",
            "total_items_sold",
            "average_transaction_value",
        ]
        for field in expected_fields:
            assert field in data, f"Missing field: {field}"

    def test_top_products_response_structure(self, client, sample_data):
        """Test top products response has all expected fields."""
        response = client.get("/api/analytics/products/top")
        assert response.status_code == 200
        data = response.json()

        assert "products" in data
        if len(data["products"]) > 0:
            product = data["products"][0]
            expected_fields = [
                "product_id",
                "product_name",
                "total_quantity",
                "total_revenue",
            ]
            for field in expected_fields:
                assert field in product, f"Missing field: {field}"

    def test_customer_analytics_response_structure(self, client, sample_data):
        """Test customer analytics response has all expected fields."""
        response = client.get("/api/analytics/customers/top")
        assert response.status_code == 200
        data = response.json()

        assert "customers" in data
        if len(data["customers"]) > 0:
            customer = data["customers"][0]
            expected_fields = [
                "customer_id",
                "total_purchases",
                "total_spent",
            ]
            for field in expected_fields:
                assert field in customer, f"Missing field: {field}"

