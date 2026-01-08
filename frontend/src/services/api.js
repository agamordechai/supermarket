import axios from 'axios';

// API base URLs - use environment variables or defaults for local development
const CASH_REGISTER_API = import.meta.env.VITE_CASH_REGISTER_SERVICE_URL || 'http://localhost:8001';
const ANALYTICS_API = import.meta.env.VITE_ANALYTICS_SERVICE_URL || 'http://localhost:8002';

// Create axios instances
export const cashRegisterApi = axios.create({
  baseURL: CASH_REGISTER_API,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const analyticsApi = axios.create({
  baseURL: ANALYTICS_API,
  headers: {
    'Content-Type': 'application/json',
  },
});

// ============================================
// Cash Register Service - Supermarkets
// ============================================
export const supermarketService = {
  getAll: (params = {}) => cashRegisterApi.get('/api/supermarkets', { params }),
  getById: (id) => cashRegisterApi.get(`/api/supermarkets/${id}`),
  getByCode: (code) => cashRegisterApi.get(`/api/supermarkets/by-code/${code}`),
  create: (data) => cashRegisterApi.post('/api/supermarkets', data),
  update: (id, data) => cashRegisterApi.put(`/api/supermarkets/${id}`, data),
  delete: (id) => cashRegisterApi.delete(`/api/supermarkets/${id}`),
};

// ============================================
// Cash Register Service - Products
// ============================================
export const productService = {
  getAll: (params = {}) => cashRegisterApi.get('/api/products', { params }),
  getById: (id) => cashRegisterApi.get(`/api/products/${id}`),
  getByName: (name) => cashRegisterApi.get(`/api/products/by-name/${name}`),
  getCategories: () => cashRegisterApi.get('/api/products/categories/list'),
  create: (data) => cashRegisterApi.post('/api/products', data),
  update: (id, data) => cashRegisterApi.put(`/api/products/${id}`, data),
  delete: (id) => cashRegisterApi.delete(`/api/products/${id}`),
};

// ============================================
// Cash Register Service - Customers
// ============================================
export const customerService = {
  getAll: (params = {}) => cashRegisterApi.get('/api/customers', { params }),
  getById: (id) => cashRegisterApi.get(`/api/customers/${id}`),
  getByUuid: (uuid) => cashRegisterApi.get(`/api/customers/by-uuid/${uuid}`),
  create: (data) => cashRegisterApi.post('/api/customers', data),
  createNew: () => cashRegisterApi.post('/api/customers/new'),
  update: (id, data) => cashRegisterApi.put(`/api/customers/${id}`, data),
  delete: (id) => cashRegisterApi.delete(`/api/customers/${id}`),
};

// ============================================
// Cash Register Service - Purchases
// ============================================
export const purchaseService = {
  getAll: (params = {}) => cashRegisterApi.get('/api/purchases', { params }),
  getById: (id) => cashRegisterApi.get(`/api/purchases/${id}`),
  create: (data) => cashRegisterApi.post('/api/purchases', data),
  delete: (id) => cashRegisterApi.delete(`/api/purchases/${id}`),
  getCustomerHistory: (customerId, params = {}) =>
    cashRegisterApi.get(`/api/purchases/customer/${customerId}/history`, { params }),
  getSupermarketTransactions: (supermarketId, params = {}) =>
    cashRegisterApi.get(`/api/purchases/supermarket/${supermarketId}/transactions`, { params }),
};

// ============================================
// Analytics Service
// ============================================
export const analyticsService = {
  // Dashboard
  getDashboard: () => analyticsApi.get('/api/analytics/dashboard'),

  // Sales Analytics
  getSalesSummary: (params = {}) => analyticsApi.get('/api/analytics/sales/summary', { params }),
  getDailySales: (params = {}) => analyticsApi.get('/api/analytics/sales/daily', { params }),
  getHourlySales: (params = {}) => analyticsApi.get('/api/analytics/sales/hourly', { params }),
  getWeekdaySales: (params = {}) => analyticsApi.get('/api/analytics/sales/weekday', { params }),

  // Product Analytics
  getTopProducts: (params = {}) => analyticsApi.get('/api/analytics/products/top', { params }),
  getCategorySales: (params = {}) => analyticsApi.get('/api/analytics/products/categories', { params }),

  // Customer Analytics
  getUniqueCustomersCount: (params = {}) => analyticsApi.get('/api/analytics/customers/unique-count', { params }),
  getLoyalCustomers: (params = {}) => analyticsApi.get('/api/analytics/customers/loyal', { params }),
  getTopCustomers: (params = {}) => analyticsApi.get('/api/analytics/customers/top', { params }),

  // Supermarket Analytics
  getSupermarketComparison: (params = {}) => analyticsApi.get('/api/analytics/supermarkets/comparison', { params }),

  // Basket Analytics
  getBasketMetrics: (params = {}) => analyticsApi.get('/api/analytics/basket/metrics', { params }),
};

// ============================================
// Health Checks
// ============================================
export const healthService = {
  checkCashRegister: () => cashRegisterApi.get('/health'),
  checkCashRegisterDb: () => cashRegisterApi.get('/health/db'),
  checkAnalytics: () => analyticsApi.get('/health'),
  checkAnalyticsDb: () => analyticsApi.get('/health/db'),
};

// Legacy exports for backward compatibility
export const getSupermarkets = () => supermarketService.getAll();
export const getProducts = () => productService.getAll();
export const getCustomers = () => customerService.getAll();
export const createPurchase = (data) => purchaseService.create(data);
export const getUniqueShoppers = () => analyticsService.getUniqueCustomersCount();
export const getLoyalCustomers = () => analyticsService.getLoyalCustomers();
export const getTopProducts = () => analyticsService.getTopProducts();


