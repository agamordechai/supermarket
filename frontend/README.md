# Supermarket Frontend

React-based frontend for the iCash Supermarket System.

## Features

### Cash Register
- Select supermarket branch
- Browse and add products to cart
- Support for new and returning customers
- Quantity management
- Real-time total calculation
- Receipt generation

### Analytics Dashboard
- **Overview Tab**: Key metrics (revenue, transactions, customers)
- **Top Products Tab**: Best-selling products with rankings
- **Customers Tab**: Unique shoppers count and loyal customers (3+ purchases)
- **Stores Tab**: Supermarket performance comparison

## Tech Stack

- **React 18** - UI Framework
- **Vite** - Build Tool
- **React Router** - Client-side routing
- **Axios** - HTTP client
- **CSS** - Custom styling (no CSS frameworks)

## Project Structure

```
src/
├── components/
│   ├── CashRegister/
│   │   ├── CashRegister.jsx    # Main cash register component
│   │   ├── CashRegister.css    # Cash register styles
│   │   └── index.jsx           # Export
│   └── Analytics/
│       ├── Analytics.jsx       # Main analytics dashboard
│       ├── Analytics.css       # Analytics styles
│       └── index.jsx           # Export
├── services/
│   └── api.js                  # API service layer
├── App.jsx                     # Main app component
├── App.css                     # App-level styles
├── main.jsx                    # React entry point
└── index.css                   # Global styles
```

## Development

### Prerequisites
- Node.js 18+
- npm

### Local Development

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

The app will be available at http://localhost:3000

### Environment Variables

Create a `.env` file:

```env
VITE_CASH_REGISTER_SERVICE_URL=http://localhost:8001
VITE_ANALYTICS_SERVICE_URL=http://localhost:8002
```

### Build for Production

```bash
npm run build
```

### Docker

```bash
# Build the image
docker build -t supermarket-frontend .

# Run the container
docker run -p 3000:80 supermarket-frontend
```

## API Endpoints Used

### Cash Register Service (Port 8001)
- `GET /api/supermarkets` - List supermarkets
- `GET /api/products` - List products
- `GET /api/customers` - List customers
- `POST /api/customers/new` - Create new customer
- `POST /api/purchases` - Create purchase

### Analytics Service (Port 8002)
- `GET /api/analytics/dashboard` - Dashboard summary
- `GET /api/analytics/products/top` - Top products
- `GET /api/analytics/customers/unique-count` - Unique customer count
- `GET /api/analytics/customers/loyal` - Loyal customers
- `GET /api/analytics/supermarkets/comparison` - Store comparison
- `GET /api/analytics/basket/metrics` - Basket metrics

## License

MIT

