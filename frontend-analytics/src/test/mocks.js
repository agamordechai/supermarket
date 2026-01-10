/**
 * Mock data for testing
 */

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
      transaction_count: 300,
      average_quantity_per_transaction: '1.17',
    },
  ],
};

export const mockLoyalCustomers = {
  customers: [
    {
      customer_id: 1,
      user_id: '123e4567-e89b-12d3-a456-426614174000',
      total_purchases: 10,
      total_spent: '250.00',
      average_purchase_value: '25.00',
      first_purchase: '2025-01-01T10:00:00',
      last_purchase: '2025-01-10T15:30:00',
    },
    {
      customer_id: 2,
      user_id: '223e4567-e89b-12d3-a456-426614174001',
      total_purchases: 5,
      total_spent: '125.00',
      average_purchase_value: '25.00',
      first_purchase: '2025-01-02T11:00:00',
      last_purchase: '2025-01-09T14:00:00',
    },
  ],
};

export const mockSupermarketComparison = {
  supermarkets: [
    {
      supermarket_id: 1,
      supermarket_name: 'Supermarket Downtown',
      external_id: 'SMKT001',
      total_revenue: '5000.00',
      total_transactions: 200,
      total_items_sold: 1500,
      average_transaction_value: '25.00',
      unique_customers: 150,
    },
    {
      supermarket_id: 2,
      supermarket_name: 'Supermarket Mall',
      external_id: 'SMKT002',
      total_revenue: '3500.00',
      total_transactions: 140,
      total_items_sold: 1050,
      average_transaction_value: '25.00',
      unique_customers: 100,
    },
  ],
};

export const mockBasketMetrics = {
  average_basket_size: 3.5,
  average_basket_value: '25.00',
  median_basket_size: 3,
  median_basket_value: '22.00',
  min_basket_size: 1,
  max_basket_size: 15,
  min_basket_value: '1.50',
  max_basket_value: '150.00',
};

