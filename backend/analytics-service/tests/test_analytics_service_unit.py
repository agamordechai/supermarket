"""
Unit tests for Analytics Service using mocks.
These tests isolate the service layer by mocking database interactions.
"""
from unittest.mock import Mock
from decimal import Decimal
from datetime import datetime, date, timezone, timedelta

from app.services.analytics_service import AnalyticsService


class TestAnalyticsDashboardUnit:
    """Unit tests for dashboard summary with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = AnalyticsService(self.mock_db)

    def test_get_dashboard_summary_queries_today_revenue(self):
        """Test that dashboard queries for today's revenue."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.scalar.return_value = Decimal("100.00")
        mock_query.with_entities.return_value = mock_query
        mock_query.join.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.order_by.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        summary = self.service.get_dashboard_summary()

        # Should have queried the database
        self.mock_db.query.assert_called()
        assert summary is not None

    def test_get_dashboard_summary_handles_empty_data(self):
        """Test dashboard handles empty database."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.scalar.return_value = 0
        mock_query.with_entities.return_value = mock_query
        mock_query.join.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.order_by.return_value.first.return_value = None
        self.mock_db.query.return_value = mock_query

        summary = self.service.get_dashboard_summary()

        assert summary.total_revenue_today == Decimal("0")
        assert summary.transactions_today == 0


class TestSalesSummaryUnit:
    """Unit tests for sales summary with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = AnalyticsService(self.mock_db)

    def test_get_sales_summary_basic(self):
        """Test basic sales summary query."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 5
        mock_query.with_entities.return_value.scalar.return_value = Decimal("500.00")
        mock_query.join.return_value = mock_query
        self.mock_db.query.return_value = mock_query

        summary = self.service.get_sales_summary()

        self.mock_db.query.assert_called()
        assert summary is not None

    def test_get_sales_summary_with_date_filters(self):
        """Test sales summary applies date filters."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 2
        mock_query.with_entities.return_value.scalar.return_value = Decimal("100.00")
        mock_query.join.return_value = mock_query
        self.mock_db.query.return_value = mock_query

        start_date = datetime.now(timezone.utc) - timedelta(days=7)
        end_date = datetime.now(timezone.utc)

        summary = self.service.get_sales_summary(
            start_date=start_date,
            end_date=end_date
        )

        # Should have applied filters
        mock_query.filter.assert_called()
        assert summary.period_start == start_date
        assert summary.period_end == end_date

    def test_get_sales_summary_with_supermarket_filter(self):
        """Test sales summary applies supermarket filter."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 1
        mock_query.with_entities.return_value.scalar.return_value = Decimal("50.00")
        mock_query.join.return_value = mock_query
        self.mock_db.query.return_value = mock_query

        summary = self.service.get_sales_summary(supermarket_id=1)

        mock_query.filter.assert_called()

    def test_get_sales_summary_calculates_average(self):
        """Test sales summary calculates average transaction value."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 5
        mock_query.with_entities.return_value.scalar.side_effect = [
            Decimal("100.00"),  # total revenue
            10  # total items
        ]
        mock_query.join.return_value = mock_query
        self.mock_db.query.return_value = mock_query

        summary = self.service.get_sales_summary()

        # Average should be 100 / 5 = 20
        assert summary.average_transaction_value == Decimal("20.00")

    def test_get_sales_summary_handles_zero_transactions(self):
        """Test sales summary handles zero transactions."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.count.return_value = 0
        mock_query.with_entities.return_value.scalar.return_value = 0
        mock_query.join.return_value = mock_query
        self.mock_db.query.return_value = mock_query

        summary = self.service.get_sales_summary()

        assert summary.total_transactions == 0
        assert summary.average_transaction_value == Decimal("0.00")


class TestDailySalesUnit:
    """Unit tests for daily sales with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = AnalyticsService(self.mock_db)

    def test_get_daily_sales_queries_by_date(self):
        """Test daily sales groups by date."""
        mock_result = Mock()
        mock_result.date = date.today()
        mock_result.revenue = Decimal("100.00")
        mock_result.transaction_count = 5

        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.order_by.return_value.all.return_value = [mock_result]
        mock_query.join.return_value = mock_query
        mock_query.all.return_value = []  # For items_query.group_by().all()
        self.mock_db.query.return_value = mock_query

        response = self.service.get_daily_sales()

        self.mock_db.query.assert_called()
        assert response is not None

    def test_get_daily_sales_with_date_range(self):
        """Test daily sales with date range filter."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value.order_by.return_value.all.return_value = []
        mock_query.group_by.return_value.all.return_value = []  # For items_query
        mock_query.join.return_value = mock_query
        self.mock_db.query.return_value = mock_query

        start_date = date.today() - timedelta(days=7)
        end_date = date.today()

        response = self.service.get_daily_sales(
            start_date=start_date,
            end_date=end_date
        )

        mock_query.filter.assert_called()

    def test_get_daily_sales_empty(self):
        """Test daily sales with no data."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value.order_by.return_value.all.return_value = []
        mock_query.group_by.return_value.all.return_value = []  # For items_query
        mock_query.join.return_value = mock_query
        self.mock_db.query.return_value = mock_query

        response = self.service.get_daily_sales()

        assert response.data == []
        assert response.total_days == 0


class TestHourlySalesUnit:
    """Unit tests for hourly sales with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = AnalyticsService(self.mock_db)

    def test_get_hourly_sales_defaults_to_today(self):
        """Test hourly sales defaults to today."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value.order_by.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        response = self.service.get_hourly_sales()

        assert response.target_date == date.today()

    def test_get_hourly_sales_with_specific_date(self):
        """Test hourly sales with specific date."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value.order_by.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        target = date.today() - timedelta(days=5)
        response = self.service.get_hourly_sales(target_date=target)

        assert response.target_date == target


class TestWeekdaySalesUnit:
    """Unit tests for weekday sales with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = AnalyticsService(self.mock_db)

    def test_get_weekday_sales_groups_by_dow(self):
        """Test weekday sales groups by day of week."""
        mock_result = Mock()
        mock_result.weekday = 1  # Monday
        mock_result.revenue = Decimal("100.00")
        mock_result.transaction_count = 10

        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value.all.return_value = [mock_result]
        self.mock_db.query.return_value = mock_query

        response = self.service.get_weekday_sales()

        assert len(response.data) == 1
        assert response.data[0].weekday_name == "Monday"

    def test_get_weekday_sales_empty_returns_na(self):
        """Test weekday sales returns N/A for empty data."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        response = self.service.get_weekday_sales()

        assert response.busiest_day == "N/A"
        assert response.quietest_day == "N/A"

    def test_get_weekday_sales_identifies_busiest_quietest(self):
        """Test weekday sales identifies busiest and quietest days."""
        mock_result1 = Mock()
        mock_result1.weekday = 1  # Monday
        mock_result1.revenue = Decimal("100.00")
        mock_result1.transaction_count = 20

        mock_result2 = Mock()
        mock_result2.weekday = 0  # Sunday
        mock_result2.revenue = Decimal("50.00")
        mock_result2.transaction_count = 5

        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value.all.return_value = [mock_result1, mock_result2]
        self.mock_db.query.return_value = mock_query

        response = self.service.get_weekday_sales()

        assert response.busiest_day == "Monday"
        assert response.quietest_day == "Sunday"


class TestTopProductsUnit:
    """Unit tests for top products with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = AnalyticsService(self.mock_db)

    def test_get_top_products_applies_limit(self):
        """Test top products applies limit."""
        mock_query = Mock()
        mock_query.join.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        self.service.get_top_products(limit=5)

        mock_query.limit.assert_called_with(5)

    def test_get_top_products_with_date_filters(self):
        """Test top products with date filters."""
        mock_query = Mock()
        mock_query.join.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        start_date = datetime.now(timezone.utc) - timedelta(days=7)
        response = self.service.get_top_products(start_date=start_date)

        mock_query.filter.assert_called()
        assert response.period_start == start_date

    def test_get_top_products_returns_product_data(self):
        """Test top products returns correct data structure."""
        mock_result = Mock()
        mock_result.product_id = 1
        mock_result.product_name = "milk"
        mock_result.total_quantity = 100
        mock_result.total_revenue = Decimal("150.00")
        mock_result.transaction_count = 50

        mock_query = Mock()
        mock_query.join.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value.all.return_value = [mock_result]
        self.mock_db.query.return_value = mock_query

        response = self.service.get_top_products()

        assert len(response.products) == 1
        assert response.products[0].product_name == "milk"
        assert response.products[0].total_quantity == 100


class TestCategorySalesUnit:
    """Unit tests for category sales with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = AnalyticsService(self.mock_db)

    def test_get_category_sales_groups_by_category(self):
        """Test category sales groups by product category."""
        mock_result = Mock()
        mock_result.category = "dairy"
        mock_result.total_quantity = 50
        mock_result.total_revenue = Decimal("100.00")
        mock_result.product_count = 3
        mock_result.transaction_count = 20

        mock_query = Mock()
        mock_query.join.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.order_by.return_value.all.return_value = [mock_result]
        self.mock_db.query.return_value = mock_query

        response = self.service.get_category_sales()

        assert len(response.categories) == 1
        assert response.categories[0].category == "dairy"


class TestCustomerAnalyticsUnit:
    """Unit tests for customer analytics with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = AnalyticsService(self.mock_db)

    def test_get_unique_customers_count(self):
        """Test getting unique customers count."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.scalar.return_value = 10
        self.mock_db.query.return_value = mock_query

        result = self.service.get_unique_customers_count()

        assert result["unique_customers"] == 10

    def test_get_unique_customers_count_with_date_filters(self):
        """Test unique customers with date filters."""
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.scalar.return_value = 5
        self.mock_db.query.return_value = mock_query

        start_date = datetime.now(timezone.utc) - timedelta(days=7)
        result = self.service.get_unique_customers_count(start_date=start_date)

        mock_query.filter.assert_called()
        assert result["period_start"] == start_date.isoformat()

    def test_get_loyal_customers_applies_threshold(self):
        """Test loyal customers applies minimum purchases threshold."""
        mock_query = Mock()
        mock_query.join.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.having.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        self.service.get_loyal_customers(min_purchases=5)

        mock_query.having.assert_called()

    def test_get_loyal_customers_returns_customer_data(self):
        """Test loyal customers returns correct data structure."""
        mock_result = Mock()
        mock_result.customer_id = 1
        mock_result.user_id = "uuid-123"
        mock_result.total_purchases = 10
        mock_result.total_spent = Decimal("200.00")
        mock_result.first_purchase = datetime.now(timezone.utc) - timedelta(days=30)
        mock_result.last_purchase = datetime.now(timezone.utc)

        mock_query = Mock()
        mock_query.join.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.having.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value.all.return_value = [mock_result]
        self.mock_db.query.return_value = mock_query

        response = self.service.get_loyal_customers()

        assert len(response.customers) == 1
        assert response.customers[0].total_purchases == 10

    def test_get_top_customers_by_spent(self):
        """Test top customers sorted by spent."""
        mock_query = Mock()
        mock_query.join.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        self.service.get_top_customers(by="spent")

        mock_query.order_by.assert_called()

    def test_get_top_customers_by_purchases(self):
        """Test top customers sorted by purchase count."""
        mock_query = Mock()
        mock_query.join.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.order_by.return_value = mock_query
        mock_query.limit.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        self.service.get_top_customers(by="purchases")

        mock_query.order_by.assert_called()


class TestSupermarketComparisonUnit:
    """Unit tests for supermarket comparison with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = AnalyticsService(self.mock_db)

    def test_compare_supermarkets_queries_all(self):
        """Test supermarket comparison queries all supermarkets."""
        mock_result = Mock()
        mock_result.supermarket_id = 1
        mock_result.supermarket_name = "Store 1"
        mock_result.external_id = "SMKT001"
        mock_result.total_revenue = Decimal("1000.00")
        mock_result.total_transactions = 50
        mock_result.unique_customers = 20

        mock_query = Mock()
        mock_query.outerjoin.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.order_by.return_value.all.return_value = [mock_result]
        mock_query.join.return_value.group_by.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        response = self.service.compare_supermarkets()

        assert len(response.supermarkets) == 1
        assert response.supermarkets[0].supermarket_name == "Store 1"

    def test_compare_supermarkets_with_date_filters(self):
        """Test supermarket comparison with date filters."""
        mock_query = Mock()
        mock_query.outerjoin.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value = mock_query
        mock_query.order_by.return_value.all.return_value = []
        mock_query.join.return_value.filter.return_value.group_by.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        start_date = datetime.now(timezone.utc) - timedelta(days=30)
        response = self.service.compare_supermarkets(start_date=start_date)

        mock_query.filter.assert_called()
        assert response.period_start == start_date


class TestBasketMetricsUnit:
    """Unit tests for basket metrics with mocked database."""

    def setup_method(self):
        """Set up mock database session."""
        self.mock_db = Mock()
        self.service = AnalyticsService(self.mock_db)

    def test_get_basket_metrics_empty(self):
        """Test basket metrics with no data."""
        mock_query = Mock()
        mock_query.join.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        metrics = self.service.get_basket_metrics()

        assert metrics.average_basket_size == Decimal("0.00")
        assert metrics.average_basket_value == Decimal("0.00")
        assert metrics.max_basket_size == 0
        assert metrics.min_basket_size == 0

    def test_get_basket_metrics_calculates_stats(self):
        """Test basket metrics calculates statistics correctly."""
        mock_result1 = Mock()
        mock_result1.id = 1
        mock_result1.basket_size = 3
        mock_result1.basket_value = Decimal("10.00")

        mock_result2 = Mock()
        mock_result2.id = 2
        mock_result2.basket_size = 7
        mock_result2.basket_value = Decimal("20.00")

        mock_query = Mock()
        mock_query.join.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value.all.return_value = [mock_result1, mock_result2]
        self.mock_db.query.return_value = mock_query

        metrics = self.service.get_basket_metrics()

        assert metrics.min_basket_size == 3
        assert metrics.max_basket_size == 7
        # Average: (3 + 7) / 2 = 5
        assert metrics.average_basket_size == Decimal("5.00")

    def test_get_basket_metrics_with_date_filters(self):
        """Test basket metrics with date filters."""
        mock_query = Mock()
        mock_query.join.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.group_by.return_value.all.return_value = []
        self.mock_db.query.return_value = mock_query

        start_date = datetime.now(timezone.utc) - timedelta(days=7)
        self.service.get_basket_metrics(start_date=start_date)

        mock_query.filter.assert_called()

