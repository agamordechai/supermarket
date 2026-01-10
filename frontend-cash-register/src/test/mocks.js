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

export const mockNewCustomer = {
  id: 2,
  user_id: '223e4567-e89b-12d3-a456-426614174001',
  first_name: null,
  last_name: null,
  email: null,
  phone: null,
  created_at: '2025-01-01T00:00:00',
  updated_at: '2025-01-01T00:00:00',
};

export const mockPurchaseResponse = {
  id: 1,
  supermarket_id: 1,
  customer_id: 1,
  timestamp: '2025-01-01T12:00:00',
  total_amount: '3.50',
  items: [
    {
      product_id: 1,
      product_name: 'milk',
      quantity: 1,
      unit_price: '1.50',
      subtotal: '1.50',
    },
    {
      product_id: 2,
      product_name: 'bread',
      quantity: 1,
      unit_price: '2.00',
      subtotal: '2.00',
    },
  ],
};

