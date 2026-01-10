/**
 * API Service Module for Cash Register Frontend
 *
 * Provides centralized API client configuration and service methods for interacting with
 * the Cash Register backend service.
 */

import axios from 'axios';

/**
 * API base URL - use environment variable or default for local development
 * @type {string}
 */
const CASH_REGISTER_API = import.meta.env.VITE_CASH_REGISTER_SERVICE_URL || 'http://localhost:8001';

/**
 * Axios instance for Cash Register Service
 * @type {import('axios').AxiosInstance}
 */
export const cashRegisterApi = axios.create({
  baseURL: CASH_REGISTER_API,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Supermarket Service - Manages supermarket locations
 */
export const supermarketService = {
  getAll: (params = {}) => cashRegisterApi.get('/api/supermarkets', { params }),
  getById: (id) => cashRegisterApi.get(`/api/supermarkets/${id}`),
  getByCode: (code) => cashRegisterApi.get(`/api/supermarkets/by-code/${code}`),
  create: (data) => cashRegisterApi.post('/api/supermarkets', data),
  update: (id, data) => cashRegisterApi.put(`/api/supermarkets/${id}`, data),
  delete: (id) => cashRegisterApi.delete(`/api/supermarkets/${id}`),
};

/**
 * Product Service - Manages product catalog
 */
export const productService = {
  getAll: (params = {}) => cashRegisterApi.get('/api/products', { params }),
  getById: (id) => cashRegisterApi.get(`/api/products/${id}`),
  getByName: (name) => cashRegisterApi.get(`/api/products/by-name/${name}`),
  getCategories: () => cashRegisterApi.get('/api/products/categories/list'),
  create: (data) => cashRegisterApi.post('/api/products', data),
  update: (id, data) => cashRegisterApi.put(`/api/products/${id}`, data),
  delete: (id) => cashRegisterApi.delete(`/api/products/${id}`),
};

/**
 * Customer Service - Manages customer information
 */
export const customerService = {
  getAll: (params = {}) => cashRegisterApi.get('/api/customers', { params }),
  getById: (id) => cashRegisterApi.get(`/api/customers/${id}`),
  getByUuid: (uuid) => cashRegisterApi.get(`/api/customers/by-uuid/${uuid}`),
  create: (data) => cashRegisterApi.post('/api/customers', data),
  createNew: () => cashRegisterApi.post('/api/customers/new'),
  update: (id, data) => cashRegisterApi.put(`/api/customers/${id}`, data),
  delete: (id) => cashRegisterApi.delete(`/api/customers/${id}`),
};

/**
 * Purchase Service - Manages purchase transactions
 */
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

/**
 * Health Check Service
 */
export const healthService = {
  check: () => cashRegisterApi.get('/health'),
  checkDb: () => cashRegisterApi.get('/health/db'),
};

