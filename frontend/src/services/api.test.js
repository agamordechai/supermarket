/**
 * Tests for the API service layer
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import axios from 'axios';
import {
  supermarketService,
  productService,
  customerService,
  purchaseService,
  analyticsService,
  healthService,
} from '../services/api';

// Mock axios
vi.mock('axios', () => ({
  default: {
    create: vi.fn(() => ({
      get: vi.fn(),
      post: vi.fn(),
      put: vi.fn(),
      delete: vi.fn(),
    })),
  },
}));

describe('API Service Layer', () => {
  let mockCashRegisterApi;
  let mockAnalyticsApi;

  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('Service Structure', () => {
    it('should have supermarketService with all methods', () => {
      expect(supermarketService).toHaveProperty('getAll');
      expect(supermarketService).toHaveProperty('getById');
      expect(supermarketService).toHaveProperty('getByCode');
      expect(supermarketService).toHaveProperty('create');
      expect(supermarketService).toHaveProperty('update');
      expect(supermarketService).toHaveProperty('delete');
    });

    it('should have productService with all methods', () => {
      expect(productService).toHaveProperty('getAll');
      expect(productService).toHaveProperty('getById');
      expect(productService).toHaveProperty('getByName');
      expect(productService).toHaveProperty('getCategories');
      expect(productService).toHaveProperty('create');
      expect(productService).toHaveProperty('update');
      expect(productService).toHaveProperty('delete');
    });

    it('should have customerService with all methods', () => {
      expect(customerService).toHaveProperty('getAll');
      expect(customerService).toHaveProperty('getById');
      expect(customerService).toHaveProperty('getByUuid');
      expect(customerService).toHaveProperty('create');
      expect(customerService).toHaveProperty('createNew');
      expect(customerService).toHaveProperty('update');
      expect(customerService).toHaveProperty('delete');
    });

    it('should have purchaseService with all methods', () => {
      expect(purchaseService).toHaveProperty('getAll');
      expect(purchaseService).toHaveProperty('getById');
      expect(purchaseService).toHaveProperty('create');
      expect(purchaseService).toHaveProperty('delete');
      expect(purchaseService).toHaveProperty('getCustomerHistory');
      expect(purchaseService).toHaveProperty('getSupermarketTransactions');
    });

    it('should have analyticsService with all methods', () => {
      expect(analyticsService).toHaveProperty('getDashboard');
      expect(analyticsService).toHaveProperty('getSalesSummary');
      expect(analyticsService).toHaveProperty('getDailySales');
      expect(analyticsService).toHaveProperty('getHourlySales');
      expect(analyticsService).toHaveProperty('getWeekdaySales');
      expect(analyticsService).toHaveProperty('getTopProducts');
      expect(analyticsService).toHaveProperty('getCategorySales');
      expect(analyticsService).toHaveProperty('getUniqueCustomersCount');
      expect(analyticsService).toHaveProperty('getLoyalCustomers');
      expect(analyticsService).toHaveProperty('getTopCustomers');
      expect(analyticsService).toHaveProperty('getSupermarketComparison');
      expect(analyticsService).toHaveProperty('getBasketMetrics');
    });

    it('should have healthService with all methods', () => {
      expect(healthService).toHaveProperty('checkCashRegister');
      expect(healthService).toHaveProperty('checkCashRegisterDb');
      expect(healthService).toHaveProperty('checkAnalytics');
      expect(healthService).toHaveProperty('checkAnalyticsDb');
    });
  });
});

