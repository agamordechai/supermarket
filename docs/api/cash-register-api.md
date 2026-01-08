# Cash Register Service API Documentation

Base URL: `http://localhost:8001`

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
  "service": "cash-register-service"
}
```

#### GET /health/db
Health check with database connectivity verification.

**Response:**
```json
{
  "status": "healthy",
  "service": "cash-register-service",
  "database": "connected"
}
```

---

## Supermarkets

### GET /api/supermarkets
List all supermarkets with pagination.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| skip | integer | 0 | Number of records to skip |
| limit | integer | 100 | Maximum records to return (1-1000) |

**Response:**
```json
{
  "total": 3,
  "skip": 0,
  "limit": 100,
  "items": [
    {
      "id": 1,
      "supermarket_id": "SMKT001",
      "name": "Supermarket Downtown",
      "location": "Downtown District",
      "created_at": "2025-01-08T10:00:00",
      "updated_at": "2025-01-08T10:00:00"
    }
  ]
}
```

### GET /api/supermarkets/{id}
Get a supermarket by internal ID.

**Path Parameters:**
- `id` (integer): Supermarket internal ID

**Response:** Single supermarket object

### GET /api/supermarkets/by-code/{code}
Get a supermarket by its external code.

**Path Parameters:**
- `code` (string): External supermarket code (e.g., "SMKT001")

### POST /api/supermarkets
Create a new supermarket.

**Request Body:**
```json
{
  "supermarket_id": "SMKT004",
  "name": "New Supermarket",
  "location": "New Location"
}
```

**Response:** Created supermarket object (201)

### PUT /api/supermarkets/{id}
Update a supermarket.

**Request Body:**
```json
{
  "name": "Updated Name",
  "location": "Updated Location"
}
```

### DELETE /api/supermarkets/{id}
Delete a supermarket.

**Response:** 204 No Content

---

## Products

### GET /api/products
List all products with pagination and filtering.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| skip | integer | 0 | Number of records to skip |
| limit | integer | 100 | Maximum records to return |
| category | string | null | Filter by category |
| search | string | null | Search by product name |

**Response:**
```json
{
  "total": 10,
  "skip": 0,
  "limit": 100,
  "items": [
    {
      "id": 1,
      "product_name": "milk",
      "unit_price": "1.50",
      "description": null,
      "category": "dairy",
      "created_at": "2025-01-08T10:00:00",
      "updated_at": "2025-01-08T10:00:00"
    }
  ]
}
```

### GET /api/products/{id}
Get a product by ID.

### GET /api/products/by-name/{name}
Get a product by name.

### GET /api/products/categories/list
Get all unique product categories.

**Response:**
```json
["dairy", "bakery", "produce", "meat"]
```

### POST /api/products
Create a new product.

**Request Body:**
```json
{
  "product_name": "cheese",
  "unit_price": 5.00,
  "description": "Cheddar cheese",
  "category": "dairy"
}
```

### PUT /api/products/{id}
Update a product.

### DELETE /api/products/{id}
Delete a product.

---

## Customers

### GET /api/customers
List all customers with pagination and search.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| skip | integer | 0 | Number of records to skip |
| limit | integer | 100 | Maximum records to return |
| search | string | null | Search by name or email |

**Response:**
```json
{
  "total": 100,
  "skip": 0,
  "limit": 100,
  "items": [
    {
      "id": 1,
      "user_id": "123e4567-e89b-12d3-a456-426614174000",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john@example.com",
      "phone": "555-1234",
      "created_at": "2025-01-08T10:00:00",
      "updated_at": "2025-01-08T10:00:00"
    }
  ]
}
```

### GET /api/customers/{id}
Get a customer by internal ID.

### GET /api/customers/by-uuid/{uuid}
Get a customer by their UUID.

### POST /api/customers
Create a new customer with details.

**Request Body:**
```json
{
  "user_id": "optional-uuid-or-auto-generated",
  "first_name": "Jane",
  "last_name": "Smith",
  "email": "jane@example.com",
  "phone": "555-5678"
}
```

### POST /api/customers/new
Create a new anonymous customer with auto-generated UUID.

**Response:**
```json
{
  "id": 101,
  "user_id": "auto-generated-uuid",
  "first_name": null,
  "last_name": null,
  "email": null,
  "phone": null,
  "created_at": "2025-01-08T10:00:00",
  "updated_at": "2025-01-08T10:00:00"
}
```

### PUT /api/customers/{id}
Update a customer.

### DELETE /api/customers/{id}
Delete a customer.

---

## Purchases

### GET /api/purchases
List all purchases with pagination and filtering.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| skip | integer | 0 | Number of records to skip |
| limit | integer | 100 | Maximum records to return |
| supermarket_id | integer | null | Filter by supermarket |
| customer_id | integer | null | Filter by customer |
| start_date | datetime | null | Filter from date |
| end_date | datetime | null | Filter to date |

**Response:**
```json
{
  "total": 500,
  "skip": 0,
  "limit": 100,
  "items": [
    {
      "id": 1,
      "supermarket_id": 1,
      "customer_id": 1,
      "timestamp": "2025-01-08T14:30:00",
      "total_amount": "6.50",
      "created_at": "2025-01-08T14:30:00"
    }
  ]
}
```

### GET /api/purchases/{id}
Get a purchase by ID with all items.

**Response:**
```json
{
  "id": 1,
  "supermarket_id": 1,
  "customer_id": 1,
  "timestamp": "2025-01-08T14:30:00",
  "total_amount": "6.50",
  "created_at": "2025-01-08T14:30:00",
  "items": [
    {
      "id": 1,
      "purchase_id": 1,
      "product_id": 1,
      "quantity": 2,
      "unit_price": "1.50",
      "subtotal": "3.00",
      "product_name": "milk"
    },
    {
      "id": 2,
      "purchase_id": 1,
      "product_id": 2,
      "quantity": 1,
      "unit_price": "2.00",
      "subtotal": "2.00",
      "product_name": "bread"
    }
  ]
}
```

### POST /api/purchases
Create a new purchase (transaction).

**Request Body:**
```json
{
  "supermarket_id": 1,
  "customer_id": 1,
  "timestamp": "2025-01-08T14:30:00",  // optional, defaults to now
  "items": [
    {"product_id": 1, "quantity": 2},
    {"product_id": 2, "quantity": 1}
  ]
}
```

**Response:** Created purchase with items (201)

### DELETE /api/purchases/{id}
Delete a purchase.

### GET /api/purchases/customer/{customer_id}/history
Get purchase history for a specific customer.

### GET /api/purchases/supermarket/{supermarket_id}/transactions
Get all transactions for a specific supermarket.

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
      "loc": ["body", "field_name"],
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

- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc
- **OpenAPI JSON**: http://localhost:8001/openapi.json

