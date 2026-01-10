"""
Tests for Analytics API endpoints.
"""
import pytest


class TestDashboardAPI:
    """Test suite for dashboard endpoint."""

    def test_dashboard_empty(self, client):
        """Test dashboard with no data."""
        response = client.get("/api/analytics/dashboard")
        assert response.status_code == 200
        data = response.json()
        assert data["total_revenue_today"] == "0.00"
        assert data["transactions_today"] == 0

    def test_dashboard_with_data(self, client, sample_data):
        """Test dashboard with sample data."""
        response = client.get("/api/analytics/dashboard")
        assert response.status_code == 200
        data = response.json()
        assert float(data["total_revenue_today"]) > 0
        assert data["transactions_today"] > 0


class TestSalesAnalytics:
    """Test suite for sales analytics endpoints."""

    def test_sales_summary(self, client, sample_data):
        """Test sales summary endpoint."""
        response = client.get("/api/analytics/sales/summary")
        assert response.status_code == 200
        data = response.json()
        assert float(data["total_revenue"]) > 0
        assert data["total_transactions"] > 0

    def test_sales_summary_with_filters(self, client, sample_data):
        """Test sales summary with date filters."""
        response = client.get("/api/analytics/sales/summary?supermarket_id=1")
        assert response.status_code == 200
        data = response.json()
        assert "total_revenue" in data

    def test_daily_sales(self, client, sample_data):
        """Test daily sales endpoint."""
        response = client.get("/api/analytics/sales/daily")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "total_days" in data

    def test_hourly_sales(self, client, sample_data):
        """Test hourly sales endpoint."""
        response = client.get("/api/analytics/sales/hourly")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data

    def test_weekday_sales(self, client, sample_data):
        """Test weekday sales endpoint."""
        response = client.get("/api/analytics/sales/weekday")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "busiest_day" in data
        assert "quietest_day" in data


class TestProductAnalytics:
    """Test suite for product analytics endpoints."""

    def test_top_products(self, client, sample_data):
        """Test top products endpoint."""
        response = client.get("/api/analytics/products/top")
        assert response.status_code == 200
        data = response.json()
        assert "products" in data
        assert len(data["products"]) > 0

    def test_top_products_limit(self, client, sample_data):
        """Test top products with limit."""
        response = client.get("/api/analytics/products/top?limit=3")
        assert response.status_code == 200
        data = response.json()
        assert len(data["products"]) <= 3

    def test_category_sales(self, client, sample_data):
        """Test category sales endpoint."""
        response = client.get("/api/analytics/products/categories")
        assert response.status_code == 200
        data = response.json()
        assert "categories" in data


class TestCustomerAnalytics:
    """Test suite for customer analytics endpoints."""

    def test_unique_customers_count(self, client, sample_data):
        """Test unique customers count endpoint."""
        response = client.get("/api/analytics/customers/unique-count")
        assert response.status_code == 200
        data = response.json()
        assert data["unique_customers"] == 4  # 4 customers made purchases

    def test_loyal_customers(self, client, sample_data):
        """Test loyal customers endpoint (3+ purchases)."""
        response = client.get("/api/analytics/customers/loyal")
        assert response.status_code == 200
        data = response.json()
        assert "customers" in data
        # Customer 0 has 5, Customer 1 has 3 purchases
        assert len(data["customers"]) == 2

    def test_loyal_customers_custom_threshold(self, client, sample_data):
        """Test loyal customers with custom threshold."""
        response = client.get("/api/analytics/customers/loyal?min_purchases=5")
        assert response.status_code == 200
        data = response.json()
        # Only Customer 0 has 5+ purchases
        assert len(data["customers"]) == 1

    def test_top_customers_by_spent(self, client, sample_data):
        """Test top customers by total spent."""
        response = client.get("/api/analytics/customers/top?by=spent")
        assert response.status_code == 200
        data = response.json()
        assert "customers" in data
        assert len(data["customers"]) > 0

    def test_top_customers_by_purchases(self, client, sample_data):
        """Test top customers by number of purchases."""
        response = client.get("/api/analytics/customers/top?by=purchases")
        assert response.status_code == 200
        data = response.json()
        assert "customers" in data
        # First customer should have most purchases
        if len(data["customers"]) > 0:
            assert data["customers"][0]["total_purchases"] >= 5


class TestSupermarketAnalytics:
    """Test suite for supermarket analytics endpoints."""

    def test_supermarket_comparison(self, client, sample_data):
        """Test supermarket comparison endpoint."""
        response = client.get("/api/analytics/supermarkets/comparison")
        assert response.status_code == 200
        data = response.json()
        assert "supermarkets" in data
        assert len(data["supermarkets"]) == 3


class TestBasketAnalytics:
    """Test suite for basket analytics endpoints."""

    def test_basket_metrics(self, client, sample_data):
        """Test basket metrics endpoint."""
        response = client.get("/api/analytics/basket/metrics")
        assert response.status_code == 200
        data = response.json()
        assert "average_basket_size" in data
        assert "average_basket_value" in data
        assert "max_basket_size" in data
        assert "min_basket_size" in data


class TestHealthEndpoints:
    """Test suite for health check endpoints."""

    def test_health_check(self, client):
        """Test basic health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "analytics-service"

    def test_health_check_db(self, client):
        """Test health check with database connectivity."""
        response = client.get("/health/db")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

