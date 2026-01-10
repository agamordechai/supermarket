"""
Analytics API Router

Provides business intelligence and analytics endpoints for the supermarket system.

This module contains FastAPI route handlers for accessing analytics data, organized
into logical groups: Dashboard & Summary, Sales Analytics, Product Analytics, Customer
Analytics, Supermarket Analytics, and Basket Analytics. All endpoints return structured
responses and support optional filtering by date range and supermarket location.

Features
--------
- Dashboard KPI summaries with period-over-period comparisons
- Time-series sales analysis (daily, hourly, weekday patterns)
- Product performance analytics and category breakdown
- Customer analysis (top customers, loyal customers, unique counts)
- Multi-location supermarket performance comparison
- Shopping basket behavior metrics

Notes
-----
All endpoints require a database session and use dependency injection to obtain
an AnalyticsService instance. Timestamp parameters support ISO 8601 format.

Examples
--------
Common endpoint patterns::

    GET /analytics/dashboard
    GET /analytics/sales/summary?start_date=2024-01-01&end_date=2024-01-31
    GET /analytics/products/top?limit=10
    GET /analytics/customers/top?by=spent&limit=5
"""
from datetime import datetime, date
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.models import get_db
from app.schemas import (
    SalesSummary,
    DailySalesResponse,
    TopProductsResponse,
    TopCustomersResponse,
    SupermarketComparisonResponse,
    DashboardSummary,
    CategorySalesResponse,
    BasketMetrics,
    WeekdaySalesResponse,
    HourlySalesResponse,
)
from app.services import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["analytics"])


def get_analytics_service(db: Session = Depends(get_db)) -> AnalyticsService:
    """
    Dependency to get analytics service instance.

    FastAPI dependency that provides an AnalyticsService instance configured with
    the current database session. This dependency is used across all analytics endpoints
    to ensure consistent database access.

    Parameters
    ----------
    db : Session
        SQLAlchemy database session provided by FastAPI dependency injection.

    Returns
    -------
    AnalyticsService
        A service instance ready to execute analytics queries.

    Notes
    -----
    This dependency is automatically resolved by FastAPI's dependency injection system.
    The database session is managed by the application's lifecycle and is automatically
    cleaned up after the request completes.

    Examples
    --------
    This dependency is used internally in endpoint handlers::

        @router.get("/dashboard")
        def get_dashboard(service: AnalyticsService = Depends(get_analytics_service)):
            return service.get_dashboard_summary()
    """
    return AnalyticsService(db)


# ============================================
# Dashboard & Summary Endpoints
# ============================================

@router.get("/dashboard", response_model=DashboardSummary)
def get_dashboard_summary(
    service: AnalyticsService = Depends(get_analytics_service),
):
    """
    Get summary metrics for the dashboard.

    Retrieves key performance indicators (KPIs) for the current day, week, and month,
    including revenue totals, transaction counts, and period-over-period comparisons.

    Returns
    -------
    DashboardSummary
        Dashboard metrics including:
        - Total revenue and transaction counts (today, week, month)
        - Active customer count for the month
        - Top-selling product today
        - Revenue change percentages vs previous periods

    Notes
    -----
    All metrics are calculated in UTC timezone. This endpoint provides a quick overview
    of business performance suitable for dashboard displays.

    Examples
    --------
    To fetch dashboard metrics::

        GET /analytics/dashboard

    Response::

        {
            "total_revenue_today": "1250.50",
            "total_revenue_this_week": "8750.00",
            "total_revenue_this_month": "35000.00",
            "transactions_today": 42,
            "active_customers_this_month": 258,
            "revenue_change_vs_yesterday": "12.50"
        }
    """
    return service.get_dashboard_summary()


@router.get("/sales/summary", response_model=SalesSummary)
def get_sales_summary(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    supermarket_id: Optional[int] = Query(None),
    service: AnalyticsService = Depends(get_analytics_service),
):
    """
    Get overall sales summary for a period.

    Calculates comprehensive sales metrics for the specified time range and/or
    supermarket location.

    Parameters
    ----------
    start_date : datetime, optional
        Start of the analysis period (ISO 8601 format). If not provided, includes
        all historical data.
    end_date : datetime, optional
        End of the analysis period (ISO 8601 format). If not provided, includes
        data through the present.
    supermarket_id : int, optional
        Filter results for a specific supermarket. If not provided, aggregates
        across all locations.
    service : AnalyticsService
        Injected analytics service instance.

    Returns
    -------
    SalesSummary
        Sales metrics including:
        - Total revenue, transaction count, and items sold
        - Average transaction value
        - Period start and end dates

    Notes
    -----
    Query parameters follow ISO 8601 date-time format. All date ranges are inclusive.

    Examples
    --------
    To fetch monthly sales summary::

        GET /analytics/sales/summary?start_date=2024-01-01T00:00:00&end_date=2024-01-31T23:59:59

    To fetch sales for a specific supermarket::

        GET /analytics/sales/summary?supermarket_id=5

    Response::

        {
            "total_revenue": "35000.00",
            "total_transactions": 250,
            "total_items_sold": 1200,
            "average_transaction_value": "140.00",
            "period_start": "2024-01-01T00:00:00",
            "period_end": "2024-01-31T23:59:59"
        }
    """
    return service.get_sales_summary(
        start_date=start_date,
        end_date=end_date,
        supermarket_id=supermarket_id,
    )


# ============================================
# Sales Analytics Endpoints
# ============================================

@router.get("/sales/daily", response_model=DailySalesResponse)
def get_daily_sales(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    supermarket_id: Optional[int] = Query(None),
    service: AnalyticsService = Depends(get_analytics_service),
):
    """
    Get daily sales data.

    Provides time-series sales data aggregated by day, suitable for trend analysis
    and forecasting. Each record includes revenue, transaction count, and items sold.

    Parameters
    ----------
    start_date : date, optional
        Start date for analysis (format: YYYY-MM-DD).
    end_date : date, optional
        End date for analysis (format: YYYY-MM-DD).
    supermarket_id : int, optional
        Filter results for a specific supermarket.
    service : AnalyticsService
        Injected analytics service instance.

    Returns
    -------
    DailySalesResponse
        Daily sales data containing:
        - data : list of daily sales records with date, revenue, transactions, items sold
        - total_days : number of days in the result set

    Notes
    -----
    Days without sales activity are excluded from results. Data is sorted chronologically.

    Examples
    --------
    To fetch daily sales for a 30-day period::

        GET /analytics/sales/daily?start_date=2024-01-01&end_date=2024-01-31

    Response::

        {
            "data": [
                {
                    "date": "2024-01-01",
                    "revenue": "1250.50",
                    "transaction_count": 42,
                    "items_sold": 156
                },
                ...
            ],
            "total_days": 30
        }
    """
    return service.get_daily_sales(
        start_date=start_date,
        end_date=end_date,
        supermarket_id=supermarket_id,
    )


@router.get("/sales/hourly", response_model=HourlySalesResponse)
def get_hourly_sales(
    target_date: Optional[date] = Query(None, description="Date to analyze (defaults to today)"),
    supermarket_id: Optional[int] = Query(None),
    service: AnalyticsService = Depends(get_analytics_service),
):
    """
    Get hourly sales distribution.

    Analyzes sales patterns by hour of day, revealing peak business hours and
    customer traffic patterns.

    Parameters
    ----------
    target_date : date, optional
        Date to analyze (format: YYYY-MM-DD). Defaults to today if not provided.
    supermarket_id : int, optional
        Filter results for a specific supermarket. If not provided, aggregates all.
    service : AnalyticsService
        Injected analytics service instance.

    Returns
    -------
    HourlySalesResponse
        Hourly sales data containing:
        - data : list of hourly records with hour (0-23), revenue, and transaction count
        - target_date : the analyzed date

    Notes
    -----
    Hours with no sales are excluded from the results. Hour values follow 24-hour
    format (0 = midnight, 23 = 11 PM).

    Examples
    --------
    To fetch hourly sales for today::

        GET /analytics/sales/hourly

    To fetch hourly sales for a specific date::

        GET /analytics/sales/hourly?target_date=2024-01-15

    Response::

        {
            "data": [
                {
                    "hour": 8,
                    "revenue": "250.00",
                    "transaction_count": 15
                },
                {
                    "hour": 9,
                    "revenue": "425.50",
                    "transaction_count": 28
                },
                ...
            ],
            "target_date": "2024-01-15"
        }
    """
    return service.get_hourly_sales(
        target_date=target_date,
        supermarket_id=supermarket_id,
    )


@router.get("/sales/weekday", response_model=WeekdaySalesResponse)
def get_weekday_sales(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    service: AnalyticsService = Depends(get_analytics_service),
):
    """
    Get sales by day of week.

    Identifies weekly patterns by aggregating sales across all instances of each
    weekday within the period, revealing which days are typically busiest or quietest.

    Parameters
    ----------
    start_date : date, optional
        Start date for analysis (format: YYYY-MM-DD).
    end_date : date, optional
        End date for analysis (format: YYYY-MM-DD).
    service : AnalyticsService
        Injected analytics service instance.

    Returns
    -------
    WeekdaySalesResponse
        Weekday sales data containing:
        - data : list of sales records grouped by day of week
        - busiest_day : name of weekday with highest transaction count
        - quietest_day : name of weekday with lowest transaction count

    Notes
    -----
    Weekday values: 0=Sunday, 1=Monday, ..., 6=Saturday. Data aggregates across
    all weeks in the period for each day of week.

    Examples
    --------
    To fetch weekly patterns for a 90-day period::

        GET /analytics/sales/weekday?start_date=2024-01-01&end_date=2024-03-31

    Response::

        {
            "data": [
                {
                    "weekday": 0,
                    "weekday_name": "Sunday",
                    "revenue": "5000.00",
                    "transaction_count": 180
                },
                {
                    "weekday": 1,
                    "weekday_name": "Monday",
                    "revenue": "7200.00",
                    "transaction_count": 256
                },
                ...
            ],
            "busiest_day": "Saturday",
            "quietest_day": "Sunday"
        }
    """
    return service.get_weekday_sales(
        start_date=start_date,
        end_date=end_date,
    )


# ============================================
# Product Analytics Endpoints
# ============================================

@router.get("/products/top", response_model=TopProductsResponse)
def get_top_products(
    limit: int = Query(10, ge=1, le=100),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    supermarket_id: Optional[int] = Query(None),
    service: AnalyticsService = Depends(get_analytics_service),
):
    """
    Get top selling products by quantity.

    Identifies the best-performing products based on total units sold during the
    specified period. Results include revenue contribution and average sales per transaction.

    Parameters
    ----------
    limit : int, default=10
        Maximum number of products to return. Range: 1-100.
    start_date : datetime, optional
        Start of the analysis period (ISO 8601 format).
    end_date : datetime, optional
        End of the analysis period (ISO 8601 format).
    supermarket_id : int, optional
        Filter results for a specific supermarket.
    service : AnalyticsService
        Injected analytics service instance.

    Returns
    -------
    TopProductsResponse
        Top products data containing:
        - products : list of products ranked by total quantity sold
        - period_start : start date of analysis
        - period_end : end date of analysis

    Notes
    -----
    Products are ranked by total quantity sold in descending order. Each product
    record includes ID, name, quantities, revenue, transaction count, and average
    quantity per transaction.

    Examples
    --------
    To fetch the top 5 selling products::

        GET /analytics/products/top?limit=5

    To fetch top products for a specific month::

        GET /analytics/products/top?limit=10&start_date=2024-01-01T00:00:00&end_date=2024-01-31T23:59:59

    Response::

        {
            "products": [
                {
                    "product_id": 42,
                    "product_name": "Fresh Bread",
                    "total_quantity": 1500,
                    "total_revenue": "3000.00",
                    "transaction_count": 850,
                    "average_quantity_per_transaction": "1.76"
                },
                ...
            ],
            "period_start": "2024-01-01T00:00:00",
            "period_end": "2024-01-31T23:59:59"
        }
    """
    return service.get_top_products(
        limit=limit,
        start_date=start_date,
        end_date=end_date,
        supermarket_id=supermarket_id,
    )


@router.get("/products/categories", response_model=CategorySalesResponse)
def get_category_sales(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    service: AnalyticsService = Depends(get_analytics_service),
):
    """
    Get sales by product category.

    Analyzes sales performance across all product categories, showing which categories
    are driving the most revenue and traffic.

    Parameters
    ----------
    start_date : datetime, optional
        Start of the analysis period (ISO 8601 format).
    end_date : datetime, optional
        End of the analysis period (ISO 8601 format).
    service : AnalyticsService
        Injected analytics service instance.

    Returns
    -------
    CategorySalesResponse
        Category sales data containing:
        - categories : list of categories ranked by revenue
        - period_start : start date of analysis
        - period_end : end date of analysis

    Notes
    -----
    Categories are ranked by total revenue in descending order. Products without
    a category are grouped under "Uncategorized". Each category record includes
    total quantity, revenue, distinct product count, and transaction count.

    Examples
    --------
    To fetch category sales::

        GET /analytics/products/categories

    To fetch category sales for a specific period::

        GET /analytics/products/categories?start_date=2024-01-01T00:00:00&end_date=2024-01-31T23:59:59

    Response::

        {
            "categories": [
                {
                    "category": "Fresh Produce",
                    "total_quantity": 5000,
                    "total_revenue": "12500.00",
                    "product_count": 45,
                    "transaction_count": 2800
                },
                {
                    "category": "Dairy",
                    "total_quantity": 3200,
                    "total_revenue": "9600.00",
                    "product_count": 28,
                    "transaction_count": 2100
                },
                ...
            ],
            "period_start": "2024-01-01T00:00:00",
            "period_end": "2024-01-31T23:59:59"
        }
    """
    return service.get_category_sales(
        start_date=start_date,
        end_date=end_date,
    )


# ============================================
# Customer Analytics Endpoints
# ============================================

@router.get("/customers/unique-count")
def get_unique_customers_count(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    service: AnalyticsService = Depends(get_analytics_service),
):
    """
    Get count of unique customers who have made purchases.

    Returns the number of distinct customers who completed at least one purchase
    during the specified period, useful for measuring customer base growth and
    market penetration.

    Parameters
    ----------
    start_date : datetime, optional
        Start of the analysis period (ISO 8601 format). If not provided, includes
        all historical data.
    end_date : datetime, optional
        End of the analysis period (ISO 8601 format). If not provided, includes
        data through the present.
    service : AnalyticsService
        Injected analytics service instance.

    Returns
    -------
    dict
        Customer count data containing:
        - unique_customers : int - number of distinct customers
        - period_start : str or null - start date in ISO format
        - period_end : str or null - end date in ISO format

    Notes
    -----
    Each customer ID is counted only once regardless of purchase frequency. Customers
    are counted per unique customer_id, not per user_id.

    Examples
    --------
    To fetch total unique customers all-time::

        GET /analytics/customers/unique-count

    To fetch unique customers for a specific period::

        GET /analytics/customers/unique-count?start_date=2024-01-01T00:00:00&end_date=2024-01-31T23:59:59

    Response::

        {
            "unique_customers": 1250,
            "period_start": "2024-01-01T00:00:00",
            "period_end": "2024-01-31T23:59:59"
        }
    """
    return service.get_unique_customers_count(
        start_date=start_date,
        end_date=end_date,
    )


@router.get("/customers/loyal", response_model=TopCustomersResponse)
def get_loyal_customers(
    min_purchases: int = Query(3, ge=1, description="Minimum number of purchases to be considered loyal"),
    limit: int = Query(100, ge=1, le=1000),
    service: AnalyticsService = Depends(get_analytics_service),
):
    """
    Get customers who have made at least min_purchases purchases (loyal customers).

    Identifies long-term customers with repeat purchase behavior, ranked by purchase
    frequency. Useful for loyalty program targeting and retention marketing.

    Parameters
    ----------
    min_purchases : int, default=3
        Minimum number of purchases required to be considered loyal. Range: >= 1.
    limit : int, default=100
        Maximum number of customers to return. Range: 1-1000.
    service : AnalyticsService
        Injected analytics service instance.

    Returns
    -------
    TopCustomersResponse
        Loyal customers data containing:
        - customers : list of customers with purchase history and spending metrics
        - period_start : null (not applicable for loyalty analysis)
        - period_end : null (not applicable for loyalty analysis)

    Notes
    -----
    Customers are ranked by total purchase count in descending order. Analysis uses
    all historical data, not limited to a specific period. Each customer record includes
    total purchases, total spending, average purchase value, and first/last purchase dates.

    Examples
    --------
    To fetch customers with at least 5 purchases::

        GET /analytics/customers/loyal?min_purchases=5&limit=50

    Response::

        {
            "customers": [
                {
                    "customer_id": 1,
                    "user_id": "user123",
                    "total_purchases": 25,
                    "total_spent": "2500.00",
                    "average_purchase_value": "100.00",
                    "first_purchase": "2023-01-15T10:30:00",
                    "last_purchase": "2024-01-10T18:45:00"
                },
                ...
            ],
            "period_start": null,
            "period_end": null
        }
    """
    return service.get_loyal_customers(
        min_purchases=min_purchases,
        limit=limit,
    )


@router.get("/customers/top", response_model=TopCustomersResponse)
def get_top_customers(
    limit: int = Query(10, ge=1, le=100),
    by: str = Query("spent", description="Sort by: 'spent' or 'purchases'"),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    service: AnalyticsService = Depends(get_analytics_service),
):
    """
    Get top customers by total spent or number of purchases.

    Identifies top-performing customers during a period, ranked either by total
    spending (revenue-focused) or by purchase frequency (engagement-focused).

    Parameters
    ----------
    limit : int, default=10
        Maximum number of customers to return. Range: 1-100.
    by : str, default="spent"
        Ranking criteria: "spent" for total amount spent (descending), or "purchases"
        for transaction count (descending).
    start_date : datetime, optional
        Start of the analysis period (ISO 8601 format).
    end_date : datetime, optional
        End of the analysis period (ISO 8601 format).
    service : AnalyticsService
        Injected analytics service instance.

    Returns
    -------
    TopCustomersResponse
        Top customers data containing:
        - customers : list of customers ranked by selected criteria
        - period_start : start date of analysis
        - period_end : end date of analysis

    Notes
    -----
    The 'by' parameter determines sort order: "spent" sorts by total_spent descending,
    "purchases" sorts by total_purchases descending. Each customer record includes
    all purchase metrics and timestamps.

    Examples
    --------
    To fetch top 10 customers by spending::

        GET /analytics/customers/top?limit=10&by=spent

    To fetch top 20 most frequent customers for a specific month::

        GET /analytics/customers/top?limit=20&by=purchases&start_date=2024-01-01T00:00:00&end_date=2024-01-31T23:59:59

    Response::

        {
            "customers": [
                {
                    "customer_id": 5,
                    "user_id": "vip_user",
                    "total_purchases": 15,
                    "total_spent": "5000.00",
                    "average_purchase_value": "333.33",
                    "first_purchase": "2023-06-01T14:20:00",
                    "last_purchase": "2024-01-10T16:45:00"
                },
                ...
            ],
            "period_start": "2024-01-01T00:00:00",
            "period_end": "2024-01-31T23:59:59"
        }
    """
    return service.get_top_customers(
        limit=limit,
        by=by,
        start_date=start_date,
        end_date=end_date,
    )


# ============================================
# Supermarket Analytics Endpoints
# ============================================

@router.get("/supermarkets/comparison", response_model=SupermarketComparisonResponse)
def compare_supermarkets(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    service: AnalyticsService = Depends(get_analytics_service),
):
    """
    Compare performance across all supermarkets.

    Generates a comprehensive comparison of all supermarket locations, showing
    relative performance in revenue, transactions, customer engagement, and
    operational metrics.

    Parameters
    ----------
    start_date : datetime, optional
        Start of the analysis period (ISO 8601 format).
    end_date : datetime, optional
        End of the analysis period (ISO 8601 format).
    service : AnalyticsService
        Injected analytics service instance.

    Returns
    -------
    SupermarketComparisonResponse
        Supermarket comparison data containing:
        - supermarkets : list of all supermarkets ranked by revenue
        - period_start : start date of analysis
        - period_end : end date of analysis

    Notes
    -----
    All supermarket locations are included in results, even those with no sales
    in the period (showing zero metrics). Locations are ranked by total revenue
    in descending order. Each supermarket record includes revenue, transaction count,
    items sold, average transaction value, and unique customer count.

    Examples
    --------
    To fetch all supermarkets performance::

        GET /analytics/supermarkets/comparison

    To fetch supermarket comparison for a specific quarter::

        GET /analytics/supermarkets/comparison?start_date=2024-01-01T00:00:00&end_date=2024-03-31T23:59:59

    Response::

        {
            "supermarkets": [
                {
                    "supermarket_id": 1,
                    "supermarket_name": "Downtown Store",
                    "external_id": 101,
                    "total_revenue": "50000.00",
                    "total_transactions": 1200,
                    "total_items_sold": 8500,
                    "average_transaction_value": "41.67",
                    "unique_customers": 850
                },
                {
                    "supermarket_id": 2,
                    "supermarket_name": "Mall Location",
                    "external_id": 102,
                    "total_revenue": "42000.00",
                    "total_transactions": 980,
                    "total_items_sold": 7200,
                    "average_transaction_value": "42.86",
                    "unique_customers": 720
                },
                ...
            ],
            "period_start": "2024-01-01T00:00:00",
            "period_end": "2024-03-31T23:59:59"
        }
    """
    return service.compare_supermarkets(
        start_date=start_date,
        end_date=end_date,
    )


# ============================================
# Basket Analytics Endpoints
# ============================================

@router.get("/basket/metrics", response_model=BasketMetrics)
def get_basket_metrics(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    service: AnalyticsService = Depends(get_analytics_service),
):
    """
    Get shopping basket metrics.

    Analyzes customer shopping behavior through basket composition statistics,
    including average basket size, value, and distribution metrics.

    Parameters
    ----------
    start_date : datetime, optional
        Start of the analysis period (ISO 8601 format).
    end_date : datetime, optional
        End of the analysis period (ISO 8601 format).
    service : AnalyticsService
        Injected analytics service instance.

    Returns
    -------
    BasketMetrics
        Shopping basket statistics containing:
        - average_basket_size : Decimal - mean items per basket
        - average_basket_value : Decimal - mean monetary value per basket
        - max_basket_size : int - largest basket size
        - min_basket_size : int - smallest basket size
        - median_basket_size : int - middle value of basket sizes

    Notes
    -----
    Basket size is defined as total item quantity per purchase. Basket value is
    the total monetary amount. If no baskets exist in the period, all metrics
    return zero. Averages are rounded to 2 decimal places.

    Examples
    --------
    To fetch basket metrics for all time::

        GET /analytics/basket/metrics

    To fetch basket metrics for a specific month::

        GET /analytics/basket/metrics?start_date=2024-01-01T00:00:00&end_date=2024-01-31T23:59:59

    Response::

        {
            "average_basket_size": "4.25",
            "average_basket_value": "45.50",
            "max_basket_size": 52,
            "min_basket_size": 1,
            "median_basket_size": 4
        }
    """
    return service.get_basket_metrics(
        start_date=start_date,
        end_date=end_date,
    )
