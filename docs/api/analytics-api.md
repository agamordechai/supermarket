# Analytics Service API Documentation

Base URL: `http://localhost:8002`

## Authentication

Currently, no authentication is required. Future versions may implement JWT or API key authentication.

## Endpoints

### Health Check

#### GET /health
Basic health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "analytics-service"
}
```

#### GET /health/db
Health check with database connectivity verification.

**Response:**
```json
{
  "status": "healthy",
  "service": "analytics-service",
  "database": "connected"
}
```

---

## Dashboard

### GET /api/analytics/dashboard
Get summary metrics for the dashboard.

**Response:**
```json
{
  "total_revenue_today": "1500.00",
  "total_revenue_this_week": "10500.00",
  "total_revenue_this_month": "45000.00",
  "transactions_today": 150,
  "transactions_this_week": 1050,
  "transactions_this_month": 4500,
  "active_customers_this_month": 800,
  "top_product_today": "milk",
  "revenue_change_vs_yesterday": "12.5",
  "revenue_change_vs_last_week": "8.3"
}
```

---

## Sales Analytics

### GET /api/analytics/sales/summary
Get overall sales summary for a period.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| start_date | datetime | null | Filter from date |
| end_date | datetime | null | Filter to date |
| supermarket_id | integer | null | Filter by supermarket |

**Response:**
```json
{
  "total_revenue": "45000.00",
  "total_transactions": 4500,
  "total_items_sold": 13500,
  "average_transaction_value": "10.00",
  "period_start": "2025-01-01T00:00:00",
  "period_end": "2025-01-31T23:59:59"
}
```

### GET /api/analytics/sales/daily
Get daily sales data.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| start_date | date | null | Filter from date |
| end_date | date | null | Filter to date |
| supermarket_id | integer | null | Filter by supermarket |

**Response:**
```json
{
  "data": [
    {
      "date": "2025-01-08",
      "revenue": "1500.00",
      "transaction_count": 150,
      "items_sold": 450
    }
  ],
  "total_days": 30
}
```

### GET /api/analytics/sales/hourly
Get hourly sales distribution.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| target_date | date | today | Date to analyze |
| supermarket_id | integer | null | Filter by supermarket |

**Response:**
```json
{
  "data": [
    {
      "hour": 9,
      "revenue": "250.00",
      "transaction_count": 25
    },
    {
      "hour": 10,
      "revenue": "320.00",
      "transaction_count": 32
    }
  ],
  "date": "2025-01-08"
}
```

### GET /api/analytics/sales/weekday
Get sales by day of week.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| start_date | date | null | Filter from date |
| end_date | date | null | Filter to date |

**Response:**
```json
{
  "data": [
    {
      "weekday": 0,
      "weekday_name": "Sunday",
      "revenue": "5000.00",
      "transaction_count": 500
    },
    {
      "weekday": 1,
      "weekday_name": "Monday",
      "revenue": "7500.00",
      "transaction_count": 750
    }
  ],
  "busiest_day": "Saturday",
  "quietest_day": "Sunday"
}
```

---

## Product Analytics

### GET /api/analytics/products/top
Get top selling products by quantity.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| limit | integer | 10 | Number of products (1-100) |
| start_date | datetime | null | Filter from date |
| end_date | datetime | null | Filter to date |
| supermarket_id | integer | null | Filter by supermarket |

**Response:**
```json
{
  "products": [
    {
      "product_id": 1,
      "product_name": "milk",
      "total_quantity": 5000,
      "total_revenue": "7500.00",
      "transaction_count": 4000,
      "average_quantity_per_transaction": "1.25"
    }
  ],
  "period_start": null,
  "period_end": null
}
```

### GET /api/analytics/products/categories
Get sales by product category.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| start_date | datetime | null | Filter from date |
| end_date | datetime | null | Filter to date |

**Response:**
```json
{
  "categories": [
    {
      "category": "dairy",
      "total_quantity": 8000,
      "total_revenue": "12000.00",
      "product_count": 4,
      "transaction_count": 6000
    }
  ],
  "period_start": null,
  "period_end": null
}
```

---

## Customer Analytics

### GET /api/analytics/customers/unique-count
Get count of unique customers who have made purchases.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| start_date | datetime | null | Filter from date |
| end_date | datetime | null | Filter to date |

**Response:**
```json
{
  "unique_customers": 1500,
  "period_start": null,
  "period_end": null
}
```

### GET /api/analytics/customers/loyal
Get customers who have made at least min_purchases purchases (loyal customers).

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| min_purchases | integer | 3 | Minimum purchases to be considered loyal |
| limit | integer | 100 | Maximum customers to return |

**Response:**
```json
{
  "customers": [
    {
      "customer_id": 1,
      "user_id": "123e4567-e89b-12d3-a456-426614174000",
      "total_purchases": 15,
      "total_spent": "250.00",
      "average_purchase_value": "16.67",
      "first_purchase": "2025-01-05T10:30:00",
      "last_purchase": "2025-06-01T14:22:00"
    }
  ]
}
```

### GET /api/analytics/customers/top
Get top customers by total spent or number of purchases.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| limit | integer | 10 | Number of customers (1-100) |
| by | string | "spent" | Sort by: "spent" or "purchases" |
| start_date | datetime | null | Filter from date |
| end_date | datetime | null | Filter to date |

**Response:**
```json
{
  "customers": [
    {
      "customer_id": 1,
      "user_id": "123e4567-e89b-12d3-a456-426614174000",
      "total_purchases": 15,
      "total_spent": "500.00",
      "average_purchase_value": "33.33",
      "first_purchase": "2025-01-05T10:30:00",
      "last_purchase": "2025-06-01T14:22:00"
    }
  ],
  "period_start": null,
  "period_end": null
}
```

---

## Supermarket Analytics

### GET /api/analytics/supermarkets/comparison
Compare performance across all supermarkets.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| start_date | datetime | null | Filter from date |
| end_date | datetime | null | Filter to date |

**Response:**
```json
{
  "supermarkets": [
    {
      "supermarket_id": 1,
      "supermarket_name": "Supermarket Downtown",
      "external_id": "SMKT001",
      "total_revenue": "50000.00",
      "total_transactions": 5000,
      "total_items_sold": 15000,
      "average_transaction_value": "10.00",
      "unique_customers": 1000
    }
  ],
  "period_start": null,
  "period_end": null
}
```

---

## Basket Analytics

### GET /api/analytics/basket/metrics
Get shopping basket metrics.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| start_date | datetime | null | Filter from date |
| end_date | datetime | null | Filter to date |

**Response:**
```json
{
  "average_basket_size": "3.2",
  "average_basket_value": "15.50",
  "max_basket_size": 10,
  "min_basket_size": 1,
  "median_basket_size": 3
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Error message describing the issue"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["query", "parameter_name"],
      "msg": "Validation error message",
      "type": "value_error"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Interactive Documentation

- **Swagger UI**: http://localhost:8002/docs
- **ReDoc**: http://localhost:8002/redoc
- **OpenAPI JSON**: http://localhost:8002/openapi.json

