/**
 * CashRegister Component - Point of Sale (POS) Interface
 *
 * Complete cash register transaction interface for processing customer purchases.
 * Provides product browsing, cart management, customer selection, and checkout functionality.
 *
 * Features:
 * - Product catalog with grid view and click-to-add functionality
 * - Shopping cart with quantity management and item removal
 * - Customer selection (existing or new customer)
 * - Store/supermarket selection
 * - Real-time total calculation
 * - Receipt display after successful checkout
 * - Error handling and retry functionality
 *
 * State Management:
 * - Data State: supermarkets, products, customers (loaded from backend)
 * - Selection State: selectedSupermarket, selectedCustomer, isNewCustomer
 * - Cart State: cart items with product, quantity, and price info
 * - Form State: newCustomerData for creating new customers
 * - UI State: loading, error, submitting, receipt display
 *
 * API Integration:
 * - supermarketService.getAll() - Load store list
 * - productService.getAll() - Load product catalog
 * - customerService.getAll() - Load customer list
 * - customerService.create() - Create new customer
 * - purchaseService.create() - Process purchase transaction
 *
 * @component
 * @example
 * import CashRegister from './components/CashRegister';
 *
 * function App() {
 *   return <CashRegister />;
 * }
 *
 * @returns {React.ReactElement} Cash register interface with product grid and checkout
 */

import { useState, useEffect, useCallback } from 'react';
import { supermarketService, productService, customerService, purchaseService } from '../../services/api';
import './CashRegister.css';

/**
 * Main CashRegister component
 *
 * @function
 * @returns {React.ReactElement} Complete cash register interface
 */
function CashRegister() {
  // ============================================
  // Data State
  // ============================================

  /** @type {[Array, Function]} List of available supermarkets */
  const [supermarkets, setSupermarkets] = useState([]);

  /** @type {[Array, Function]} List of available products */
  const [products, setProducts] = useState([]);

  /** @type {[Array, Function]} List of customers */
  const [customers, setCustomers] = useState([]);

  // ============================================
  // Selection State
  // ============================================

  /** @type {[string, Function]} Currently selected supermarket ID */
  const [selectedSupermarket, setSelectedSupermarket] = useState('');

  /** @type {[string, Function]} Currently selected customer ID */
  const [selectedCustomer, setSelectedCustomer] = useState('');

  /** @type {[boolean, Function]} Whether creating a new customer or selecting existing */
  const [isNewCustomer, setIsNewCustomer] = useState(true);

  // ============================================
  // Cart State
  // ============================================

  /**
   * Shopping cart items
   * @type {[Array<{product_id: number, product_name: string, unit_price: number, quantity: number}>, Function]}
   */
  const [cart, setCart] = useState([]);

  // ============================================
  // New Customer Form State
  // ============================================

  /**
   * Form data for new customer creation
   * @type {[Object, Function]} Customer form data (first_name, last_name, email, phone)
   */
  const [newCustomerData, setNewCustomerData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
  });

  // ============================================
  // UI State
  // ============================================

  /** @type {[boolean, Function]} Whether data is being loaded */
  const [loading, setLoading] = useState(true);

  /** @type {[string|null, Function]} Error message if any operation fails */
  const [error, setError] = useState(null);

  /** @type {[boolean, Function]} Whether purchase is being processed */
  const [submitting, setSubmitting] = useState(false);

  /** @type {[Object|null, Function]} Last completed purchase (for receipt display) */
  const [lastPurchase, setLastPurchase] = useState(null);

  /** @type {[boolean, Function]} Whether to show receipt modal */
  const [showReceipt, setShowReceipt] = useState(false);

  /**
   * Load initial data from backend services
   * Fetches supermarkets, products, and customers in parallel
   * Sets default supermarket if available
   *
   * @async
   * @function
   * @returns {Promise<void>}
   */
  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);

      const [supermarketsRes, productsRes, customersRes] = await Promise.all([
        supermarketService.getAll(),
        productService.getAll(),
        customerService.getAll(),
      ]);

      setSupermarkets(supermarketsRes.data.items || []);
      setProducts(productsRes.data.items || []);
      setCustomers(customersRes.data.items || []);

      // Set default supermarket if available
      if (supermarketsRes.data.items?.length > 0) {
        setSelectedSupermarket(supermarketsRes.data.items[0].id.toString());
      }
    } catch (err) {
      setError('Failed to load data. Please check if the services are running.');
      console.error('Error loading data:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  /**
   * Load data on component mount
   */
  useEffect(() => {
    loadData();
  }, [loadData]);

  /**
   * Add product to shopping cart
   * Creates a new cart item with product details and initial quantity of 1
   * Products already in cart are not added again
   *
   * @function
   * @param {Object} product - Product to add
   * @param {number} product.id - Product ID
   * @param {string} product.product_name - Product name
   * @param {number} product.unit_price - Product unit price
   * @returns {void}
   */
  const addToCart = (product) => {
    setCart(prevCart => {
      const existingItem = prevCart.find(item => item.product_id === product.id);
      if (existingItem) {
        // Already in cart - don't add again (limit 1 per product)
        return prevCart;
      }
      return [...prevCart, {
        product_id: product.id,
        product_name: product.product_name,
        unit_price: parseFloat(product.unit_price),
        quantity: 1,
      }];
    });
  };

  /**
   * Remove product from shopping cart
   *
   * @function
   * @param {number} productId - ID of product to remove
   * @returns {void}
   */
  const removeFromCart = (productId) => {
    setCart(prevCart => prevCart.filter(item => item.product_id !== productId));
  };

  /**
   * Update quantity of cart item
   * Does not allow quantities less than 1
   *
   * @function
   * @param {number} productId - ID of product to update
   * @param {number} quantity - New quantity
   * @returns {void}
   */
  const updateQuantity = (productId, quantity) => {
    if (quantity < 1) return;
    setCart(prevCart =>
      prevCart.map(item =>
        item.product_id === productId ? { ...item, quantity } : item
      )
    );
  };

  /**
   * Calculate total cart value
   * Sums unit_price * quantity for all items
   *
   * @function
   * @returns {number} Total cart value
   */
  const calculateTotal = () => {
    return cart.reduce((sum, item) => sum + (item.unit_price * item.quantity), 0);
  };

  /**
   * Handle purchase checkout
   *
   * Process:
   * 1. Validate supermarket and cart not empty
   * 2. Handle customer (create new or use existing)
   * 3. Create purchase transaction with items
   * 4. Display receipt
   * 5. Clear cart and reset form
   *
   * @async
   * @function
   * @returns {Promise<void>}
   */
  const handleCheckout = async () => {
    if (!selectedSupermarket) {
      alert('Please select a supermarket');
      return;
    }
    if (cart.length === 0) {
      alert('Cart is empty');
      return;
    }

    try {
      setSubmitting(true);
      setError(null);

      let customerId;

      if (isNewCustomer) {
        // Create new customer with form data
        const customerRes = await customerService.create({
          first_name: newCustomerData.first_name || null,
          last_name: newCustomerData.last_name || null,
          email: newCustomerData.email || null,
          phone: newCustomerData.phone || null,
        });
        customerId = customerRes.data.id;
        // Refresh customers list
        const customersRes = await customerService.getAll();
        setCustomers(customersRes.data.items || []);
      } else {
        if (!selectedCustomer) {
          alert('Please select a customer or create a new one');
          setSubmitting(false);
          return;
        }
        customerId = parseInt(selectedCustomer);
      }

      // Create purchase
      const purchaseData = {
        supermarket_id: parseInt(selectedSupermarket),
        customer_id: customerId,
        items: cart.map(item => ({
          product_id: item.product_id,
          quantity: item.quantity,
        })),
      };

      const purchaseRes = await purchaseService.create(purchaseData);
      setLastPurchase(purchaseRes.data);
      setShowReceipt(true);

      // Clear cart
      setCart([]);
      setIsNewCustomer(true);
      setSelectedCustomer('');
      setNewCustomerData({
        first_name: '',
        last_name: '',
        email: '',
        phone: '',
      });

    } catch (err) {
      setError('Failed to complete purchase. Please try again.');
      console.error('Error creating purchase:', err);
    } finally {
      setSubmitting(false);
    }
  };

  /**
   * Close receipt modal and reset
   *
   * @function
   * @returns {void}
   */
  const closeReceipt = () => {
    setShowReceipt(false);
    setLastPurchase(null);
  };

  if (loading) {
    return (
      <div className="cash-register">
        <div className="loading">Loading cash register...</div>
      </div>
    );
  }

  return (
    <div className="cash-register">
      <h2>💰 Cash Register</h2>

      {error && (
        <div className="error-message">
          {error}
          <button onClick={loadData}>Retry</button>
        </div>
      )}

      <div className="register-layout">
        {/* Left side - Products */}
        <div className="products-section">
          <h3>🛒 Products</h3>
          <div className="products-grid">
            {products.map(product => (
              <div
                key={product.id}
                className={`product-card ${cart.some(item => item.product_id === product.id) ? 'in-cart' : ''}`}
                onClick={() => addToCart(product)}
              >
                <div className="product-name">{product.product_name}</div>
                <div className="product-price">${parseFloat(product.unit_price).toFixed(2)}</div>
                {cart.some(item => item.product_id === product.id) && (
                  <div className="in-cart-badge">✓ In Cart</div>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Right side - Cart and Checkout */}
        <div className="checkout-section">
          {/* Store Selection */}
          <div className="form-group">
            <label>🏪 Supermarket</label>
            <select
              value={selectedSupermarket}
              onChange={(e) => setSelectedSupermarket(e.target.value)}
            >
              <option value="">Select a store...</option>
              {supermarkets.map(store => (
                <option key={store.id} value={store.id}>
                  {store.name} ({store.supermarket_id})
                </option>
              ))}
            </select>
          </div>

          {/* Customer Selection */}
          <div className="form-group">
            <label>👤 Customer</label>
            <div className="customer-toggle">
              <button
                className={isNewCustomer ? 'active' : ''}
                onClick={() => setIsNewCustomer(true)}
              >
                New Customer
              </button>
              <button
                className={!isNewCustomer ? 'active' : ''}
                onClick={() => setIsNewCustomer(false)}
              >
                Existing Customer
              </button>
            </div>
            {isNewCustomer && (
              <div className="new-customer-form">
                <div className="form-row">
                  <input
                    type="text"
                    placeholder="First Name"
                    value={newCustomerData.first_name}
                    onChange={(e) => setNewCustomerData(prev => ({ ...prev, first_name: e.target.value }))}
                  />
                  <input
                    type="text"
                    placeholder="Last Name"
                    value={newCustomerData.last_name}
                    onChange={(e) => setNewCustomerData(prev => ({ ...prev, last_name: e.target.value }))}
                  />
                </div>
                <div className="form-row">
                  <input
                    type="email"
                    placeholder="Email (optional)"
                    value={newCustomerData.email}
                    onChange={(e) => setNewCustomerData(prev => ({ ...prev, email: e.target.value }))}
                  />
                  <input
                    type="tel"
                    placeholder="Phone (optional)"
                    value={newCustomerData.phone}
                    onChange={(e) => setNewCustomerData(prev => ({ ...prev, phone: e.target.value }))}
                  />
                </div>
              </div>
            )}
            {!isNewCustomer && (
              <select
                value={selectedCustomer}
                onChange={(e) => setSelectedCustomer(e.target.value)}
              >
                <option value="">Select a customer...</option>
                {customers.map(customer => (
                  <option key={customer.id} value={customer.id}>
                    {customer.first_name || customer.last_name
                      ? `${customer.first_name || ''} ${customer.last_name || ''}`.trim()
                      : 'Anonymous'} (ID: {customer.user_id.substring(0, 8)}...)
                  </option>
                ))}
              </select>
            )}
          </div>

          {/* Shopping Cart */}
          <div className="cart-section">
            <h3>🧾 Cart ({cart.length} items)</h3>
            {cart.length === 0 ? (
              <div className="empty-cart">
                <p>Cart is empty</p>
                <p className="hint">Click on products to add them</p>
              </div>
            ) : (
              <>
                <div className="cart-items">
                  {cart.map(item => (
                    <div key={item.product_id} className="cart-item">
                      <div className="item-info">
                        <span className="item-name">{item.product_name}</span>
                        <span className="item-price">${item.unit_price.toFixed(2)}</span>
                      </div>
                      <div className="item-controls">
                        <button onClick={() => updateQuantity(item.product_id, item.quantity - 1)}>-</button>
                        <span className="quantity">{item.quantity}</span>
                        <button onClick={() => updateQuantity(item.product_id, item.quantity + 1)}>+</button>
                        <button className="remove-btn" onClick={() => removeFromCart(item.product_id)}>🗑️</button>
                      </div>
                      <div className="item-subtotal">
                        ${(item.unit_price * item.quantity).toFixed(2)}
                      </div>
                    </div>
                  ))}
                </div>
                <div className="cart-total">
                  <span>Total:</span>
                  <span className="total-amount">${calculateTotal().toFixed(2)}</span>
                </div>
              </>
            )}
          </div>

          {/* Checkout Button */}
          <button
            className="checkout-btn"
            onClick={handleCheckout}
            disabled={submitting || cart.length === 0}
          >
            {submitting ? 'Processing...' : `Complete Purchase ($${calculateTotal().toFixed(2)})`}
          </button>
        </div>
      </div>

      {/* Receipt Modal */}
      {showReceipt && lastPurchase && (
        <div className="receipt-overlay" onClick={closeReceipt}>
          <div className="receipt" onClick={(e) => e.stopPropagation()}>
            <h3>🧾 Receipt</h3>
            <div className="receipt-header">
              <p><strong>Transaction ID:</strong> #{lastPurchase.id}</p>
              <p><strong>Date:</strong> {new Date(lastPurchase.timestamp).toLocaleString()}</p>
              <p><strong>Store:</strong> {supermarkets.find(s => s.id === lastPurchase.supermarket_id)?.name}</p>
            </div>
            <div className="receipt-items">
              {lastPurchase.items?.map((item, idx) => (
                <div key={idx} className="receipt-item">
                  <span>{item.product_name} x{item.quantity}</span>
                  <span>${parseFloat(item.subtotal).toFixed(2)}</span>
                </div>
              ))}
            </div>
            <div className="receipt-total">
              <span>Total:</span>
              <span>${parseFloat(lastPurchase.total_amount).toFixed(2)}</span>
            </div>
            <button className="close-receipt-btn" onClick={closeReceipt}>
              Close Receipt
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default CashRegister;
