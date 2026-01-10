/**
 * API Service Module for Analytics Frontend
 *
 * Provides centralized API client configuration and service methods for interacting with
 * the Analytics backend service.
 */

import axios from 'axios';

/**
 * API base URL - use environment variable or default for local development
 * @type {string}
 */
const ANALYTICS_API = import.meta.env.VITE_ANALYTICS_SERVICE_URL || 'http://localhost:8002';

/**
 * Axios instance for Analytics Service
 * @type {import('axios').AxiosInstance}
 */
export const analyticsApi = axios.create({
  baseURL: ANALYTICS_API,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Analytics Service - Provides business intelligence and analytics
 */
export const analyticsService = {
  getDashboard: () => analyticsApi.get('/api/analytics/dashboard'),
  getSalesSummary: (params = {}) => analyticsApi.get('/api/analytics/sales/summary', { params }),
  getDailySales: (params = {}) => analyticsApi.get('/api/analytics/sales/daily', { params }),
  getHourlySales: (params = {}) => analyticsApi.get('/api/analytics/sales/hourly', { params }),
  getWeekdaySales: (params = {}) => analyticsApi.get('/api/analytics/sales/weekday', { params }),
  getTopProducts: (params = {}) => analyticsApi.get('/api/analytics/products/top', { params }),
  getCategorySales: (params = {}) => analyticsApi.get('/api/analytics/products/categories', { params }),
  getUniqueCustomersCount: (params = {}) => analyticsApi.get('/api/analytics/customers/unique-count', { params }),
  getLoyalCustomers: (params = {}) => analyticsApi.get('/api/analytics/customers/loyal', { params }),
  getTopCustomers: (params = {}) => analyticsApi.get('/api/analytics/customers/top', { params }),
  getSupermarketComparison: (params = {}) => analyticsApi.get('/api/analytics/supermarkets/comparison', { params }),
  getBasketMetrics: (params = {}) => analyticsApi.get('/api/analytics/basket/metrics', { params }),
};

/**
 * Health Check Service
 */
export const healthService = {
  check: () => analyticsApi.get('/health'),
  checkDb: () => analyticsApi.get('/health/db'),
};

