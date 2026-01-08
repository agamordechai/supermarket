# Build stage
FROM node:18-alpine AS build

WORKDIR /app

# Build arguments for API URLs
ARG VITE_CASH_REGISTER_SERVICE_URL=http://localhost:8001
ARG VITE_ANALYTICS_SERVICE_URL=http://localhost:8002

# Set environment variables for build
ENV VITE_CASH_REGISTER_SERVICE_URL=$VITE_CASH_REGISTER_SERVICE_URL
ENV VITE_ANALYTICS_SERVICE_URL=$VITE_ANALYTICS_SERVICE_URL

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy source files
COPY . .

# Build the application
RUN npm run build

# Production stage
FROM nginx:alpine

# Copy built assets from build stage
COPY --from=build /app/dist /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]

