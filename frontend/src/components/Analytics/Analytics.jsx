/**
 * Analytics Component - Business Intelligence Dashboard
 *
 * Comprehensive analytics dashboard providing real-time insights into business operations.
 * Displays KPIs, sales trends, product performance, customer metrics, and multi-location
 * performance comparison.
 *
 * Tabs:
 * - Overview: Key metrics, daily revenue, transactions, top product, basket metrics
 * - Top Products: Best-selling products by quantity with revenue metrics
 * - Customers: Unique shoppers and loyal customers (3+ purchases)
 * - Stores: Multi-location performance comparison and benchmarking
 *
 * API Integration:
 * - analyticsService.getDashboard() - KPI summary
 * - analyticsService.getTopProducts() - Best sellers
 * - analyticsService.getLoyalCustomers() - Repeat customers
 * - analyticsService.getUniqueCustomersCount() - Total shoppers
 * - analyticsService.getSupermarketComparison() - Store performance
 * - analyticsService.getBasketMetrics() - Shopping behavior
 *
 * State Management:
 * - Data State: Dashboard, products, customers, metrics
 * - UI State: Loading, error, active tab selection
 *
 * Features:
 * - Real-time data refresh
 * - Multi-tab interface
 * - Currency formatting
 * - Percentage change indicators
 * - Period-over-period comparisons
 * - Location benchmarking
 *
 * @component
 * @example
 * import Analytics from './components/Analytics';
 *
 * function App() {
 *   return <Analytics />;
 * }
 *
 * @returns {React.ReactElement} Analytics dashboard with multiple data views
 */

import { useState, useEffect, useCallback } from 'react';
import { analyticsService } from '../../services/api';
import './Analytics.css';

/**
 * Main Analytics component
 *
 * @function
 * @returns {React.ReactElement} Analytics dashboard interface
 */
function Analytics() {
  // ============================================
  // Analytics Data State
  // ============================================

  /** @type {[Object|null, Function]} Dashboard KPI summary */
  const [dashboard, setDashboard] = useState(null);

  /** @type {[Array, Function]} Top selling products */
  const [topProducts, setTopProducts] = useState([]);

  /** @type {[Array, Function]} Loyal customers (3+ purchases) */
  const [loyalCustomers, setLoyalCustomers] = useState([]);

  /** @type {[Object|null, Function]} Unique customer count */
  const [uniqueCustomers, setUniqueCustomers] = useState(null);

  /** @type {[Array, Function]} Supermarket performance comparison */
  const [supermarketComparison, setSupermarketComparison] = useState([]);

  /** @type {[Object|null, Function]} Shopping basket statistics */
  const [basketMetrics, setBasketMetrics] = useState(null);

  // ============================================
  // UI State
  // ============================================

  /** @type {[boolean, Function]} Whether data is loading */
  const [loading, setLoading] = useState(true);

  /** @type {[string|null, Function]} Error message if any */
  const [error, setError] = useState(null);

  /** @type {[string, Function]} Currently active tab ('overview'|'products'|'customers'|'stores') */
  const [activeTab, setActiveTab] = useState('overview');

  /**
   * Load all analytics data from backend
   * Fetches all analytics endpoints in parallel using Promise.all
   *
   * Endpoints called:
   * - getDashboard() - KPI metrics
   * - getTopProducts() - Top 10 products by quantity
   * - getLoyalCustomers() - Customers with 3+ purchases
   * - getUniqueCustomersCount() - Total unique customers
   * - getSupermarketComparison() - Store performance metrics
   * - getBasketMetrics() - Shopping behavior statistics
   *
   * @async
   * @function
   * @returns {Promise<void>}
   */
  const loadAnalytics = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);

      const [
        dashboardRes,
        topProductsRes,
        loyalCustomersRes,
        uniqueCustomersRes,
        supermarketRes,
        basketRes,
      ] = await Promise.all([
        analyticsService.getDashboard(),
        analyticsService.getTopProducts({ limit: 10 }),
        analyticsService.getLoyalCustomers({ min_purchases: 3, limit: 20 }),
        analyticsService.getUniqueCustomersCount(),
        analyticsService.getSupermarketComparison(),
        analyticsService.getBasketMetrics(),
      ]);

      setDashboard(dashboardRes.data);
      setTopProducts(topProductsRes.data.products || []);
      setLoyalCustomers(loyalCustomersRes.data.customers || []);
      setUniqueCustomers(uniqueCustomersRes.data);
      setSupermarketComparison(supermarketRes.data.supermarkets || []);
      setBasketMetrics(basketRes.data);
    } catch (err) {
      setError('Failed to load analytics. Please check if the services are running.');
      console.error('Error loading analytics:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  /**
   * Load analytics on component mount
   */
  useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  /**
   * Format numeric value as currency string
   * @function
   * @param {number|string} value - Value to format
   * @returns {string} Formatted currency string (e.g., "$1234.56")
   */
  const formatCurrency = (value) => {
    const num = parseFloat(value) || 0;
    return `$${num.toFixed(2)}`;
  };

  /**
   * Format numeric value as percentage string
   * Shows positive/negative indicator
   *
   * @function
   * @param {number|string} value - Percentage value to format
   * @returns {string} Formatted percentage string (e.g., "+12.5%", "-5.0%", "N/A")
   */
  const formatPercent = (value) => {
    if (value === null || value === undefined) return 'N/A';
    const num = parseFloat(value) || 0;
    const sign = num >= 0 ? '+' : '';
    return `${sign}${num.toFixed(1)}%`;
  };

  if (loading) {
    return (
      <div className="analytics">
        <div className="loading">
          <div className="loading-spinner"></div>
          <p>Loading analytics...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="analytics">
      {/* Analytics Header */}
      <div className="analytics-header">
        <h2>📊 Analytics Dashboard</h2>
        <button className="refresh-btn" onClick={loadAnalytics}>
          🔄 Refresh
        </button>
      </div>

      {/* Error Message */}
      {error && (
        <div className="error-message">
          {error}
          <button onClick={loadAnalytics}>Retry</button>
        </div>
      )}

      {/* Tab Navigation */}
      <div className="tab-navigation">
        {/* Overview Tab */}
        <button
          className={activeTab === 'overview' ? 'active' : ''}
          onClick={() => setActiveTab('overview')}
        >
          📈 Overview
        </button>

        {/* Top Products Tab */}
        <button
          className={activeTab === 'products' ? 'active' : ''}
          onClick={() => setActiveTab('products')}
        >
          🏆 Top Products
        </button>

        {/* Customers Tab */}
        <button
          className={activeTab === 'customers' ? 'active' : ''}
          onClick={() => setActiveTab('customers')}
        >
          👥 Customers
        </button>

        {/* Stores Tab */}
        <button
          className={activeTab === 'stores' ? 'active' : ''}
          onClick={() => setActiveTab('stores')}
        >
          🏪 Stores
        </button>
      </div>

      {/* Overview Tab Content */}
      {activeTab === 'overview' && dashboard && (
        <div className="tab-content">
          {/* Key Metrics Grid */}
          <div className="metrics-grid">
            {/* Today's Revenue Metric */}
            <div className="metric-card revenue">
              <div className="metric-icon">💰</div>
              <div className="metric-content">
                <span className="metric-label">Today's Revenue</span>
                <span className="metric-value">{formatCurrency(dashboard.total_revenue_today)}</span>
                {dashboard.revenue_change_vs_yesterday !== null && (
                  <span className={`metric-change ${parseFloat(dashboard.revenue_change_vs_yesterday) >= 0 ? 'positive' : 'negative'}`}>
                    {formatPercent(dashboard.revenue_change_vs_yesterday)} vs yesterday
                  </span>
                )}
              </div>
            </div>

            {/* Today's Transactions Metric */}
            <div className="metric-card transactions">
              <div className="metric-icon">🧾</div>
              <div className="metric-content">
                <span className="metric-label">Today's Transactions</span>
                <span className="metric-value">{dashboard.transactions_today}</span>
                <span className="metric-sublabel">
                  {dashboard.transactions_this_week} this week
                </span>
              </div>
            </div>

            {/* Unique Customers Metric */}
            <div className="metric-card customers">
              <div className="metric-icon">👥</div>
              <div className="metric-content">
                <span className="metric-label">Unique Customers</span>
                <span className="metric-value">{uniqueCustomers?.unique_customers || 0}</span>
                <span className="metric-sublabel">
                  {dashboard.active_customers_this_month} active this month
                </span>
              </div>
            </div>

            {/* Top Product Today Metric */}
            <div className="metric-card product">
              <div className="metric-icon">⭐</div>
              <div className="metric-content">
                <span className="metric-label">Top Product Today</span>
                <span className="metric-value product-name">{dashboard.top_product_today || 'N/A'}</span>
              </div>
            </div>
          </div>

          {/* Weekly/Monthly Summary Cards */}
          <div className="summary-cards">
            {/* This Week Summary */}
            <div className="summary-card">
              <h4>📅 This Week</h4>
              <div className="summary-stat">
                <span>Revenue</span>
                <span>{formatCurrency(dashboard.total_revenue_this_week)}</span>
              </div>
              <div className="summary-stat">
                <span>Transactions</span>
                <span>{dashboard.transactions_this_week}</span>
              </div>
              {dashboard.revenue_change_vs_last_week !== null && (
                <div className={`change-badge ${parseFloat(dashboard.revenue_change_vs_last_week) >= 0 ? 'positive' : 'negative'}`}>
                  {formatPercent(dashboard.revenue_change_vs_last_week)} vs last week
                </div>
              )}
            </div>

            {/* This Month Summary */}
            <div className="summary-card">
              <h4>📆 This Month</h4>
              <div className="summary-stat">
                <span>Revenue</span>
                <span>{formatCurrency(dashboard.total_revenue_this_month)}</span>
              </div>
              <div className="summary-stat">
                <span>Transactions</span>
                <span>{dashboard.transactions_this_month}</span>
              </div>
            </div>

            {/* Basket Metrics Summary */}
            {basketMetrics && (
              <div className="summary-card">
                <h4>🛒 Basket Metrics</h4>
                <div className="summary-stat">
                  <span>Avg. Items</span>
                  <span>{parseFloat(basketMetrics.average_basket_size).toFixed(1)}</span>
                </div>
                <div className="summary-stat">
                  <span>Avg. Value</span>
                  <span>{formatCurrency(basketMetrics.average_basket_value)}</span>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Top Products Tab Content */}
      {activeTab === 'products' && (
        <div className="tab-content">
          <h3>🏆 Top 10 Best-Selling Products</h3>
          {topProducts.length === 0 ? (
            <div className="no-data">No product data available yet.</div>
          ) : (
            <div className="products-table">
              <table>
                <thead>
                  <tr>
                    <th>Rank</th>
                    <th>Product</th>
                    <th>Quantity Sold</th>
                    <th>Revenue</th>
                    <th>Transactions</th>
                  </tr>
                </thead>
                <tbody>
                  {topProducts.map((product, index) => (
                    <tr key={product.product_id}>
                      <td>
                        <span className={`rank rank-${index + 1}`}>
                          {index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : `#${index + 1}`}
                        </span>
                      </td>
                      <td className="product-name">{product.product_name}</td>
                      <td>{product.total_quantity}</td>
                      <td>{formatCurrency(product.total_revenue)}</td>
                      <td>{product.transaction_count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Customers Tab Content */}
      {activeTab === 'customers' && (
        <div className="tab-content">
          {/* Customer Overview Stats */}
          <div className="customers-overview">
            <div className="customer-stat-card">
              <h4>👤 Unique Shoppers</h4>
              <div className="big-number">{uniqueCustomers?.unique_customers || 0}</div>
              <p>Total customers who have made purchases</p>
            </div>
            <div className="customer-stat-card">
              <h4>⭐ Loyal Customers</h4>
              <div className="big-number">{loyalCustomers.length}</div>
              <p>Customers with 3+ purchases</p>
            </div>
          </div>

          {/* Loyal Customers Table */}
          <h3>⭐ Loyal Customers (3+ Purchases)</h3>
          {loyalCustomers.length === 0 ? (
            <div className="no-data">No loyal customers found yet. Customers need 3+ purchases to appear here.</div>
          ) : (
            <div className="customers-table">
              <table>
                <thead>
                  <tr>
                    <th>Customer ID</th>
                    <th>Purchases</th>
                    <th>Total Spent</th>
                    <th>Avg. Purchase</th>
                    <th>First Purchase</th>
                    <th>Last Purchase</th>
                  </tr>
                </thead>
                <tbody>
                  {loyalCustomers.map((customer) => (
                    <tr key={customer.customer_id}>
                      <td className="customer-id">{customer.user_id.substring(0, 8)}...</td>
                      <td>
                        <span className="purchase-count">{customer.total_purchases}</span>
                      </td>
                      <td>{formatCurrency(customer.total_spent)}</td>
                      <td>{formatCurrency(customer.average_purchase_value)}</td>
                      <td>{customer.first_purchase ? new Date(customer.first_purchase).toLocaleDateString() : 'N/A'}</td>
                      <td>{customer.last_purchase ? new Date(customer.last_purchase).toLocaleDateString() : 'N/A'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Stores Tab Content */}
      {activeTab === 'stores' && (
        <div className="tab-content">
          <h3>🏪 Supermarket Performance Comparison</h3>
          {supermarketComparison.length === 0 ? (
            <div className="no-data">No store data available yet.</div>
          ) : (
            <>
              {/* Store Cards Grid */}
              <div className="stores-grid">
                {supermarketComparison.map((store, index) => (
                  <div key={store.supermarket_id} className="store-card">
                    <div className="store-header">
                      <span className="store-rank">#{index + 1}</span>
                      <h4>{store.supermarket_name}</h4>
                      <span className="store-id">{store.external_id}</span>
                    </div>
                    <div className="store-stats">
                      <div className="store-stat">
                        <span className="stat-label">Revenue</span>
                        <span className="stat-value">{formatCurrency(store.total_revenue)}</span>
                      </div>
                      <div className="store-stat">
                        <span className="stat-label">Transactions</span>
                        <span className="stat-value">{store.total_transactions}</span>
                      </div>
                      <div className="store-stat">
                        <span className="stat-label">Items Sold</span>
                        <span className="stat-value">{store.total_items_sold}</span>
                      </div>
                      <div className="store-stat">
                        <span className="stat-label">Avg. Transaction</span>
                        <span className="stat-value">{formatCurrency(store.average_transaction_value)}</span>
                      </div>
                      <div className="store-stat">
                        <span className="stat-label">Unique Customers</span>
                        <span className="stat-value">{store.unique_customers}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Store Comparison Table */}
              <div className="stores-table">
                <table>
                  <thead>
                    <tr>
                      <th>Store</th>
                      <th>Revenue</th>
                      <th>Transactions</th>
                      <th>Items Sold</th>
                      <th>Avg. Transaction</th>
                      <th>Customers</th>
                    </tr>
                  </thead>
                  <tbody>
                    {supermarketComparison.map((store) => (
                      <tr key={store.supermarket_id}>
                        <td>
                          <strong>{store.supermarket_name}</strong>
                          <br />
                          <span className="store-code">{store.external_id}</span>
                        </td>
                        <td>{formatCurrency(store.total_revenue)}</td>
                        <td>{store.total_transactions}</td>
                        <td>{store.total_items_sold}</td>
                        <td>{formatCurrency(store.average_transaction_value)}</td>
                        <td>{store.unique_customers}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}

export default Analytics;
        <button
          className={activeTab === 'overview' ? 'active' : ''}
          onClick={() => setActiveTab('overview')}
        >
          📈 Overview
        </button>
        <button
          className={activeTab === 'products' ? 'active' : ''}
          onClick={() => setActiveTab('products')}
        >
          🏆 Top Products
        </button>
        <button
          className={activeTab === 'customers' ? 'active' : ''}
          onClick={() => setActiveTab('customers')}
        >
          👥 Customers
        </button>
        <button
          className={activeTab === 'stores' ? 'active' : ''}
          onClick={() => setActiveTab('stores')}
        >
          🏪 Stores
        </button>
      </div>

      {/* Overview Tab */}
      {activeTab === 'overview' && dashboard && (
        <div className="tab-content">
          {/* Key Metrics */}
          <div className="metrics-grid">
            <div className="metric-card revenue">
              <div className="metric-icon">💰</div>
              <div className="metric-content">
                <span className="metric-label">Today's Revenue</span>
                <span className="metric-value">{formatCurrency(dashboard.total_revenue_today)}</span>
                {dashboard.revenue_change_vs_yesterday !== null && (
                  <span className={`metric-change ${parseFloat(dashboard.revenue_change_vs_yesterday) >= 0 ? 'positive' : 'negative'}`}>
                    {formatPercent(dashboard.revenue_change_vs_yesterday)} vs yesterday
                  </span>
                )}
              </div>
            </div>

            <div className="metric-card transactions">
              <div className="metric-icon">🧾</div>
              <div className="metric-content">
                <span className="metric-label">Today's Transactions</span>
                <span className="metric-value">{dashboard.transactions_today}</span>
                <span className="metric-sublabel">
                  {dashboard.transactions_this_week} this week
                </span>
              </div>
            </div>

            <div className="metric-card customers">
              <div className="metric-icon">👥</div>
              <div className="metric-content">
                <span className="metric-label">Unique Customers</span>
                <span className="metric-value">{uniqueCustomers?.unique_customers || 0}</span>
                <span className="metric-sublabel">
                  {dashboard.active_customers_this_month} active this month
                </span>
              </div>
            </div>

            <div className="metric-card product">
              <div className="metric-icon">⭐</div>
              <div className="metric-content">
                <span className="metric-label">Top Product Today</span>
                <span className="metric-value product-name">{dashboard.top_product_today || 'N/A'}</span>
              </div>
            </div>
          </div>

          {/* Weekly/Monthly Summary */}
          <div className="summary-cards">
            <div className="summary-card">
              <h4>📅 This Week</h4>
              <div className="summary-stat">
                <span>Revenue</span>
                <span>{formatCurrency(dashboard.total_revenue_this_week)}</span>
              </div>
              <div className="summary-stat">
                <span>Transactions</span>
                <span>{dashboard.transactions_this_week}</span>
              </div>
              {dashboard.revenue_change_vs_last_week !== null && (
                <div className={`change-badge ${parseFloat(dashboard.revenue_change_vs_last_week) >= 0 ? 'positive' : 'negative'}`}>
                  {formatPercent(dashboard.revenue_change_vs_last_week)} vs last week
                </div>
              )}
            </div>

            <div className="summary-card">
              <h4>📆 This Month</h4>
              <div className="summary-stat">
                <span>Revenue</span>
                <span>{formatCurrency(dashboard.total_revenue_this_month)}</span>
              </div>
              <div className="summary-stat">
                <span>Transactions</span>
                <span>{dashboard.transactions_this_month}</span>
              </div>
            </div>

            {basketMetrics && (
              <div className="summary-card">
                <h4>🛒 Basket Metrics</h4>
                <div className="summary-stat">
                  <span>Avg. Items</span>
                  <span>{parseFloat(basketMetrics.average_basket_size).toFixed(1)}</span>
                </div>
                <div className="summary-stat">
                  <span>Avg. Value</span>
                  <span>{formatCurrency(basketMetrics.average_basket_value)}</span>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Top Products Tab */}
      {activeTab === 'products' && (
        <div className="tab-content">
          <h3>🏆 Top 10 Best-Selling Products</h3>
          {topProducts.length === 0 ? (
            <div className="no-data">No product data available yet.</div>
          ) : (
            <div className="products-table">
              <table>
                <thead>
                  <tr>
                    <th>Rank</th>
                    <th>Product</th>
                    <th>Quantity Sold</th>
                    <th>Revenue</th>
                    <th>Transactions</th>
                  </tr>
                </thead>
                <tbody>
                  {topProducts.map((product, index) => (
                    <tr key={product.product_id}>
                      <td>
                        <span className={`rank rank-${index + 1}`}>
                          {index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : `#${index + 1}`}
                        </span>
                      </td>
                      <td className="product-name">{product.product_name}</td>
                      <td>{product.total_quantity}</td>
                      <td>{formatCurrency(product.total_revenue)}</td>
                      <td>{product.transaction_count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Customers Tab */}
      {activeTab === 'customers' && (
        <div className="tab-content">
          <div className="customers-overview">
            <div className="customer-stat-card">
              <h4>👤 Unique Shoppers</h4>
              <div className="big-number">{uniqueCustomers?.unique_customers || 0}</div>
              <p>Total customers who have made purchases</p>
            </div>
            <div className="customer-stat-card">
              <h4>⭐ Loyal Customers</h4>
              <div className="big-number">{loyalCustomers.length}</div>
              <p>Customers with 3+ purchases</p>
            </div>
          </div>

          <h3>⭐ Loyal Customers (3+ Purchases)</h3>
          {loyalCustomers.length === 0 ? (
            <div className="no-data">No loyal customers found yet. Customers need 3+ purchases to appear here.</div>
          ) : (
            <div className="customers-table">
              <table>
                <thead>
                  <tr>
                    <th>Customer ID</th>
                    <th>Purchases</th>
                    <th>Total Spent</th>
                    <th>Avg. Purchase</th>
                    <th>First Purchase</th>
                    <th>Last Purchase</th>
                  </tr>
                </thead>
                <tbody>
                  {loyalCustomers.map((customer) => (
                    <tr key={customer.customer_id}>
                      <td className="customer-id">{customer.user_id.substring(0, 8)}...</td>
                      <td>
                        <span className="purchase-count">{customer.total_purchases}</span>
                      </td>
                      <td>{formatCurrency(customer.total_spent)}</td>
                      <td>{formatCurrency(customer.average_purchase_value)}</td>
                      <td>{customer.first_purchase ? new Date(customer.first_purchase).toLocaleDateString() : 'N/A'}</td>
                      <td>{customer.last_purchase ? new Date(customer.last_purchase).toLocaleDateString() : 'N/A'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Stores Tab */}
      {activeTab === 'stores' && (
        <div className="tab-content">
          <h3>🏪 Supermarket Performance Comparison</h3>
          {supermarketComparison.length === 0 ? (
            <div className="no-data">No store data available yet.</div>
          ) : (
            <>
              <div className="stores-grid">
                {supermarketComparison.map((store, index) => (
                  <div key={store.supermarket_id} className="store-card">
                    <div className="store-header">
                      <span className="store-rank">#{index + 1}</span>
                      <h4>{store.supermarket_name}</h4>
                      <span className="store-id">{store.external_id}</span>
                    </div>
                    <div className="store-stats">
                      <div className="store-stat">
                        <span className="stat-label">Revenue</span>
                        <span className="stat-value">{formatCurrency(store.total_revenue)}</span>
                      </div>
                      <div className="store-stat">
                        <span className="stat-label">Transactions</span>
                        <span className="stat-value">{store.total_transactions}</span>
                      </div>
                      <div className="store-stat">
                        <span className="stat-label">Items Sold</span>
                        <span className="stat-value">{store.total_items_sold}</span>
                      </div>
                      <div className="store-stat">
                        <span className="stat-label">Avg. Transaction</span>
                        <span className="stat-value">{formatCurrency(store.average_transaction_value)}</span>
                      </div>
                      <div className="store-stat">
                        <span className="stat-label">Unique Customers</span>
                        <span className="stat-value">{store.unique_customers}</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              <div className="stores-table">
                <table>
                  <thead>
                    <tr>
                      <th>Store</th>
                      <th>Revenue</th>
                      <th>Transactions</th>
                      <th>Items Sold</th>
                      <th>Avg. Transaction</th>
                      <th>Customers</th>
                    </tr>
                  </thead>
                  <tbody>
                    {supermarketComparison.map((store) => (
                      <tr key={store.supermarket_id}>
                        <td>
                          <strong>{store.supermarket_name}</strong>
                          <br />
                          <span className="store-code">{store.external_id}</span>
                        </td>
                        <td>{formatCurrency(store.total_revenue)}</td>
                        <td>{store.total_transactions}</td>
                        <td>{store.total_items_sold}</td>
                        <td>{formatCurrency(store.average_transaction_value)}</td>
                        <td>{store.unique_customers}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}

export default Analytics;
