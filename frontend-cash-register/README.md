# Cash Register Frontend

Point of Sale (POS) interface for the iCash Supermarket Management System.

## Features

- Product catalog with grid view and click-to-add functionality
- Shopping cart with item management
- Customer selection (existing or new customer)
- Store/supermarket selection
- Real-time total calculation
- Receipt display after successful checkout

## Development

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Run tests
npm test

# Build for production
npm run build
```

## Environment Variables

- `VITE_CASH_REGISTER_SERVICE_URL`: Cash Register API base URL (default: http://localhost:8001)

## Docker

```bash
# Build image
docker build -t cash-register-frontend .

# Run container
docker run -p 3001:80 cash-register-frontend
```

