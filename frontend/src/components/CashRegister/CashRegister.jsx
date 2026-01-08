import { useState, useEffect, useCallback } from 'react';
import { supermarketService, productService, customerService, purchaseService } from '../../services/api';
import './CashRegister.css';

function CashRegister() {
  // State for data
  const [supermarkets, setSupermarkets] = useState([]);
  const [products, setProducts] = useState([]);
  const [customers, setCustomers] = useState([]);

  // State for selections
  const [selectedSupermarket, setSelectedSupermarket] = useState('');
  const [selectedCustomer, setSelectedCustomer] = useState('');
  const [isNewCustomer, setIsNewCustomer] = useState(true);
  const [cart, setCart] = useState([]);

  // State for new customer form
  const [newCustomerData, setNewCustomerData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
  });

  // State for UI
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [lastPurchase, setLastPurchase] = useState(null);
  const [showReceipt, setShowReceipt] = useState(false);

  // Load initial data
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

  useEffect(() => {
    loadData();
  }, [loadData]);

  // Add product to cart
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

  // Remove product from cart
  const removeFromCart = (productId) => {
    setCart(prevCart => prevCart.filter(item => item.product_id !== productId));
  };

  // Update quantity
  const updateQuantity = (productId, quantity) => {
    if (quantity < 1) return;
    setCart(prevCart =>
      prevCart.map(item =>
        item.product_id === productId ? { ...item, quantity } : item
      )
    );
  };

  // Calculate total
  const calculateTotal = () => {
    return cart.reduce((sum, item) => sum + (item.unit_price * item.quantity), 0);
  };

  // Handle checkout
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

  // Close receipt and reset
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
