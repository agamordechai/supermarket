"""
Analytics Service - Business Logic Layer
"""
import logging
from datetime import datetime, date, timedelta, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import func, distinct, desc, String

from app.models import Purchase, PurchaseItem, Product, Customer, Supermarket
from app.schemas import (
    SalesSummary,
    DailySales,
    DailySalesResponse,
    TopProductsResponse,
    ProductSales,
    TopCustomersResponse,
    CustomerAnalytics,
    SupermarketAnalytics,
    SupermarketComparisonResponse,
    DashboardSummary,
    CategorySales,
    CategorySalesResponse,
    BasketMetrics,
    WeekdaySales,
    WeekdaySalesResponse,
    HourlySales,
    HourlySalesResponse,
)

# Setup logger for this module
logger = logging.getLogger("analytics-service.services.analytics")


class AnalyticsService:
    """
    Service class for analytics-related business logic.

    This service provides comprehensive analytics and business intelligence functionality
    for the supermarket system, including dashboard summaries, sales analytics, product
    analytics, customer analytics, supermarket comparisons, and shopping basket metrics.

    Parameters
    ----------
    db : Session
        SQLAlchemy database session for executing queries.

    Attributes
    ----------
    db : Session
        The database session used for all database operations.

    Notes
    -----
    This service uses SQLAlchemy ORM for database queries and provides methods
    organized into logical groups: Dashboard & Summary, Sales Analytics, Product
    Analytics, Customer Analytics, Supermarket Analytics, and Basket Analytics.

    Examples
    --------
    >>> from sqlalchemy.orm import Session
    >>> service = AnalyticsService(db)
    >>> dashboard_data = service.get_dashboard_summary()
    """

    def __init__(self, db: Session):
        self.db = db

    # ============================================
    # Dashboard & Summary Methods
    # ============================================

    def get_dashboard_summary(self) -> DashboardSummary:
        """
        Get summary metrics for the dashboard.

        Computes key performance indicators (KPIs) for the current day, week, and month.
        This includes revenue totals, transaction counts, active customer counts, and
        comparisons with previous periods.

        Returns
        -------
        DashboardSummary
            A dashboard summary object containing:
            - total_revenue_today : Decimal
                Total revenue generated today.
            - total_revenue_this_week : Decimal
                Total revenue generated in the current week.
            - total_revenue_this_month : Decimal
                Total revenue generated in the current month.
            - transactions_today : int
                Number of transactions completed today.
            - transactions_this_week : int
                Number of transactions completed this week.
            - transactions_this_month : int
                Number of transactions completed this month.
            - active_customers_this_month : int
                Number of unique customers who made purchases this month.
            - top_product_today : str or None
                Name of the best-selling product today, or None if no sales.
            - revenue_change_vs_yesterday : Decimal or None
                Percentage change in revenue compared to yesterday.
            - revenue_change_vs_last_week : Decimal or None
                Percentage change in revenue compared to last week.

        Notes
        -----
        All calculations are performed in UTC timezone. The method uses the current
        UTC time as reference for determining today, week start, and month start.

        Examples
        --------
        >>> service = AnalyticsService(db)
        >>> summary = service.get_dashboard_summary()
        >>> print(f"Today's revenue: ${summary.total_revenue_today}")
        """
        logger.info("Generating dashboard summary")
        now = datetime.now(timezone.utc)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = today_start - timedelta(days=today_start.weekday())
        month_start = today_start.replace(day=1)
        yesterday_start = today_start - timedelta(days=1)
        last_week_start = week_start - timedelta(weeks=1)

        # Today's revenue
        today_revenue = self.db.query(func.coalesce(func.sum(Purchase.total_amount), 0)).filter(
            Purchase.timestamp >= today_start
        ).scalar()

        # This week's revenue
        week_revenue = self.db.query(func.coalesce(func.sum(Purchase.total_amount), 0)).filter(
            Purchase.timestamp >= week_start
        ).scalar()

        # This month's revenue
        month_revenue = self.db.query(func.coalesce(func.sum(Purchase.total_amount), 0)).filter(
            Purchase.timestamp >= month_start
        ).scalar()

        # Today's transactions
        today_transactions = self.db.query(func.count(Purchase.id)).filter(
            Purchase.timestamp >= today_start
        ).scalar()

        # This week's transactions
        week_transactions = self.db.query(func.count(Purchase.id)).filter(
            Purchase.timestamp >= week_start
        ).scalar()

        # This month's transactions
        month_transactions = self.db.query(func.count(Purchase.id)).filter(
            Purchase.timestamp >= month_start
        ).scalar()

        # Active customers this month
        active_customers = self.db.query(func.count(distinct(Purchase.customer_id))).filter(
            Purchase.timestamp >= month_start
        ).scalar()

        # Top product today
        top_product_today = self.db.query(
            Product.product_name,
            func.sum(PurchaseItem.quantity).label("qty")
        ).join(
            PurchaseItem, Product.id == PurchaseItem.product_id
        ).join(
            Purchase, PurchaseItem.purchase_id == Purchase.id
        ).filter(
            Purchase.timestamp >= today_start
        ).group_by(Product.id).order_by(desc("qty")).first()

        # Yesterday's revenue for comparison
        yesterday_revenue = self.db.query(func.coalesce(func.sum(Purchase.total_amount), 0)).filter(
            Purchase.timestamp >= yesterday_start,
            Purchase.timestamp < today_start
        ).scalar()

        # Last week's revenue for comparison
        last_week_revenue = self.db.query(func.coalesce(func.sum(Purchase.total_amount), 0)).filter(
            Purchase.timestamp >= last_week_start,
            Purchase.timestamp < week_start
        ).scalar()

        # Calculate changes
        revenue_change_vs_yesterday = None
        if yesterday_revenue and yesterday_revenue > 0:
            revenue_change_vs_yesterday = ((today_revenue - yesterday_revenue) / yesterday_revenue) * 100

        revenue_change_vs_last_week = None
        if last_week_revenue and last_week_revenue > 0:
            revenue_change_vs_last_week = ((week_revenue - last_week_revenue) / last_week_revenue) * 100

        logger.info(
            f"Dashboard summary: today_revenue={today_revenue}, "
            f"transactions_today={today_transactions}, active_customers={active_customers}"
        )

        return DashboardSummary(
            total_revenue_today=Decimal(str(today_revenue)),
            total_revenue_this_week=Decimal(str(week_revenue)),
            total_revenue_this_month=Decimal(str(month_revenue)),
            transactions_today=today_transactions,
            transactions_this_week=week_transactions,
            transactions_this_month=month_transactions,
            active_customers_this_month=active_customers,
            top_product_today=top_product_today[0] if top_product_today else None,
            revenue_change_vs_yesterday=Decimal(str(round(revenue_change_vs_yesterday, 2))) if revenue_change_vs_yesterday else None,
            revenue_change_vs_last_week=Decimal(str(round(revenue_change_vs_last_week, 2))) if revenue_change_vs_last_week else None,
        )

    def get_sales_summary(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        supermarket_id: Optional[int] = None,
    ) -> SalesSummary:
        """
        Get overall sales summary for a period.

        Calculates comprehensive sales metrics for a specified time period and/or
        supermarket location, including total revenue, transaction count, items sold,
        and average transaction value.

        Parameters
        ----------
        start_date : datetime, optional
            Start of the period to analyze. If None, includes all historical data.
        end_date : datetime, optional
            End of the period to analyze. If None, includes data up to the present.
        supermarket_id : int, optional
            Filter results for a specific supermarket. If None, aggregates all supermarkets.

        Returns
        -------
        SalesSummary
            Sales summary containing:
            - total_revenue : Decimal
                Total revenue in the period.
            - total_transactions : int
                Total number of purchase transactions.
            - total_items_sold : int
                Total quantity of items sold.
            - average_transaction_value : Decimal
                Average value per transaction.
            - period_start : datetime or None
                The start date of the analysis period.
            - period_end : datetime or None
                The end date of the analysis period.

        Notes
        -----
        All monetary values are returned as Decimal for precision. The average
        transaction value is rounded to 2 decimal places.

        Examples
        --------
        >>> from datetime import datetime, timedelta
        >>> service = AnalyticsService(db)
        >>> end = datetime.now()
        >>> start = end - timedelta(days=7)
        >>> summary = service.get_sales_summary(start_date=start, end_date=end)
        >>> print(f"Weekly revenue: ${summary.total_revenue}")
        """
        logger.info(
            f"Getting sales summary: start_date={start_date}, end_date={end_date}, "
            f"supermarket_id={supermarket_id}"
        )
        query = self.db.query(Purchase)
        items_query = self.db.query(PurchaseItem).join(Purchase)

        if start_date:
            query = query.filter(Purchase.timestamp >= start_date)
            items_query = items_query.filter(Purchase.timestamp >= start_date)
        if end_date:
            query = query.filter(Purchase.timestamp <= end_date)
            items_query = items_query.filter(Purchase.timestamp <= end_date)
        if supermarket_id:
            query = query.filter(Purchase.supermarket_id == supermarket_id)
            items_query = items_query.filter(Purchase.supermarket_id == supermarket_id)

        total_revenue = query.with_entities(func.coalesce(func.sum(Purchase.total_amount), 0)).scalar()
        total_transactions = query.count()
        total_items = items_query.with_entities(func.coalesce(func.sum(PurchaseItem.quantity), 0)).scalar()

        avg_transaction = Decimal("0.00")
        if total_transactions > 0:
            avg_transaction = Decimal(str(total_revenue)) / total_transactions

        logger.info(
            f"Sales summary: revenue={total_revenue}, transactions={total_transactions}, "
            f"items={total_items}"
        )

        return SalesSummary(
            total_revenue=Decimal(str(total_revenue)),
            total_transactions=total_transactions,
            total_items_sold=int(total_items),
            average_transaction_value=avg_transaction.quantize(Decimal("0.01")),
            period_start=start_date,
            period_end=end_date,
        )

    # ============================================
    # Sales Analytics Methods
    # ============================================

    def get_daily_sales(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        supermarket_id: Optional[int] = None,
    ) -> DailySalesResponse:
        """
        Get daily sales data.

        Retrieves time-series sales data aggregated by day, including revenue,
        transaction count, and items sold for each day in the specified period.

        Parameters
        ----------
        start_date : date, optional
            Start date for the analysis period (inclusive).
        end_date : date, optional
            End date for the analysis period (inclusive).
        supermarket_id : int, optional
            Filter results for a specific supermarket. If None, aggregates all locations.

        Returns
        -------
        DailySalesResponse
            Daily sales data containing:
            - data : list[DailySales]
                List of daily sales records, each containing:
                - date : date
                    The date of sales.
                - revenue : Decimal
                    Total revenue for the day.
                - transaction_count : int
                    Number of transactions.
                - items_sold : int
                    Total quantity of items sold.
            - total_days : int
                Number of days in the response.

        Notes
        -----
        Days with no sales activity are excluded from results. Results are
        ordered chronologically from earliest to latest date.

        Examples
        --------
        >>> from datetime import date, timedelta
        >>> service = AnalyticsService(db)
        >>> end = date.today()
        >>> start = end - timedelta(days=30)
        >>> response = service.get_daily_sales(start_date=start, end_date=end)
        >>> for daily_data in response.data:
        ...     print(f"{daily_data.date}: ${daily_data.revenue}")
        """
        logger.info(
            f"Getting daily sales: start_date={start_date}, end_date={end_date}, "
            f"supermarket_id={supermarket_id}"
        )
        query = self.db.query(
            func.date(Purchase.timestamp).label("date"),
            func.sum(Purchase.total_amount).label("revenue"),
            func.count(Purchase.id).label("transaction_count"),
        )

        if start_date:
            query = query.filter(func.date(Purchase.timestamp) >= start_date)
        if end_date:
            query = query.filter(func.date(Purchase.timestamp) <= end_date)
        if supermarket_id:
            query = query.filter(Purchase.supermarket_id == supermarket_id)

        results = query.group_by(func.date(Purchase.timestamp)).order_by("date").all()

        # Get items sold per day
        items_query = self.db.query(
            func.date(Purchase.timestamp).label("date"),
            func.sum(PurchaseItem.quantity).label("items"),
        ).join(PurchaseItem)

        if start_date:
            items_query = items_query.filter(func.date(Purchase.timestamp) >= start_date)
        if end_date:
            items_query = items_query.filter(func.date(Purchase.timestamp) <= end_date)
        if supermarket_id:
            items_query = items_query.filter(Purchase.supermarket_id == supermarket_id)

        items_results = {r.date: r.items for r in items_query.group_by(func.date(Purchase.timestamp)).all()}

        data = [
            DailySales(
                date=r.date,
                revenue=Decimal(str(r.revenue)),
                transaction_count=r.transaction_count,
                items_sold=items_results.get(r.date, 0),
            )
            for r in results
        ]

        logger.info(f"Daily sales: retrieved {len(data)} days of data")
        return DailySalesResponse(data=data, total_days=len(data))

    def get_hourly_sales(
        self,
        target_date: Optional[date] = None,
        supermarket_id: Optional[int] = None,
    ) -> HourlySalesResponse:
        """
        Get hourly sales distribution.

        Analyzes sales patterns by hour of day, providing insight into peak hours
        and customer traffic patterns for a specified date.

        Parameters
        ----------
        target_date : date, optional
            The date to analyze. Defaults to today if not specified.
        supermarket_id : int, optional
            Filter results for a specific supermarket. If None, aggregates all locations.

        Returns
        -------
        HourlySalesResponse
            Hourly sales data containing:
            - data : list[HourlySales]
                List of hourly sales records, each containing:
                - hour : int
                    Hour of day (0-23 in 24-hour format).
                - revenue : Decimal
                    Total revenue for that hour.
                - transaction_count : int
                    Number of transactions during that hour.
            - target_date : date
                The date analyzed.

        Notes
        -----
        Hours with no sales activity are excluded from results. Results are
        ordered chronologically from hour 0 to hour 23.

        Examples
        --------
        >>> from datetime import date
        >>> service = AnalyticsService(db)
        >>> response = service.get_hourly_sales(target_date=date(2024, 1, 15))
        >>> peak_hour = max(response.data, key=lambda x: x.revenue)
        >>> print(f"Peak sales at hour {peak_hour.hour}: ${peak_hour.revenue}")
        """
        if target_date is None:
            target_date = date.today()

        query = self.db.query(
            func.extract('hour', Purchase.timestamp).label("hour"),
            func.sum(Purchase.total_amount).label("revenue"),
            func.count(Purchase.id).label("transaction_count"),
        ).filter(func.date(Purchase.timestamp) == target_date)

        if supermarket_id:
            query = query.filter(Purchase.supermarket_id == supermarket_id)

        results = query.group_by(func.extract('hour', Purchase.timestamp)).order_by("hour").all()

        data = [
            HourlySales(
                hour=int(r.hour),
                revenue=Decimal(str(r.revenue)),
                transaction_count=r.transaction_count,
            )
            for r in results
        ]

        return HourlySalesResponse(data=data, target_date=target_date)

    def get_weekday_sales(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> WeekdaySalesResponse:
        """
        Get sales by day of week.

        Aggregates sales data by day of the week (Monday-Sunday) to identify
        weekly patterns and busiest/quietest days.

        Parameters
        ----------
        start_date : date, optional
            Start date for the analysis period (inclusive).
        end_date : date, optional
            End date for the analysis period (inclusive).

        Returns
        -------
        WeekdaySalesResponse
            Weekly sales pattern data containing:
            - data : list[WeekdaySales]
                Sales records grouped by weekday, each containing:
                - weekday : int
                    Day of week as integer (0=Sunday, 1=Monday, ..., 6=Saturday).
                - weekday_name : str
                    Human-readable day name.
                - revenue : Decimal
                    Total revenue for that weekday across all weeks in the period.
                - transaction_count : int
                    Total transactions for that weekday.
            - busiest_day : str
                Name of the weekday with highest transaction count.
            - quietest_day : str
                Name of the weekday with lowest transaction count.

        Notes
        -----
        This analysis aggregates across all instances of each weekday in the period.
        For example, all Mondays are combined together.

        Examples
        --------
        >>> from datetime import date, timedelta
        >>> service = AnalyticsService(db)
        >>> end = date.today()
        >>> start = end - timedelta(days=90)
        >>> response = service.get_weekday_sales(start_date=start, end_date=end)
        >>> print(f"Busiest: {response.busiest_day}, Quietest: {response.quietest_day}")
        """
        query = self.db.query(
            func.extract('dow', Purchase.timestamp).label("weekday"),
            func.sum(Purchase.total_amount).label("revenue"),
            func.count(Purchase.id).label("transaction_count"),
        )

        if start_date:
            query = query.filter(func.date(Purchase.timestamp) >= start_date)
        if end_date:
            query = query.filter(func.date(Purchase.timestamp) <= end_date)

        results = query.group_by(func.extract('dow', Purchase.timestamp)).all()

        weekday_names = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

        data = [
            WeekdaySales(
                weekday=int(r.weekday),
                weekday_name=weekday_names[int(r.weekday)],
                revenue=Decimal(str(r.revenue)),
                transaction_count=r.transaction_count,
            )
            for r in sorted(results, key=lambda x: x.weekday)
        ]

        busiest = max(data, key=lambda x: x.transaction_count) if data else None
        quietest = min(data, key=lambda x: x.transaction_count) if data else None

        return WeekdaySalesResponse(
            data=data,
            busiest_day=busiest.weekday_name if busiest else "N/A",
            quietest_day=quietest.weekday_name if quietest else "N/A",
        )

    # ============================================
    # Product Analytics Methods
    # ============================================

    def get_top_products(
        self,
        limit: int = 10,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        supermarket_id: Optional[int] = None,
    ) -> TopProductsResponse:
        """
        Get top selling products by quantity.

        Identifies and ranks products based on total quantity sold during the
        specified period.

        Parameters
        ----------
        limit : int, default=10
            Maximum number of products to return. Must be positive.
        start_date : datetime, optional
            Start of the analysis period (inclusive).
        end_date : datetime, optional
            End of the analysis period (inclusive).
        supermarket_id : int, optional
            Filter results for a specific supermarket. If None, aggregates all locations.

        Returns
        -------
        TopProductsResponse
            Top products data containing:
            - products : list[ProductSales]
                List of products ranked by quantity sold, each containing:
                - product_id : int
                    Unique product identifier.
                - product_name : str
                    Name of the product.
                - total_quantity : int
                    Total units sold.
                - total_revenue : Decimal
                    Total revenue from this product.
                - transaction_count : int
                    Number of transactions including this product.
                - average_quantity_per_transaction : Decimal
                    Average units per transaction (rounded to 2 decimal places).
            - period_start : datetime or None
                Start of the analysis period.
            - period_end : datetime or None
                End of the analysis period.

        Notes
        -----
        Products are ranked by total quantity sold in descending order. All monetary
        values are Decimal types for precision.

        Examples
        --------
        >>> service = AnalyticsService(db)
        >>> response = service.get_top_products(limit=5)
        >>> for i, product in enumerate(response.products, 1):
        ...     print(f"{i}. {product.product_name}: {product.total_quantity} units")
        """
        query = self.db.query(
            Product.id.label("product_id"),
            Product.product_name,
            func.sum(PurchaseItem.quantity).label("total_quantity"),
            func.sum(PurchaseItem.subtotal).label("total_revenue"),
            func.count(distinct(PurchaseItem.purchase_id)).label("transaction_count"),
        ).join(
            PurchaseItem, Product.id == PurchaseItem.product_id
        ).join(
            Purchase, PurchaseItem.purchase_id == Purchase.id
        )

        if start_date:
            query = query.filter(Purchase.timestamp >= start_date)
        if end_date:
            query = query.filter(Purchase.timestamp <= end_date)
        if supermarket_id:
            query = query.filter(Purchase.supermarket_id == supermarket_id)

        results = query.group_by(Product.id).order_by(desc("total_quantity")).limit(limit).all()

        products = [
            ProductSales(
                product_id=r.product_id,
                product_name=r.product_name,
                total_quantity=r.total_quantity,
                total_revenue=Decimal(str(r.total_revenue)),
                transaction_count=r.transaction_count,
                average_quantity_per_transaction=Decimal(str(
                    round(r.total_quantity / r.transaction_count, 2) if r.transaction_count > 0 else 0
                )),
            )
            for r in results
        ]

        return TopProductsResponse(
            products=products,
            period_start=start_date,
            period_end=end_date,
        )

    def get_category_sales(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> CategorySalesResponse:
        """
        Get sales by product category.

        Analyzes sales performance across product categories, showing total revenue,
        items sold, product count, and transaction information per category.

        Parameters
        ----------
        start_date : datetime, optional
            Start of the analysis period (inclusive).
        end_date : datetime, optional
            End of the analysis period (inclusive).

        Returns
        -------
        CategorySalesResponse
            Category sales data containing:
            - categories : list[CategorySales]
                List of categories ranked by revenue, each containing:
                - category : str
                    Category name (or "Uncategorized" for null categories).
                - total_quantity : int
                    Total units sold in this category.
                - total_revenue : Decimal
                    Total revenue from this category.
                - product_count : int
                    Number of distinct products in this category.
                - transaction_count : int
                    Number of transactions including products from this category.
            - period_start : datetime or None
                Start of the analysis period.
            - period_end : datetime or None
                End of the analysis period.

        Notes
        -----
        Categories are ranked by total revenue in descending order. Products without
        a category are grouped under "Uncategorized". All monetary values are Decimal
        types for precision.

        Examples
        --------
        >>> service = AnalyticsService(db)
        >>> response = service.get_category_sales()
        >>> for category in response.categories:
        ...     print(f"{category.category}: ${category.total_revenue} revenue")
        """
        query = self.db.query(
            func.coalesce(Product.category, "Uncategorized").label("category"),
            func.sum(PurchaseItem.quantity).label("total_quantity"),
            func.sum(PurchaseItem.subtotal).label("total_revenue"),
            func.count(distinct(Product.id)).label("product_count"),
            func.count(distinct(PurchaseItem.purchase_id)).label("transaction_count"),
        ).join(
            PurchaseItem, Product.id == PurchaseItem.product_id
        ).join(
            Purchase, PurchaseItem.purchase_id == Purchase.id
        )

        if start_date:
            query = query.filter(Purchase.timestamp >= start_date)
        if end_date:
            query = query.filter(Purchase.timestamp <= end_date)

        results = query.group_by(Product.category).order_by(desc("total_revenue")).all()

        categories = [
            CategorySales(
                category=r.category,
                total_quantity=r.total_quantity,
                total_revenue=Decimal(str(r.total_revenue)),
                product_count=r.product_count,
                transaction_count=r.transaction_count,
            )
            for r in results
        ]

        return CategorySalesResponse(
            categories=categories,
            period_start=start_date,
            period_end=end_date,
        )

    # ============================================
    # Customer Analytics Methods
    # ============================================

    def get_unique_customers_count(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> dict:
        """
        Get count of unique customers who have made purchases.

        Counts the number of distinct customers who completed at least one purchase
        during the specified period.

        Parameters
        ----------
        start_date : datetime, optional
            Start of the analysis period (inclusive). If None, includes all historical data.
        end_date : datetime, optional
            End of the analysis period (inclusive). If None, includes data up to present.

        Returns
        -------
        dict
            Dictionary containing:
            - unique_customers : int
                Count of distinct customers in the period.
            - period_start : str or None
                ISO format string of the start date, or None if not provided.
            - period_end : str or None
                ISO format string of the end date, or None if not provided.

        Notes
        -----
        This method counts unique customer IDs, not user IDs. A customer with multiple
        accounts would be counted multiple times.

        Examples
        --------
        >>> from datetime import datetime, timedelta
        >>> service = AnalyticsService(db)
        >>> end = datetime.now()
        >>> start = end - timedelta(days=7)
        >>> result = service.get_unique_customers_count(start_date=start, end_date=end)
        >>> print(f"Unique customers this week: {result['unique_customers']}")
        """
        query = self.db.query(func.count(distinct(Purchase.customer_id)))

        if start_date:
            query = query.filter(Purchase.timestamp >= start_date)
        if end_date:
            query = query.filter(Purchase.timestamp <= end_date)

        count = query.scalar()

        return {
            "unique_customers": count,
            "period_start": start_date.isoformat() if start_date else None,
            "period_end": end_date.isoformat() if end_date else None,
        }

    def get_loyal_customers(
        self,
        min_purchases: int = 3,
        limit: int = 100,
    ) -> TopCustomersResponse:
        """
        Get customers who have made at least min_purchases purchases (loyal customers).

        Identifies and returns loyal customers based on purchase frequency, ranked
        by total number of purchases.

        Parameters
        ----------
        min_purchases : int, default=3
            Minimum number of purchases to be considered loyal. Must be positive.
        limit : int, default=100
            Maximum number of customers to return. Must be positive.

        Returns
        -------
        TopCustomersResponse
            Loyal customers data containing:
            - customers : list[CustomerAnalytics]
                List of loyal customers ranked by purchase count, each containing:
                - customer_id : int
                    Unique customer identifier.
                - user_id : str
                    User ID as string.
                - total_purchases : int
                    Total number of purchases by this customer.
                - total_spent : Decimal
                    Total amount spent by this customer.
                - average_purchase_value : Decimal
                    Average value per purchase (rounded to 2 decimal places).
                - first_purchase : datetime
                    Timestamp of first purchase.
                - last_purchase : datetime
                    Timestamp of most recent purchase.

        Notes
        -----
        Customers are sorted by total purchase count in descending order. This method
        analyzes all historical data, not limited to a specific period.

        Examples
        --------
        >>> service = AnalyticsService(db)
        >>> response = service.get_loyal_customers(min_purchases=5, limit=20)
        >>> for customer in response.customers:
        ...     print(f"Customer {customer.user_id}: {customer.total_purchases} purchases")
        """
        query = self.db.query(
            Customer.id.label("customer_id"),
            func.cast(Customer.user_id, String).label("user_id"),
            func.count(Purchase.id).label("total_purchases"),
            func.sum(Purchase.total_amount).label("total_spent"),
            func.min(Purchase.timestamp).label("first_purchase"),
            func.max(Purchase.timestamp).label("last_purchase"),
        ).join(
            Purchase, Customer.id == Purchase.customer_id
        ).group_by(Customer.id).having(
            func.count(Purchase.id) >= min_purchases
        ).order_by(desc("total_purchases")).limit(limit)

        results = query.all()

        customers = [
            CustomerAnalytics(
                customer_id=r.customer_id,
                user_id=r.user_id,
                total_purchases=r.total_purchases,
                total_spent=Decimal(str(r.total_spent)),
                average_purchase_value=Decimal(str(r.total_spent / r.total_purchases)).quantize(Decimal("0.01")),
                first_purchase=r.first_purchase,
                last_purchase=r.last_purchase,
            )
            for r in results
        ]

        return TopCustomersResponse(customers=customers)

    def get_top_customers(
        self,
        limit: int = 10,
        by: str = "spent",
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> TopCustomersResponse:
        """
        Get top customers by total spent or number of purchases.

        Identifies top-performing customers during a specified period, ranked either
        by total spending or by number of transactions.

        Parameters
        ----------
        limit : int, default=10
            Maximum number of customers to return. Must be positive.
        by : str, default="spent"
            Ranking criteria: "spent" for total amount spent, "purchases" for
            transaction count.
        start_date : datetime, optional
            Start of the analysis period (inclusive).
        end_date : datetime, optional
            End of the analysis period (inclusive).

        Returns
        -------
        TopCustomersResponse
            Top customers data containing:
            - customers : list[CustomerAnalytics]
                List of top customers, each containing:
                - customer_id : int
                    Unique customer identifier.
                - user_id : str
                    User ID as string.
                - total_purchases : int
                    Total number of purchases in the period.
                - total_spent : Decimal
                    Total amount spent in the period.
                - average_purchase_value : Decimal
                    Average value per purchase (rounded to 2 decimal places).
                - first_purchase : datetime
                    Timestamp of first purchase in the period.
                - last_purchase : datetime
                    Timestamp of most recent purchase in the period.
            - period_start : datetime or None
                Start of the analysis period.
            - period_end : datetime or None
                End of the analysis period.

        Notes
        -----
        The ranking is determined by the 'by' parameter. Default ranking is by total
        amount spent. All monetary values are Decimal types for precision.

        Examples
        --------
        >>> from datetime import datetime, timedelta
        >>> service = AnalyticsService(db)
        >>> end = datetime.now()
        >>> start = end - timedelta(days=30)
        >>> # Top spenders
        >>> response = service.get_top_customers(limit=10, by="spent", start_date=start, end_date=end)
        >>> # Most frequent buyers
        >>> response = service.get_top_customers(limit=10, by="purchases", start_date=start, end_date=end)
        """
        query = self.db.query(
            Customer.id.label("customer_id"),
            func.cast(Customer.user_id, String).label("user_id"),
            func.count(Purchase.id).label("total_purchases"),
            func.sum(Purchase.total_amount).label("total_spent"),
            func.min(Purchase.timestamp).label("first_purchase"),
            func.max(Purchase.timestamp).label("last_purchase"),
        ).join(
            Purchase, Customer.id == Purchase.customer_id
        )

        if start_date:
            query = query.filter(Purchase.timestamp >= start_date)
        if end_date:
            query = query.filter(Purchase.timestamp <= end_date)

        query = query.group_by(Customer.id)

        if by == "purchases":
            query = query.order_by(desc("total_purchases"))
        else:
            query = query.order_by(desc("total_spent"))

        results = query.limit(limit).all()

        customers = [
            CustomerAnalytics(
                customer_id=r.customer_id,
                user_id=r.user_id,
                total_purchases=r.total_purchases,
                total_spent=Decimal(str(r.total_spent)),
                average_purchase_value=Decimal(str(r.total_spent / r.total_purchases)).quantize(Decimal("0.01")),
                first_purchase=r.first_purchase,
                last_purchase=r.last_purchase,
            )
            for r in results
        ]

        return TopCustomersResponse(
            customers=customers,
            period_start=start_date,
            period_end=end_date,
        )

    # ============================================
    # Supermarket Analytics Methods
    # ============================================

    def compare_supermarkets(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> SupermarketComparisonResponse:
        """
        Compare performance across all supermarkets.

        Generates a comparative analysis of all supermarket locations, including
        revenue, transaction volume, customer engagement, and item sales metrics.

        Parameters
        ----------
        start_date : datetime, optional
            Start of the analysis period (inclusive).
        end_date : datetime, optional
            End of the analysis period (inclusive).

        Returns
        -------
        SupermarketComparisonResponse
            Supermarket comparison data containing:
            - supermarkets : list[SupermarketAnalytics]
                List of supermarkets ranked by revenue, each containing:
                - supermarket_id : int
                    Unique supermarket identifier.
                - supermarket_name : str
                    Name of the supermarket.
                - external_id : int or None
                    External reference ID.
                - total_revenue : Decimal
                    Total revenue in the period.
                - total_transactions : int
                    Total number of transactions.
                - total_items_sold : int
                    Total quantity of items sold.
                - average_transaction_value : Decimal
                    Average value per transaction (rounded to 2 decimal places).
                - unique_customers : int
                    Number of distinct customers.
            - period_start : datetime or None
                Start of the analysis period.
            - period_end : datetime or None
                End of the analysis period.

        Notes
        -----
        Supermarkets are ranked by total revenue in descending order. Locations with
        no sales in the period are included with zero values. All monetary values are
        Decimal types for precision.

        Examples
        --------
        >>> from datetime import datetime, timedelta
        >>> service = AnalyticsService(db)
        >>> end = datetime.now()
        >>> start = end - timedelta(days=90)
        >>> response = service.compare_supermarkets(start_date=start, end_date=end)
        >>> for sm in response.supermarkets:
        ...     print(f"{sm.supermarket_name}: ${sm.total_revenue}")
        """
        query = self.db.query(
            Supermarket.id.label("supermarket_id"),
            Supermarket.name.label("supermarket_name"),
            Supermarket.supermarket_id.label("external_id"),
            func.coalesce(func.sum(Purchase.total_amount), 0).label("total_revenue"),
            func.count(Purchase.id).label("total_transactions"),
            func.count(distinct(Purchase.customer_id)).label("unique_customers"),
        ).outerjoin(
            Purchase, Supermarket.id == Purchase.supermarket_id
        )

        if start_date:
            query = query.filter((Purchase.timestamp >= start_date) | (Purchase.timestamp.is_(None)))
        if end_date:
            query = query.filter((Purchase.timestamp <= end_date) | (Purchase.timestamp.is_(None)))

        results = query.group_by(Supermarket.id).order_by(desc("total_revenue")).all()

        # Get items sold per supermarket
        items_query = self.db.query(
            Purchase.supermarket_id,
            func.sum(PurchaseItem.quantity).label("items"),
        ).join(PurchaseItem)

        if start_date:
            items_query = items_query.filter(Purchase.timestamp >= start_date)
        if end_date:
            items_query = items_query.filter(Purchase.timestamp <= end_date)

        items_results = {r.supermarket_id: r.items for r in items_query.group_by(Purchase.supermarket_id).all()}

        supermarkets = [
            SupermarketAnalytics(
                supermarket_id=r.supermarket_id,
                supermarket_name=r.supermarket_name or f"Supermarket {r.external_id}",
                external_id=r.external_id,
                total_revenue=Decimal(str(r.total_revenue)),
                total_transactions=r.total_transactions,
                total_items_sold=items_results.get(r.supermarket_id, 0),
                average_transaction_value=Decimal(str(
                    r.total_revenue / r.total_transactions if r.total_transactions > 0 else 0
                )).quantize(Decimal("0.01")),
                unique_customers=r.unique_customers,
            )
            for r in results
        ]

        return SupermarketComparisonResponse(
            supermarkets=supermarkets,
            period_start=start_date,
            period_end=end_date,
        )

    # ============================================
    # Basket Analytics Methods
    # ============================================

    def get_basket_metrics(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> BasketMetrics:
        """
        Get shopping basket metrics.

        Analyzes customer shopping behavior by calculating statistics about the
        composition and value of shopping baskets during a specified period.

        Parameters
        ----------
        start_date : datetime, optional
            Start of the analysis period (inclusive).
        end_date : datetime, optional
            End of the analysis period (inclusive).

        Returns
        -------
        BasketMetrics
            Shopping basket metrics containing:
            - average_basket_size : Decimal
                Average number of items per basket (rounded to 2 decimal places).
            - average_basket_value : Decimal
                Average monetary value of baskets (rounded to 2 decimal places).
            - max_basket_size : int
                Maximum number of items in a single basket.
            - min_basket_size : int
                Minimum number of items in a single basket.
            - median_basket_size : int
                Median number of items per basket.

        Notes
        -----
        Basket size is defined as the total quantity of items in a purchase.
        Basket value is the total monetary amount. If no baskets exist in the
        period, all metrics return zero. The median calculation uses integer
        division for the midpoint.

        Examples
        --------
        >>> from datetime import datetime, timedelta
        >>> service = AnalyticsService(db)
        >>> end = datetime.now()
        >>> start = end - timedelta(days=7)
        >>> metrics = service.get_basket_metrics(start_date=start, end_date=end)
        >>> print(f"Average basket size: {metrics.average_basket_size} items")
        >>> print(f"Average basket value: ${metrics.average_basket_value}")
        """
        # Get basket sizes (items per purchase)
        query = self.db.query(
            Purchase.id,
            func.sum(PurchaseItem.quantity).label("basket_size"),
            Purchase.total_amount.label("basket_value"),
        ).join(PurchaseItem)

        if start_date:
            query = query.filter(Purchase.timestamp >= start_date)
        if end_date:
            query = query.filter(Purchase.timestamp <= end_date)

        results = query.group_by(Purchase.id).all()

        if not results:
            return BasketMetrics(
                average_basket_size=Decimal("0.00"),
                average_basket_value=Decimal("0.00"),
                max_basket_size=0,
                min_basket_size=0,
                median_basket_size=0,
            )

        sizes = [int(r.basket_size) for r in results]
        values = [float(r.basket_value) for r in results]

        # Calculate median
        sorted_sizes = sorted(sizes)
        n = len(sorted_sizes)
        median = sorted_sizes[n // 2] if n % 2 == 1 else (sorted_sizes[n // 2 - 1] + sorted_sizes[n // 2]) // 2

        return BasketMetrics(
            average_basket_size=Decimal(str(round(sum(sizes) / len(sizes), 2))),
            average_basket_value=Decimal(str(round(sum(values) / len(values), 2))),
            max_basket_size=max(sizes),
            min_basket_size=min(sizes),
            median_basket_size=median,
        )

