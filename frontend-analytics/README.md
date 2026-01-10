# Analytics Frontend

Business Intelligence Dashboard for the iCash Supermarket Management System.

## Features

- KPI dashboard with real-time metrics
- Top products analysis
- Customer insights and loyalty tracking
- Multi-store performance comparison
- Shopping basket metrics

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

- `VITE_ANALYTICS_SERVICE_URL`: Analytics API base URL (default: http://localhost:8002)

## Docker

```bash
# Build image
docker build -t analytics-frontend .

# Run container
docker run -p 3002:80 analytics-frontend
```

