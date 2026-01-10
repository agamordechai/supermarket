/**
 * CashRegister Component - Point of Sale (POS) Interface
 */

import { useState, useEffect, useCallback } from 'react';
import { supermarketService, productService, customerService, purchaseService } from '../services/api';
import './CashRegister.css';

function CashRegister() {
  const [supermarkets, setSupermarkets] = useState([]);
  const [products, setProducts] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [selectedSupermarket, setSelectedSupermarket] = useState('');
  const [selectedCustomer, setSelectedCustomer] = useState('');
  const [isNewCustomer, setIsNewCustomer] = useState(true);
  const [cart, setCart] = useState([]);
  const [newCustomerData, setNewCustomerData] = useState({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [lastPurchase, setLastPurchase] = useState(null);
  const [showReceipt, setShowReceipt] = useState(false);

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

  const toggleCartItem = (product) => {
    setCart(prevCart => {
      const existingItem = prevCart.find(item => item.product_id === product.id);
      if (existingItem) {
        return prevCart.filter(item => item.product_id !== product.id);
      }
      return [...prevCart, {
        product_id: product.id,
        product_name: product.product_name,
        unit_price: parseFloat(product.unit_price),
        quantity: 1,
      }];
    });
  };

  const removeFromCart = (productId) => {
    setCart(prevCart => prevCart.filter(item => item.product_id !== productId));
  };

  const calculateTotal = () => {
    return cart.reduce((sum, item) => sum + item.unit_price, 0);
  };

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
        const customerRes = await customerService.create({
          first_name: newCustomerData.first_name || null,
          last_name: newCustomerData.last_name || null,
          email: newCustomerData.email || null,
          phone: newCustomerData.phone || null,
        });
        customerId = customerRes.data.id;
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
      setCart([]);
      setIsNewCustomer(true);
      setSelectedCustomer('');
      setNewCustomerData({ first_name: '', last_name: '', email: '', phone: '' });
    } catch (err) {
      setError('Failed to complete purchase. Please try again.');
      console.error('Error creating purchase:', err);
    } finally {
      setSubmitting(false);
    }
  };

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
        <div className="products-section">
          <h3>🛒 Products</h3>
          <div className="products-grid">
            {products.map(product => (
              <div
                key={product.id}
                className={`product-card ${cart.some(item => item.product_id === product.id) ? 'in-cart' : ''}`}
                onClick={() => toggleCartItem(product)}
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
        <div className="checkout-section">
          <div className="form-group">
            <label>🏪 Supermarket</label>
            <select value={selectedSupermarket} onChange={(e) => setSelectedSupermarket(e.target.value)}>
              <option value="">Select a store...</option>
              {supermarkets.map(store => (
                <option key={store.id} value={store.id}>
                  {store.name} ({store.supermarket_id})
                </option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label>👤 Customer</label>
            <div className="customer-toggle">
              <button className={isNewCustomer ? 'active' : ''} onClick={() => setIsNewCustomer(true)}>
                New Customer
              </button>
              <button className={!isNewCustomer ? 'active' : ''} onClick={() => setIsNewCustomer(false)}>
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
              <select value={selectedCustomer} onChange={(e) => setSelectedCustomer(e.target.value)}>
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
                        <button className="remove-btn" onClick={() => removeFromCart(item.product_id)}>🗑️</button>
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
          <button
            className="checkout-btn"
            onClick={handleCheckout}
            disabled={submitting || cart.length === 0 || !selectedSupermarket || (isNewCustomer && (!newCustomerData.first_name.trim() || !newCustomerData.last_name.trim())) || (!isNewCustomer && !selectedCustomer)}
          >
            {submitting ? 'Processing...' : `Complete Purchase ($${calculateTotal().toFixed(2)})`}
          </button>
        </div>
      </div>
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

