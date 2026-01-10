# Supermarket Cash Register System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![React 18+](https://img.shields.io/badge/react-18+-61dafb.svg)](https://reactjs.org/)
[![PostgreSQL](https://img.shields.io/badge/postgresql-15-336791.svg)](https://www.postgresql.org/)

## Overview

iCash is a company that manufactures cash registers for supermarkets. This project is an interactive Docker-based microservices system with a user interface designed for a retail chain.

## 🚀 Quick Start

### Prerequisites

- **Docker** 20.10+ and **Docker Compose** 2.0+
- **Git**

### One-Command Setup

```bash
# Clone and start the entire system
git clone <repository-url>
cd supermarket

# Copy environment configuration
cp .env.example .env

docker compose up -d
```

### Environment Configuration

The project uses a `.env` file for configuration. Copy the example file before starting:

```bash
cp .env.example .env
```

The `.env` file contains:
- **Database settings**: PostgreSQL connection parameters
- **Service URLs**: Internal communication endpoints
- **Development settings**: Debug mode, logging level
- **Connection pool**: Database pool configuration

> **Note**: The default values in `.env.example` work out of the box for Docker development.

### Access the Application

| Service | URL |
|---------|-----|
| **Cash Register Frontend** | http://localhost:3001 |
| **Analytics Frontend** | http://localhost:3002 |
| **Cash Register API** | http://localhost:8001 |
| **Cash Register Docs** | http://localhost:8001/docs |
| **Analytics API** | http://localhost:8002 |
| **Analytics Docs** | http://localhost:8002/docs |
| **PostgreSQL** | localhost:5432 |

## 📋 System Specifications

### Retail Chain
- **Branches**: 3 supermarket locations
- **Product Catalog**: 30 products across 10 categories
- **Purchase Limit**: One unit of each product per transaction

### Data Files
Located in the `data/` directory:
- `products_list.csv` - Product catalog with prices and categories
- `purchases.csv` - Historical purchase records (2000+ entries)
- `supermarkets.csv` - Store locations and information
- `customers_sample.csv` - Sample customer data

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Docker Network                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌────────────────┐  ┌─────────────────┐                                   │
│  │ Cash Register  │  │   Analytics     │                                   │
│  │   Frontend     │  │   Frontend      │                                   │
│  │   (React)      │  │   (React)       │                                   │
│  │   :3001        │  │   :3002         │                                   │
│  └───────┬────────┘  └────────┬────────┘                                   │
│          │                    │                                            │
│          │                    │                                            │
│          ▼                    ▼                                            │
│  ┌────────────────┐  ┌─────────────────┐                                   │
│  │ Cash Register  │  │   Analytics     │                                   │
│  │   Service      │  │   Service       │                                   │
│  │   :8001        │  │   :8002         │                                   │
│  └───────┬────────┘  └────────┬────────┘                                   │
│          │                    │                                            │
│          └─────────┬──────────┘                                            │
│                    │                                                       │
│          ┌─────────▼────────┐                                              │
│          │   PostgreSQL     │                                              │
│          │      :5432       │                                              │
│          └──────────────────┘                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 💻 Features

### Application A: Cash Register Simulator
- Select supermarket branch
- Browse product catalog with prices
- Add products to shopping cart
- Support for new and returning customers
- Calculate totals automatically
- Generate receipts

### Application B: Analytics Dashboard
- **Overview**: Daily/weekly/monthly revenue and transactions
- **Top Products**: Best-selling products ranking
- **Customers**: Unique shoppers and loyal customer analysis
- **Stores**: Multi-location performance comparison
- **Basket Metrics**: Average basket size and value

## 🛠️ Development Setup

### Backend Development

```bash
# Create virtual environment
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
# Or using uv:
uv pip install -e ".[dev]"

# Run services locally
cd cash-register-service
uvicorn app.main:app --reload --port 8001

# In another terminal
cd analytics-service
uvicorn app.main:app --reload --port 8002
```

### Frontend Development

```bash
cd frontend
npm install
npm run dev
```

### Database Setup

```bash
# Start PostgreSQL only
docker compose up -d db

# Connect to database
psql postgresql://supermarket_user:supermarket_pass@localhost:5432/supermarket_db
```

## 🧪 Testing

### Backend Tests (pytest)

```bash
# Run all tests for cash-register-service
cd backend/cash-register-service
pip install -e ".[dev]"
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_products.py -v

# Run tests for analytics-service
cd backend/analytics-service
pytest
```

### Frontend Tests (Vitest)

```bash
cd frontend
npm install
npm test           # Watch mode
npm run test:run   # Single run
npm run test:coverage  # With coverage
```

### Test Coverage Goals
- Backend: 80%+ coverage
- Frontend: 70%+ coverage

## 📚 API Documentation

### Cash Register Service (Port 8001)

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

### Analytics Service (Port 8002)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/analytics/dashboard` | GET | Dashboard summary |
| `/api/analytics/sales/summary` | GET | Sales summary |
| `/api/analytics/sales/daily` | GET | Daily sales |
| `/api/analytics/products/top` | GET | Top products |
| `/api/analytics/customers/loyal` | GET | Loyal customers |
| `/api/analytics/supermarkets/comparison` | GET | Store comparison |

See full documentation:
- [Cash Register API Docs](docs/api/cash-register-api.md)
- [Analytics API Docs](docs/api/analytics-api.md)

## 🐳 Docker Commands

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

## 📁 Project Structure

```
supermarket/
├── docker-compose.yml          # Docker orchestration
├── .env                        # Environment variables
├── README.md                   # This file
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
│   │   │   ├── models.py       # Model imports
│   │   │   ├── schemas.py      # Pydantic schemas
│   │   │   └── api/            # API routes
│   │   └── tests/              # Pytest tests
│   │
│   └── analytics-service/
│       ├── Dockerfile
│       ├── pyproject.toml
│       ├── pytest.ini
│       ├── app/
│       │   ├── main.py
│       │   ├── models.py
│       │   ├── schemas.py
│       │   └── api/
│       └── tests/
│
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── vite.config.js
    ├── nginx.conf
    └── src/
        ├── App.jsx
        ├── main.jsx
        ├── components/
        │   ├── CashRegister/
        │   └── Analytics/
        ├── services/
        │   └── api.js
        └── test/
            ├── setup.js
            └── mocks.js
```

## ⚙️ Environment Variables

Create a `.env` file in the project root:

```env
# Database
POSTGRES_USER=supermarket_user
POSTGRES_PASSWORD=supermarket_pass
POSTGRES_DB=supermarket_db
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Database URL
DATABASE_URL=postgresql://supermarket_user:supermarket_pass@db:5432/supermarket_db

# Service URLs
CASH_REGISTER_SERVICE_URL=http://cash-register-service:8001
ANALYTICS_SERVICE_URL=http://analytics-service:8002
FRONTEND_URL=http://localhost:3000

# Logging
LOG_LEVEL=INFO
DEBUG=false
```

## 🔧 Troubleshooting

### Database Connection Issues
```bash
# Check if database is running
docker compose ps db

# View database logs
docker compose logs db

# Reset database
docker compose down -v
docker compose up -d
```

### Service Not Starting
```bash
# Check service logs
docker compose logs cash-register-service
docker compose logs analytics-service

# Rebuild service
docker compose build cash-register-service
docker compose up -d cash-register-service
```

### Frontend Build Issues
```bash
# Clear npm cache and rebuild
cd frontend
rm -rf node_modules
npm install
npm run build
```


## Architecture

```
┌─────────────────────────────────────────────────┐
│              Frontend (React)                    │
│              Port: 3000                          │
└───────────┬─────────────────────┬───────────────┘
            │                     │
    ┌───────▼────────┐    ┌──────▼────────┐
    │ Cash Register  │    │   Analytics   │
    │   Service      │    │    Service    │
    │  (FastAPI)     │    │   (FastAPI)   │
    │  Port: 8001    │    │  Port: 8002   │
    └───────┬────────┘    └──────┬────────┘
            │                     │
            └──────────┬──────────┘
                       │
                ┌──────▼──────┐
                │  PostgreSQL │
                │  Port: 5432 │
                └─────────────┘
```

## Getting Started

### Prerequisites
- Docker and Docker Compose installed
- [uv](https://github.com/astral-sh/uv) installed (for local development)
- Node.js 18+ and npm (for local frontend development)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/agamordechai/supermarket.git
cd supermarket
```

2. **Start all services with Docker Compose**
```bash
docker-compose up --build
```

3. **Access the application**
- Frontend: http://localhost:3000
- Cash Register API: http://localhost:8001/docs
- Analytics API: http://localhost:8002/docs

### Local Development

#### Backend Services

**Cash Register Service:**
```bash
cd backend/cash-register-service
uv sync
uv run uvicorn app.main:app --reload --port 8001
```

**Analytics Service:**
```bash
cd backend/analytics-service
uv sync
uv run uvicorn app.main:app --reload --port 8002
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Database Schema

### Tables

#### `supermarkets`
```sql
- id:  INTEGER (Primary Key)
- name: VARCHAR(255)
- location: VARCHAR(255)
- created_at: TIMESTAMP
```

#### `products`
```sql
- id: INTEGER (Primary Key)
- name: VARCHAR(255)
- price: DECIMAL(10, 2)
- description: TEXT
- created_at: TIMESTAMP
```

#### `customers`
```sql
- id: UUID (Primary Key)
- is_returning: BOOLEAN
- first_purchase_date:  TIMESTAMP
- last_purchase_date: TIMESTAMP
```

#### `purchases`
```sql
- id: INTEGER (Primary Key)
- supermarket_id: INTEGER (Foreign Key)
- customer_id: UUID (Foreign Key)
- timestamp: TIMESTAMP
- total_amount: DECIMAL(10, 2)
- created_at: TIMESTAMP
```

#### `purchase_items`
```sql
- id: INTEGER (Primary Key)
- purchase_id: INTEGER (Foreign Key)
- product_id: INTEGER (Foreign Key)
- quantity: INTEGER
- unit_price: DECIMAL(10, 2)
```

## API Endpoints

### Cash Register Service (Port 8001)

#### `GET /api/supermarkets`
Get list of all supermarket branches

#### `GET /api/products`
Get list of all available products

#### `GET /api/customers`
Get list of returning customers

#### `POST /api/purchases`
Create a new purchase
```json
{
  "supermarket_id": 1,
  "customer_id": "uuid-or-null-for-new",
  "items": [
    {"product_id": 1, "quantity": 1},
    {"product_id": 3, "quantity": 1}
  ]
}
```

### Analytics Service (Port 8002)

#### `GET /api/analytics/unique-shoppers`
Get count of unique online shoppers
```json
{
  "count": 150
}
```

#### `GET /api/analytics/loyal-customers`
Get list of loyal customers (3+ purchases)
```json
{
  "customers": [
    {
      "customer_id": "uuid",
      "purchase_count": 5,
      "total_spent": 450.00
    }
  ]
}
```

#### `GET /api/analytics/top-products`
Get top 3 best-selling products
```json
{
  "products": [
    {
      "product_id":  1,
      "name": "Product Name",
      "sales_count":  120
    }
  ]
}
```

## Environment Variables

Create a `.env` file in the root directory:

```env
# Database
POSTGRES_USER=supermarket_user
POSTGRES_PASSWORD=supermarket_pass
POSTGRES_DB=supermarket_db
DATABASE_URL=postgresql://supermarket_user:supermarket_pass@db:5432/supermarket_db

# Services
CASH_REGISTER_SERVICE_URL=http://cash-register-service:8001
ANALYTICS_SERVICE_URL=http://analytics-service:8002
FRONTEND_URL=http://localhost:3000
```

## Docker Services

### docker-compose.yml Overview

- **db**: PostgreSQL database
- **cash-register-service**: FastAPI service for cash register operations
- **analytics-service**: FastAPI service for analytics and reporting
- **frontend**: React application served via Nginx

## Sample pyproject.toml

```toml
[project]
name = "cash-register-service"
version = "1.0.0"
description = "Cash register microservice for supermarket system"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "sqlalchemy>=2.0.0",
    "psycopg2-binary>=2.9.9",
    "pydantic>=2.5.0",
    "pydantic-settings>=2.1.0",
    "alembic>=1.13.0",
    "python-dotenv>=1.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "pytest-asyncio>=0.21.0",
    "httpx>=0.25.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

## Testing

```bash
# Backend tests
cd backend/cash-register-service
uv run pytest

cd backend/analytics-service
uv run pytest

# Frontend tests
cd frontend
npm test
```

## Data Loading

Initial data from CSV files is automatically loaded on first startup:

```bash
# Manual data loading (if needed)
docker-compose exec cash-register-service python -m app.load_data
```

## Future Enhancements

- [ ] Multi-location inventory management
- [ ] Real-time sales reporting with WebSockets
- [ ] Customer loyalty program integration
- [ ] Payment processing integration
- [ ] Mobile application support
- [ ] Advanced analytics and reporting
- [ ] Inventory tracking and alerts
- [ ] Employee management system

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see below for details: 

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
