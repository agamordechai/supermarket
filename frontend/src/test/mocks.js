/**
 * Mock data for testing
 */

export const mockSupermarkets = [
  {
    id: 1,
    supermarket_id: 'SMKT001',
    name: 'Supermarket Downtown',
    location: 'Downtown District',
    created_at: '2025-01-01T00:00:00',
    updated_at: '2025-01-01T00:00:00',
  },
  {
    id: 2,
    supermarket_id: 'SMKT002',
    name: 'Supermarket Mall',
    location: 'Shopping Mall',
    created_at: '2025-01-01T00:00:00',
    updated_at: '2025-01-01T00:00:00',
  },
];

export const mockProducts = [
  {
    id: 1,
    product_name: 'milk',
    unit_price: '1.50',
    description: null,
    category: 'dairy',
    created_at: '2025-01-01T00:00:00',
    updated_at: '2025-01-01T00:00:00',
  },
  {
    id: 2,
    product_name: 'bread',
    unit_price: '2.00',
    description: null,
    category: 'bakery',
    created_at: '2025-01-01T00:00:00',
    updated_at: '2025-01-01T00:00:00',
  },
  {
    id: 3,
    product_name: 'eggs',
    unit_price: '3.00',
    description: null,
    category: 'dairy',
    created_at: '2025-01-01T00:00:00',
    updated_at: '2025-01-01T00:00:00',
  },
];

export const mockCustomers = [
  {
    id: 1,
    user_id: '123e4567-e89b-12d3-a456-426614174000',
    first_name: 'John',
    last_name: 'Doe',
    email: 'john@example.com',
    phone: '555-1234',
    created_at: '2025-01-01T00:00:00',
    updated_at: '2025-01-01T00:00:00',
  },
];

export const mockDashboard = {
  total_revenue_today: '150.00',
  total_revenue_this_week: '1050.00',
  total_revenue_this_month: '4500.00',
  transactions_today: 25,
  transactions_this_week: 175,
  transactions_this_month: 750,
  active_customers_this_month: 120,
  top_product_today: 'milk',
  revenue_change_vs_yesterday: '12.5',
  revenue_change_vs_last_week: '8.3',
};

export const mockTopProducts = {
  products: [
    {
      product_id: 1,
      product_name: 'milk',
      total_quantity: 500,
      total_revenue: '750.00',
      transaction_count: 400,
      average_quantity_per_transaction: '1.25',
    },
    {
      product_id: 2,
      product_name: 'bread',
      total_quantity: 400,
      total_revenue: '800.00',
      transaction_count: 380,
      average_quantity_per_transaction: '1.05',
    },
    {
      product_id: 3,
      product_name: 'eggs',
      total_quantity: 350,
      total_revenue: '1050.00',
      transaction_count: 320,
      average_quantity_per_transaction: '1.09',
    },
  ],
};

export const mockLoyalCustomers = {
  customers: [
    {
      customer_id: 1,
      user_id: '123e4567-e89b-12d3-a456-426614174000',
      total_purchases: 15,
      total_spent: '250.00',
      average_purchase_value: '16.67',
      first_purchase: '2025-01-05T10:30:00',
      last_purchase: '2025-06-01T14:22:00',
    },
    {
      customer_id: 2,
      user_id: '223e4567-e89b-12d3-a456-426614174001',
      total_purchases: 8,
      total_spent: '120.00',
      average_purchase_value: '15.00',
      first_purchase: '2025-02-10T09:00:00',
      last_purchase: '2025-05-28T16:45:00',
    },
  ],
};

export const mockSupermarketComparison = {
  supermarkets: [
    {
      supermarket_id: 1,
      supermarket_name: 'Supermarket Downtown',
      external_id: 'SMKT001',
      total_revenue: '50000.00',
      total_transactions: 2500,
      total_items_sold: 7500,
      average_transaction_value: '20.00',
      unique_customers: 800,
    },
    {
      supermarket_id: 2,
      supermarket_name: 'Supermarket Mall',
      external_id: 'SMKT002',
      total_revenue: '45000.00',
      total_transactions: 2200,
      total_items_sold: 6600,
      average_transaction_value: '20.45',
      unique_customers: 750,
    },
  ],
};

export const mockBasketMetrics = {
  average_basket_size: '3.2',
  average_basket_value: '15.50',
  max_basket_size: 10,
  min_basket_size: 1,
  median_basket_size: 3,
};

export const mockPurchaseResponse = {
  id: 1,
  supermarket_id: 1,
  customer_id: 1,
  timestamp: '2025-06-15T14:30:00',
  total_amount: '5.00',
  created_at: '2025-06-15T14:30:00',
  items: [
    {
      id: 1,
      purchase_id: 1,
      product_id: 1,
      quantity: 2,
      unit_price: '1.50',
      subtotal: '3.00',
      product_name: 'milk',
    },
    {
      id: 2,
      purchase_id: 1,
      product_id: 2,
      quantity: 1,
      unit_price: '2.00',
      subtotal: '2.00',
      product_name: 'bread',
    },
  ],
};

export const mockNewCustomer = {
  id: 2,
  user_id: '323e4567-e89b-12d3-a456-426614174002',
  first_name: null,
  last_name: null,
  email: null,
  phone: null,
  created_at: '2025-06-15T14:30:00',
  updated_at: '2025-06-15T14:30:00',
};

