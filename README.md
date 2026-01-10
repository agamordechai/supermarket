# Supermarket Cash Register System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![React 18+](https://img.shields.io/badge/react-18+-61dafb.svg)](https://reactjs.org/)
[![PostgreSQL](https://img.shields.io/badge/postgresql-15-336791.svg)](https://www.postgresql.org/)

A Docker-based microservices system for supermarket cash register operations and analytics.

---

## 🚀 Setup Guide

### Prerequisites

- **Docker** 20.10+ and **Docker Compose** 2.0+
- **Git**

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd supermarket
```

### Step 2: Configure Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

The `.env` file contains the following configuration:

```env
# Database Configuration
POSTGRES_USER=supermarket_user
POSTGRES_PASSWORD=supermarket_pass
POSTGRES_HOST=db
POSTGRES_PORT=5432
POSTGRES_DB=supermarket_db
DATABASE_URL=postgresql://supermarket_user:supermarket_pass@db:5432/supermarket_db

# Service URLs (for inter-service communication)
CASH_REGISTER_SERVICE_URL=http://cash-register-service:8001
ANALYTICS_SERVICE_URL=http://analytics-service:8002

# Frontend Configuration
FRONTEND_URL=http://localhost:3000

# Development Settings
DEBUG=false
LOG_LEVEL=INFO
DB_ECHO_SQL=false

# Connection Pool Settings
DB_POOL_SIZE=5
DB_MAX_OVERFLOW=10
DB_POOL_TIMEOUT=30
DB_POOL_RECYCLE=1800
```

> **Note**: The default values work out of the box for Docker development.

### Step 3: Start the System

```bash
docker compose up -d
```

### Docker Commands Reference

```bash
# Start all services
docker compose up -d

# View logs
docker compose logs -f

# View specific service logs
docker compose logs -f cash-register-service

# Rebuild after changes
docker compose build
docker compose up -d

# Stop all services
docker compose down

# Stop and remove volumes (reset database)
docker compose down -v

# Check service status
docker compose ps
```

---

## 🌐 Access the Application

| Service | URL | Description |
|---------|-----|-------------|
| **Cash Register Frontend** | http://localhost:3001 | Point of sale interface |
| **Analytics Frontend** | http://localhost:3002 | Analytics dashboard |
| **Cash Register API** | http://localhost:8001 | Backend API |
| **Cash Register API Docs** | http://localhost:8001/docs | Swagger documentation |
| **Analytics API** | http://localhost:8002 | Analytics backend API |
| **Analytics API Docs** | http://localhost:8002/docs | Swagger documentation |
| **PostgreSQL** | localhost:5432 | Database |

---

## ✨ Features

### Cash Register Application (Port 3001)

- Select supermarket branch
- Browse product catalog with prices
- Add products to shopping cart
- Support for new and returning customers
- Calculate totals automatically
- Generate receipts

### Analytics Dashboard (Port 3002)

- **Overview**: Daily/weekly/monthly revenue and transactions
- **Top Products**: Best-selling products ranking
- **Customers**: Unique shoppers and loyal customer analysis
- **Stores**: Multi-location performance comparison
- **Basket Metrics**: Average basket size and value

### API Endpoints

#### Cash Register Service (Port 8001)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/supermarkets` | GET/POST | List/Create supermarkets |
| `/api/supermarkets/{id}` | GET/PUT/DELETE | CRUD operations |
| `/api/products` | GET/POST | List/Create products |
| `/api/products/{id}` | GET/PUT/DELETE | CRUD operations |
| `/api/customers` | GET/POST | List/Create customers |
| `/api/customers/new` | POST | Create anonymous customer |
| `/api/purchases` | GET/POST | List/Create purchases |
| `/api/purchases/{id}` | GET/DELETE | Get/Delete purchase |

#### Analytics Service (Port 8002)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/analytics/dashboard` | GET | Dashboard summary |
| `/api/analytics/sales/summary` | GET | Sales summary |
| `/api/analytics/sales/daily` | GET | Daily sales |
| `/api/analytics/products/top` | GET | Top products |
| `/api/analytics/customers/loyal` | GET | Loyal customers |
| `/api/analytics/supermarkets/comparison` | GET | Store comparison |

---

## 🏗️ Architecture

```
┌───────────────────────────────────────────┐
│               Docker Network              │
├───────────────────────────────────────────┤
│                                           │
│  ┌────────────────┐  ┌─────────────────┐  │
│  │ Cash Register  │  │   Analytics     │  │
│  │   Frontend     │  │   Frontend      │  │
│  │   (React)      │  │   (React)       │  │
│  │   :3001        │  │   :3002         │  │
│  └───────┬────────┘  └────────┬────────┘  │
│          │                    │           │
│          ▼                    ▼           │
│  ┌────────────────┐  ┌─────────────────┐  │
│  │ Cash Register  │  │   Analytics     │  │
│  │   Service      │  │   Service       │  │
│  │  (FastAPI)     │  │  (FastAPI)      │  │
│  │   :8001        │  │   :8002         │  │
│  └───────┬────────┘  └────────┬────────┘  │
│          │                    │           │
│          └─────────┬──────────┘           │
│                    │                      │
│          ┌─────────▼────────┐             │
│          │   PostgreSQL     │             │
│          │      :5432       │             │
│          └──────────────────┘             │
└───────────────────────────────────────────┘
```

### Project Structure

```
supermarket/
├── docker-compose.yml          # Docker orchestration
├── .env.example                # Environment template
├── README.md
│
├── data/                       # Sample data files
│   ├── products_list.csv
│   ├── purchases.csv
│   ├── supermarkets.csv
│   └── customers_sample.csv
│
├── database/                   # Database initialization
│   └── init/
│       ├── 01_schema.sql       # Table definitions
│       └── 02_seed_data.sql    # Initial data
│
├── docs/                       # Documentation
│   └── api/
│       ├── cash-register-api.md
│       └── analytics-api.md
│
├── backend/
│   ├── shared/                 # Shared code
│   │   ├── config.py           # Configuration
│   │   ├── connection.py       # Database connection
│   │   ├── database.py         # Session management
│   │   └── models.py           # SQLAlchemy models
│   │
│   ├── cash-register-service/
│   │   ├── Dockerfile
│   │   ├── pyproject.toml
│   │   ├── pytest.ini
│   │   ├── app/
│   │   │   ├── main.py         # FastAPI app
│   │   │   ├── models.py
│   │   │   ├── schemas.py      # Pydantic schemas
│   │   │   ├── api/            # API routes
│   │   │   └── services/       # Business logic
│   │   └── tests/
│   │
│   └── analytics-service/
│       ├── Dockerfile
│       ├── pyproject.toml
│       ├── pytest.ini
│       ├── app/
│       │   ├── main.py
│       │   ├── models.py
│       │   ├── schemas.py
│       │   ├── api/
│       │   └── services/
│       └── tests/
│
├── frontend-cash-register/     # Cash Register React app
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx
│       ├── components/
│       └── services/
│
└── frontend-analytics/         # Analytics React app
    ├── Dockerfile
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.jsx
        ├── components/
        └── services/
```

### Database Schema

| Table | Description |
|-------|-------------|
| `supermarkets` | Store locations (id, supermarket_id, name, location) |
| `products` | Product catalog (id, product_name, unit_price, category) |
| `customers` | Customer records (id, user_id, first_name, last_name, email) |
| `purchases` | Transaction records (id, supermarket_id, customer_id, timestamp, total_amount) |
| `purchase_items` | Items in each purchase (id, purchase_id, product_id, quantity, unit_price, subtotal) |

---

## 🧪 Testing

### Run All Tests

From the project root directory:

```bash
# Run all backend and frontend tests
./run_tests.sh
```

### Backend Tests (pytest)

From the project root directory:

```bash
# Run cash-register-service tests (252 tests)
pytest backend/cash-register-service/tests/

# Run analytics-service tests (108 tests)
pytest backend/analytics-service/tests/
```

Or from within each service directory:

```bash
cd backend/cash-register-service
pytest

cd backend/analytics-service
pytest
```

### Frontend Tests (Vitest)

```bash
# Cash Register Frontend (9 tests)
cd frontend-cash-register
npm install
npm test           # Watch mode
npm run test:run   # Single run

# Analytics Frontend (11 tests)
cd frontend-analytics
npm install
npm test
npm run test:coverage
```

---

## 📄 License

This project is licensed under the MIT License.

```
MIT License

Copyright (c) 2026 agamordechai

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
