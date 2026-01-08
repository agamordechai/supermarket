"""
Analytics Service - Business Logic Layer
"""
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


class AnalyticsService:
    """Service class for analytics-related business logic."""

    def __init__(self, db: Session):
        self.db = db

    # ============================================
    # Dashboard & Summary Methods
    # ============================================

    def get_dashboard_summary(self) -> DashboardSummary:
        """Get summary metrics for the dashboard."""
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
        """Get overall sales summary for a period."""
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
        """Get daily sales data."""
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

        return DailySalesResponse(data=data, total_days=len(data))

    def get_hourly_sales(
        self,
        target_date: Optional[date] = None,
        supermarket_id: Optional[int] = None,
    ) -> HourlySalesResponse:
        """Get hourly sales distribution."""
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
        """Get sales by day of week."""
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
        """Get top selling products by quantity."""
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
        """Get sales by product category."""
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
        """Get count of unique customers who have made purchases."""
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
        """Get customers who have made at least min_purchases purchases (loyal customers)."""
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
        """Get top customers by total spent or number of purchases."""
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
        """Compare performance across all supermarkets."""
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
        """Get shopping basket metrics."""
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

