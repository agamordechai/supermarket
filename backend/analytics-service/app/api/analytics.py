"""
Analytics API Router

Provides business intelligence and analytics endpoints for the supermarket system.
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
    """Dependency to get analytics service instance."""
    return AnalyticsService(db)


# ============================================
# Dashboard & Summary Endpoints
# ============================================

@router.get("/dashboard", response_model=DashboardSummary)
def get_dashboard_summary(
    service: AnalyticsService = Depends(get_analytics_service),
):
    """Get summary metrics for the dashboard."""
    return service.get_dashboard_summary()


@router.get("/sales/summary", response_model=SalesSummary)
def get_sales_summary(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    supermarket_id: Optional[int] = Query(None),
    service: AnalyticsService = Depends(get_analytics_service),
):
    """Get overall sales summary for a period."""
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
    """Get daily sales data."""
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
    """Get hourly sales distribution."""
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
    """Get sales by day of week."""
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
    """Get top selling products by quantity."""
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
    """Get sales by product category."""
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
    """Get count of unique customers who have made purchases."""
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
    """Get customers who have made at least min_purchases purchases (loyal customers)."""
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
    """Get top customers by total spent or number of purchases."""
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
    """Compare performance across all supermarkets."""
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
    """Get shopping basket metrics."""
    return service.get_basket_metrics(
        start_date=start_date,
        end_date=end_date,
    )
