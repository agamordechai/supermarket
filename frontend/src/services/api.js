/**
 * API Service Module
 *
 * Provides centralized API client configuration and service methods for interacting with
 * the supermarket backend services (Cash Register and Analytics).
 *
 * Features:
 * - Separate axios instances for each backend service
 * - Environment-based configuration
 * - Comprehensive CRUD operations for all resources
 * - Analytics and reporting endpoints
 * - Health check utilities
 *
 * Configuration:
 * - VITE_CASH_REGISTER_SERVICE_URL: Cash Register API base URL (default: http://localhost:8001)
 * - VITE_ANALYTICS_SERVICE_URL: Analytics API base URL (default: http://localhost:8002)
 *
 * @example
 * import { supermarketService, analyticsService } from './services/api';
 *
 * // Fetch all supermarkets
 * const response = await supermarketService.getAll();
 * const supermarkets = response.data.items;
 *
 * // Get dashboard metrics
 * const dashboard = await analyticsService.getDashboard();
 */

import axios from 'axios';

/**
 * API base URLs - use environment variables or defaults for local development
 * @type {string}
 */
const CASH_REGISTER_API = import.meta.env.VITE_CASH_REGISTER_SERVICE_URL || 'http://localhost:8001';
const ANALYTICS_API = import.meta.env.VITE_ANALYTICS_SERVICE_URL || 'http://localhost:8002';

/**
 * Axios instance for Cash Register Service
 * Configured with JSON content type and base URL from environment
 * @type {import('axios').AxiosInstance}
 */
export const cashRegisterApi = axios.create({
  baseURL: CASH_REGISTER_API,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Axios instance for Analytics Service
 * Configured with JSON content type and base URL from environment
 * @type {import('axios').AxiosInstance}
 */
export const analyticsApi = axios.create({
  baseURL: ANALYTICS_API,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Supermarket Service - Manages supermarket locations
 *
 * Provides CRUD operations for supermarket locations including creation, retrieval,
 * updates, and deletion.
 *
 * @namespace supermarketService
 * @example
 * // Get all supermarkets with pagination
 * const response = await supermarketService.getAll({ skip: 0, limit: 100 });
 *
 * // Get specific supermarket
 * const supermarket = await supermarketService.getById(1);
 *
 * // Get by external code
 * const supermarket = await supermarketService.getByCode('SMKT001');
 *
 * // Create new supermarket
 * const newStore = await supermarketService.create({
 *   supermarket_id: 'SMKT010',
 *   name: 'Downtown Store',
 *   location: '123 Main St'
 * });
 */
export const supermarketService = {
  /**
   * Get all supermarkets with pagination
   * @param {Object} params - Query parameters (skip, limit)
   * @returns {Promise<AxiosResponse>} List of supermarkets with pagination info
   */
  getAll: (params = {}) => cashRegisterApi.get('/api/supermarkets', { params }),

  /**
   * Get supermarket by internal ID
   * @param {number} id - Supermarket internal ID
   * @returns {Promise<AxiosResponse>} Supermarket object
   */
  getById: (id) => cashRegisterApi.get(`/api/supermarkets/${id}`),

  /**
   * Get supermarket by external code
   * @param {string} code - External supermarket code (e.g., 'SMKT001')
   * @returns {Promise<AxiosResponse>} Supermarket object
   */
  getByCode: (code) => cashRegisterApi.get(`/api/supermarkets/by-code/${code}`),

  /**
   * Create new supermarket
   * @param {Object} data - Supermarket data (supermarket_id, name, location)
   * @returns {Promise<AxiosResponse>} Created supermarket object
   */
  create: (data) => cashRegisterApi.post('/api/supermarkets', data),

  /**
   * Update supermarket
   * @param {number} id - Supermarket ID
   * @param {Object} data - Fields to update
   * @returns {Promise<AxiosResponse>} Updated supermarket object
   */
  update: (id, data) => cashRegisterApi.put(`/api/supermarkets/${id}`, data),

  /**
   * Delete supermarket
   * @param {number} id - Supermarket ID
   * @returns {Promise<AxiosResponse>} Success response (204 No Content)
   */
  delete: (id) => cashRegisterApi.delete(`/api/supermarkets/${id}`),
};

/**
 * Product Service - Manages product catalog
 *
 * Provides CRUD operations and product search functionality. Product names are
 * automatically normalized (lowercase, trimmed) for consistency.
 *
 * @namespace productService
 * @example
 * // Get all products with filtering
 * const response = await productService.getAll({
 *   skip: 0,
 *   limit: 100,
 *   category: 'Dairy',
 *   search: 'milk'
 * });
 *
 * // Get product by ID
 * const product = await productService.getById(42);
 *
 * // Get product by name
 * const product = await productService.getByName('Fresh Bread');
 *
 * // Get all categories
 * const categories = await productService.getCategories();
 *
 * // Create new product
 * const newProduct = await productService.create({
 *   product_name: 'Fresh Milk',
 *   unit_price: 3.99,
 *   category: 'Dairy'
 * });
 */
export const productService = {
  /**
   * Get all products with pagination and filtering
   * @param {Object} params - Query parameters (skip, limit, category, search)
   * @returns {Promise<AxiosResponse>} List of products with pagination info
   */
  getAll: (params = {}) => cashRegisterApi.get('/api/products', { params }),

  /**
   * Get product by internal ID
   * @param {number} id - Product internal ID
   * @returns {Promise<AxiosResponse>} Product object
   */
  getById: (id) => cashRegisterApi.get(`/api/products/${id}`),

  /**
   * Get product by name (case-insensitive, auto-trimmed)
   * @param {string} name - Product name
   * @returns {Promise<AxiosResponse>} Product object
   */
  getByName: (name) => cashRegisterApi.get(`/api/products/by-name/${name}`),

  /**
   * Get all unique product categories
   * @returns {Promise<AxiosResponse>} Array of category names
   */
  getCategories: () => cashRegisterApi.get('/api/products/categories/list'),

  /**
   * Create new product
   * @param {Object} data - Product data (product_name, unit_price, description, category)
   * @returns {Promise<AxiosResponse>} Created product object
   */
  create: (data) => cashRegisterApi.post('/api/products', data),

  /**
   * Update product
   * @param {number} id - Product ID
   * @param {Object} data - Fields to update
   * @returns {Promise<AxiosResponse>} Updated product object
   */
  update: (id, data) => cashRegisterApi.put(`/api/products/${id}`, data),

  /**
   * Delete product
   * @param {number} id - Product ID
   * @returns {Promise<AxiosResponse>} Success response (204 No Content)
   */
  delete: (id) => cashRegisterApi.delete(`/api/products/${id}`),
};

/**
 * Customer Service - Manages customer information
 *
 * Provides CRUD operations for customers with support for UUID-based identification
 * and anonymous customer creation for one-off purchases.
 *
 * @namespace customerService
 * @example
 * // Get all customers with search
 * const response = await customerService.getAll({
 *   skip: 0,
 *   limit: 100,
 *   search: 'john'
 * });
 *
 * // Get customer by internal ID
 * const customer = await customerService.getById(5);
 *
 * // Get customer by UUID
 * const customer = await customerService.getByUuid('123e4567-e89b-12d3-a456-426614174000');
 *
 * // Create new customer with details
 * const newCustomer = await customerService.create({
 *   first_name: 'John',
 *   last_name: 'Doe',
 *   email: 'john@example.com',
 *   phone: '555-1234'
 * });
 *
 * // Create anonymous customer
 * const anonCustomer = await customerService.createNew();
 */
export const customerService = {
  /**
   * Get all customers with pagination and search
   * @param {Object} params - Query parameters (skip, limit, search)
   * @returns {Promise<AxiosResponse>} List of customers with pagination info
   */
  getAll: (params = {}) => cashRegisterApi.get('/api/customers', { params }),

  /**
   * Get customer by internal ID
   * @param {number} id - Customer internal ID
   * @returns {Promise<AxiosResponse>} Customer object
   */
  getById: (id) => cashRegisterApi.get(`/api/customers/${id}`),

  /**
   * Get customer by UUID
   * @param {string} uuid - Customer UUID (format: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx)
   * @returns {Promise<AxiosResponse>} Customer object
   */
  getByUuid: (uuid) => cashRegisterApi.get(`/api/customers/by-uuid/${uuid}`),

  /**
   * Create new customer with details
   * @param {Object} data - Customer data (first_name, last_name, email, phone)
   * @returns {Promise<AxiosResponse>} Created customer object with auto-generated UUID
   */
  create: (data) => cashRegisterApi.post('/api/customers', data),

  /**
   * Create anonymous customer with auto-generated UUID
   * Useful for one-off purchases without customer information
   * @returns {Promise<AxiosResponse>} Created anonymous customer object
   */
  createNew: () => cashRegisterApi.post('/api/customers/new'),

  /**
   * Update customer
   * @param {number} id - Customer ID
   * @param {Object} data - Fields to update
   * @returns {Promise<AxiosResponse>} Updated customer object
   */
  update: (id, data) => cashRegisterApi.put(`/api/customers/${id}`, data),

  /**
   * Delete customer
   * @param {number} id - Customer ID
   * @returns {Promise<AxiosResponse>} Success response (204 No Content)
   */
  delete: (id) => cashRegisterApi.delete(`/api/customers/${id}`),
};

/**
 * Purchase Service - Manages purchase transactions
 *
 * Provides purchase transaction management including creation, retrieval, deletion,
 * and purchase history tracking.
 *
 * @namespace purchaseService
 * @example
 * // Get all purchases with filtering
 * const response = await purchaseService.getAll({
 *   skip: 0,
 *   limit: 100,
 *   supermarket_id: 1,
 *   customer_id: 5,
 *   start_date: '2024-01-01T00:00:00',
 *   end_date: '2024-01-31T23:59:59'
 * });
 *
 * // Get specific purchase with items
 * const purchase = await purchaseService.getById(100);
 *
 * // Create new purchase transaction
 * const newPurchase = await purchaseService.create({
 *   supermarket_id: 1,
 *   customer_id: 5,
 *   items: [
 *     { product_id: 42, quantity: 2 },
 *     { product_id: 10, quantity: 1 }
 *   ]
 * });
 *
 * // Get customer purchase history
 * const history = await purchaseService.getCustomerHistory(5, { limit: 20 });
 *
 * // Get supermarket transactions
 * const transactions = await purchaseService.getSupermarketTransactions(1, {
 *   start_date: '2024-01-01T00:00:00',
 *   end_date: '2024-01-31T23:59:59'
 * });
 */
export const purchaseService = {
  /**
   * Get all purchases with filtering
   * @param {Object} params - Query parameters (skip, limit, supermarket_id, customer_id, start_date, end_date)
   * @returns {Promise<AxiosResponse>} List of purchases with pagination info
   */
  getAll: (params = {}) => cashRegisterApi.get('/api/purchases', { params }),

  /**
   * Get purchase by ID with all items
   * @param {number} id - Purchase ID
   * @returns {Promise<AxiosResponse>} Purchase object with items array
   */
  getById: (id) => cashRegisterApi.get(`/api/purchases/${id}`),

  /**
   * Create new purchase transaction
   * Validates supermarket and customer, calculates prices from catalog
   * @param {Object} data - Purchase data (supermarket_id, customer_id, items array)
   * @returns {Promise<AxiosResponse>} Created purchase object with items and total
   */
  create: (data) => cashRegisterApi.post('/api/purchases', data),

  /**
   * Delete purchase (void transaction)
   * @param {number} id - Purchase ID
   * @returns {Promise<AxiosResponse>} Success response (204 No Content)
   */
  delete: (id) => cashRegisterApi.delete(`/api/purchases/${id}`),

  /**
   * Get purchase history for specific customer
   * @param {number} customerId - Customer ID
   * @param {Object} params - Query parameters (skip, limit)
   * @returns {Promise<AxiosResponse>} List of customer's purchases
   */
  getCustomerHistory: (customerId, params = {}) =>
    cashRegisterApi.get(`/api/purchases/customer/${customerId}/history`, { params }),

  /**
   * Get all transactions for specific supermarket
   * @param {number} supermarketId - Supermarket ID
   * @param {Object} params - Query parameters (skip, limit, start_date, end_date)
   * @returns {Promise<AxiosResponse>} List of supermarket transactions
   */
  getSupermarketTransactions: (supermarketId, params = {}) =>
    cashRegisterApi.get(`/api/purchases/supermarket/${supermarketId}/transactions`, { params }),
};

/**
 * Analytics Service - Provides business intelligence and analytics
 *
 * Comprehensive analytics endpoints for dashboard metrics, sales analysis, product
 * performance, customer insights, and shopping behavior metrics.
 *
 * @namespace analyticsService
 * @example
 * // Get dashboard KPI summary
 * const dashboard = await analyticsService.getDashboard();
 *
 * // Get sales summary for period
 * const sales = await analyticsService.getSalesSummary({
 *   start_date: '2024-01-01T00:00:00',
 *   end_date: '2024-01-31T23:59:59'
 * });
 *
 * // Get top selling products
 * const topProducts = await analyticsService.getTopProducts({ limit: 10 });
 *
 * // Get loyal customers
 * const loyalCustomers = await analyticsService.getLoyalCustomers({
 *   min_purchases: 5,
 *   limit: 20
 * });
 *
 * // Get supermarket performance comparison
 * const comparison = await analyticsService.getSupermarketComparison();
 *
 * // Get shopping basket metrics
 * const basketMetrics = await analyticsService.getBasketMetrics();
 */
export const analyticsService = {
  /**
   * Get dashboard KPI summary
   * Includes today/week/month metrics with period-over-period comparisons
   * @returns {Promise<AxiosResponse>} Dashboard metrics object
   */
  getDashboard: () => analyticsApi.get('/api/analytics/dashboard'),

  /**
   * Get sales summary for specified period
   * @param {Object} params - Query parameters (start_date, end_date, supermarket_id)
   * @returns {Promise<AxiosResponse>} Sales summary with totals and averages
   */
  getSalesSummary: (params = {}) => analyticsApi.get('/api/analytics/sales/summary', { params }),

  /**
   * Get daily sales data as time series
   * @param {Object} params - Query parameters (start_date, end_date, supermarket_id)
   * @returns {Promise<AxiosResponse>} Array of daily sales with revenue and counts
   */
  getDailySales: (params = {}) => analyticsApi.get('/api/analytics/sales/daily', { params }),

  /**
   * Get hourly sales distribution for specific day
   * @param {Object} params - Query parameters (target_date, supermarket_id)
   * @returns {Promise<AxiosResponse>} Hourly sales (0-23) with peak hours identified
   */
  getHourlySales: (params = {}) => analyticsApi.get('/api/analytics/sales/hourly', { params }),

  /**
   * Get sales by day of week to identify patterns
   * @param {Object} params - Query parameters (start_date, end_date)
   * @returns {Promise<AxiosResponse>} Weekday sales with busiest/quietest days
   */
  getWeekdaySales: (params = {}) => analyticsApi.get('/api/analytics/sales/weekday', { params }),

  /**
   * Get top selling products by quantity
   * @param {Object} params - Query parameters (limit, start_date, end_date, supermarket_id)
   * @returns {Promise<AxiosResponse>} Ranked list of products with sales metrics
   */
  getTopProducts: (params = {}) => analyticsApi.get('/api/analytics/products/top', { params }),

  /**
   * Get sales performance by product category
   * @param {Object} params - Query parameters (start_date, end_date)
   * @returns {Promise<AxiosResponse>} Category breakdown with revenue and item counts
   */
  getCategorySales: (params = {}) => analyticsApi.get('/api/analytics/products/categories', { params }),

  /**
   * Get count of unique customers
   * @param {Object} params - Query parameters (start_date, end_date)
   * @returns {Promise<AxiosResponse>} Unique customer count with period info
   */
  getUniqueCustomersCount: (params = {}) => analyticsApi.get('/api/analytics/customers/unique-count', { params }),

  /**
   * Get loyal customers (repeat purchasers)
   * @param {Object} params - Query parameters (min_purchases, limit)
   * @returns {Promise<AxiosResponse>} List of customers with repeat purchases
   */
  getLoyalCustomers: (params = {}) => analyticsApi.get('/api/analytics/customers/loyal', { params }),

  /**
   * Get top customers by spending or frequency
   * @param {Object} params - Query parameters (limit, by: 'spent'|'purchases', start_date, end_date)
   * @returns {Promise<AxiosResponse>} Ranked list of top customers
   */
  getTopCustomers: (params = {}) => analyticsApi.get('/api/analytics/customers/top', { params }),

  /**
   * Compare performance across all supermarkets
   * @param {Object} params - Query parameters (start_date, end_date)
   * @returns {Promise<AxiosResponse>} Multi-location performance comparison
   */
  getSupermarketComparison: (params = {}) => analyticsApi.get('/api/analytics/supermarkets/comparison', { params }),

  /**
   * Get shopping basket metrics
   * Includes average basket size, value, and distribution stats
   * @param {Object} params - Query parameters (start_date, end_date)
   * @returns {Promise<AxiosResponse>} Basket statistics (mean, median, min, max)
   */
  getBasketMetrics: (params = {}) => analyticsApi.get('/api/analytics/basket/metrics', { params }),
};

/**
 * Health Check Service - Service availability monitoring
 *
 * Provides endpoints to check the health and database connectivity of backend services.
 * Useful for monitoring service availability before making API calls.
 *
 * @namespace healthService
 * @example
 * // Check if cash register service is running
 * try {
 *   await healthService.checkCashRegister();
 *   console.log('Cash Register service is running');
 * } catch (error) {
 *   console.log('Cash Register service is down');
 * }
 *
 * // Check database connectivity
 * const dbHealth = await healthService.checkCashRegisterDb();
 */
export const healthService = {
  /**
   * Check Cash Register service availability
   * @returns {Promise<AxiosResponse>} Service status
   */
  checkCashRegister: () => cashRegisterApi.get('/health'),

  /**
   * Check Cash Register database connectivity
   * @returns {Promise<AxiosResponse>} Database status
   */
  checkCashRegisterDb: () => cashRegisterApi.get('/health/db'),

  /**
   * Check Analytics service availability
   * @returns {Promise<AxiosResponse>} Service status
   */
  checkAnalytics: () => analyticsApi.get('/health'),

  /**
   * Check Analytics database connectivity
   * @returns {Promise<AxiosResponse>} Database status
   */
  checkAnalyticsDb: () => analyticsApi.get('/health/db'),
};

// ============================================
// Legacy Exports for Backward Compatibility
// ============================================

/**
 * Legacy export: Get all supermarkets
 * @deprecated Use supermarketService.getAll() instead
 * @returns {Promise<AxiosResponse>} List of supermarkets
 */
export const getSupermarkets = () => supermarketService.getAll();

/**
 * Legacy export: Get all products
 * @deprecated Use productService.getAll() instead
 * @returns {Promise<AxiosResponse>} List of products
 */
export const getProducts = () => productService.getAll();

/**
 * Legacy export: Get all customers
 * @deprecated Use customerService.getAll() instead
 * @returns {Promise<AxiosResponse>} List of customers
 */
export const getCustomers = () => customerService.getAll();

/**
 * Legacy export: Create purchase
 * @deprecated Use purchaseService.create() instead
 * @param {Object} data - Purchase data
 * @returns {Promise<AxiosResponse>} Created purchase
 */
export const createPurchase = (data) => purchaseService.create(data);

/**
 * Legacy export: Get unique shoppers
 * @deprecated Use analyticsService.getUniqueCustomersCount() instead
 * @returns {Promise<AxiosResponse>} Unique customer count
 */
export const getUniqueShoppers = () => analyticsService.getUniqueCustomersCount();

/**
 * Legacy export: Get loyal customers
 * @deprecated Use analyticsService.getLoyalCustomers() instead
 * @returns {Promise<AxiosResponse>} Loyal customers
 */
export const getLoyalCustomers = () => analyticsService.getLoyalCustomers();

/**
 * Legacy export: Get top products
 * @deprecated Use analyticsService.getTopProducts() instead
 * @returns {Promise<AxiosResponse>} Top products
 */
export const getTopProducts = () => analyticsService.getTopProducts();


