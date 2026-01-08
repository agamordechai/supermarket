"""
Analytics Service - Pydantic Schemas

This module defines all request/response schemas for the Analytics API.
"""
from datetime import datetime, date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


# ============================================
# Time Range Filters
# ============================================

class DateRangeFilter(BaseModel):
    """Filter by date range."""
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class DateTimeRangeFilter(BaseModel):
    """Filter by datetime range."""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


# ============================================
# Sales Analytics Schemas
# ============================================

class SalesSummary(BaseModel):
    """Overall sales summary."""
    total_revenue: Decimal
    total_transactions: int
    total_items_sold: int
    average_transaction_value: Decimal
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None


class DailySales(BaseModel):
    """Daily sales data."""
    date: date
    revenue: Decimal
    transaction_count: int
    items_sold: int


class DailySalesResponse(BaseModel):
    """Response with daily sales data."""
    data: list[DailySales]
    total_days: int


class HourlySales(BaseModel):
    """Hourly sales data."""
    hour: int = Field(..., ge=0, le=23)
    revenue: Decimal
    transaction_count: int


class HourlySalesResponse(BaseModel):
    """Response with hourly sales data."""
    data: list[HourlySales]
    target_date: Optional[date] = None


# ============================================
# Product Analytics Schemas
# ============================================

class ProductSales(BaseModel):
    """Sales data for a single product."""
    product_id: int
    product_name: str
    total_quantity: int
    total_revenue: Decimal
    transaction_count: int
    average_quantity_per_transaction: Decimal

    model_config = ConfigDict(from_attributes=True)


class TopProductsResponse(BaseModel):
    """Response with top selling products."""
    products: list[ProductSales]
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None


class ProductTrend(BaseModel):
    """Product sales trend over time."""
    product_id: int
    product_name: str
    date: date
    quantity_sold: int
    revenue: Decimal


class ProductTrendResponse(BaseModel):
    """Response with product trend data."""
    product_id: int
    product_name: str
    data: list[ProductTrend]


# ============================================
# Customer Analytics Schemas
# ============================================

class CustomerAnalytics(BaseModel):
    """Analytics for a single customer."""
    customer_id: int
    user_id: str
    total_purchases: int
    total_spent: Decimal
    average_purchase_value: Decimal
    first_purchase: Optional[datetime] = None
    last_purchase: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class TopCustomersResponse(BaseModel):
    """Response with top customers."""
    customers: list[CustomerAnalytics]
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None


class CustomerSegment(BaseModel):
    """Customer segment data."""
    segment_name: str
    customer_count: int
    total_revenue: Decimal
    average_purchase_value: Decimal


class CustomerSegmentsResponse(BaseModel):
    """Response with customer segments."""
    segments: list[CustomerSegment]


# ============================================
# Supermarket Analytics Schemas
# ============================================

class SupermarketAnalytics(BaseModel):
    """Analytics for a single supermarket."""
    supermarket_id: int
    supermarket_name: str
    external_id: str
    total_revenue: Decimal
    total_transactions: int
    total_items_sold: int
    average_transaction_value: Decimal
    unique_customers: int

    model_config = ConfigDict(from_attributes=True)


class SupermarketComparisonResponse(BaseModel):
    """Response comparing supermarket performance."""
    supermarkets: list[SupermarketAnalytics]
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None


class SupermarketDailySales(BaseModel):
    """Daily sales for a supermarket."""
    supermarket_id: int
    date: date
    revenue: Decimal
    transaction_count: int


# ============================================
# Category Analytics Schemas
# ============================================

class CategorySales(BaseModel):
    """Sales data by category."""
    category: str
    total_quantity: int
    total_revenue: Decimal
    product_count: int
    transaction_count: int


class CategorySalesResponse(BaseModel):
    """Response with category sales data."""
    categories: list[CategorySales]
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None


# ============================================
# Basket Analysis Schemas
# ============================================

class BasketMetrics(BaseModel):
    """Shopping basket metrics."""
    average_basket_size: Decimal
    average_basket_value: Decimal
    max_basket_size: int
    min_basket_size: int
    median_basket_size: int


class ProductPair(BaseModel):
    """Frequently bought together product pair."""
    product_1_id: int
    product_1_name: str
    product_2_id: int
    product_2_name: str
    co_occurrence_count: int
    confidence: Decimal = Field(..., description="Probability of buying product_2 given product_1")


class FrequentPairsResponse(BaseModel):
    """Response with frequently bought together products."""
    pairs: list[ProductPair]
    min_support: int


# ============================================
# Time-based Analytics Schemas
# ============================================

class PeakHoursResponse(BaseModel):
    """Response with peak shopping hours."""
    peak_hours: list[HourlySales]
    busiest_hour: int
    quietest_hour: int


class WeekdaySales(BaseModel):
    """Sales by day of week."""
    weekday: int = Field(..., ge=0, le=6, description="0=Monday, 6=Sunday")
    weekday_name: str
    revenue: Decimal
    transaction_count: int


class WeekdaySalesResponse(BaseModel):
    """Response with weekday sales data."""
    data: list[WeekdaySales]
    busiest_day: str
    quietest_day: str


# ============================================
# Dashboard Schemas
# ============================================

class DashboardSummary(BaseModel):
    """Summary data for dashboard."""
    total_revenue_today: Decimal
    total_revenue_this_week: Decimal
    total_revenue_this_month: Decimal
    transactions_today: int
    transactions_this_week: int
    transactions_this_month: int
    active_customers_this_month: int
    top_product_today: Optional[str] = None
    revenue_change_vs_yesterday: Optional[Decimal] = None
    revenue_change_vs_last_week: Optional[Decimal] = None


# ============================================
# Health & Status Schemas
# ============================================

class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    service: str
    database: Optional[str] = None

