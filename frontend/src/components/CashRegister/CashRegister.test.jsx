/**
 * Tests for the CashRegister component
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import CashRegister from './CashRegister';
import { supermarketService, productService, customerService, purchaseService } from '../../services/api';
import { mockSupermarkets, mockProducts, mockCustomers, mockPurchaseResponse, mockNewCustomer } from '../../test/mocks';

// Mock the API services
vi.mock('../../services/api', () => ({
  supermarketService: {
    getAll: vi.fn(),
  },
  productService: {
    getAll: vi.fn(),
  },
  customerService: {
    getAll: vi.fn(),
    createNew: vi.fn(),
  },
  purchaseService: {
    create: vi.fn(),
  },
}));

describe('CashRegister Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();

    // Setup default mock responses
    supermarketService.getAll.mockResolvedValue({
      data: { items: mockSupermarkets, total: mockSupermarkets.length },
    });
    productService.getAll.mockResolvedValue({
      data: { items: mockProducts, total: mockProducts.length },
    });
    customerService.getAll.mockResolvedValue({
      data: { items: mockCustomers, total: mockCustomers.length },
    });
    customerService.createNew.mockResolvedValue({ data: mockNewCustomer });
    purchaseService.create.mockResolvedValue({ data: mockPurchaseResponse });
  });

  it('should render loading state initially', () => {
    render(<CashRegister />);
    expect(screen.getByText(/Loading/i)).toBeInTheDocument();
  });

  it('should render cash register after loading', async () => {
    render(<CashRegister />);

    await waitFor(() => {
      expect(screen.getByText('💰 Cash Register')).toBeInTheDocument();
    });
  });

  it('should display products', async () => {
    render(<CashRegister />);

    await waitFor(() => {
      expect(screen.getByText('milk')).toBeInTheDocument();
      expect(screen.getByText('bread')).toBeInTheDocument();
      expect(screen.getByText('eggs')).toBeInTheDocument();
    });
  });

  it('should display supermarket dropdown', async () => {
    render(<CashRegister />);

    await waitFor(() => {
      expect(screen.getByText(/Supermarket Downtown/i)).toBeInTheDocument();
    });
  });

  it('should show empty cart message initially', async () => {
    render(<CashRegister />);

    await waitFor(() => {
      expect(screen.getByText('Cart is empty')).toBeInTheDocument();
    });
  });

  it('should add product to cart when clicked', async () => {
    const user = userEvent.setup();
    render(<CashRegister />);

    await waitFor(() => {
      expect(screen.getByText('milk')).toBeInTheDocument();
    });

    // Click on milk product
    const milkCard = screen.getByText('milk').closest('.product-card');
    await user.click(milkCard);

    // Cart should no longer be empty
    await waitFor(() => {
      expect(screen.queryByText('Cart is empty')).not.toBeInTheDocument();
    });
  });

  it('should display customer toggle buttons', async () => {
    render(<CashRegister />);

    await waitFor(() => {
      expect(screen.getByText('New Customer')).toBeInTheDocument();
      expect(screen.getByText('Existing Customer')).toBeInTheDocument();
    });
  });

  it('should show error on API failure', async () => {
    supermarketService.getAll.mockRejectedValue(new Error('Network error'));

    render(<CashRegister />);

    await waitFor(() => {
      expect(screen.getByText(/Failed to load data/i)).toBeInTheDocument();
    });
  });

  it('should have a checkout button', async () => {
    render(<CashRegister />);

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Complete Purchase/i })).toBeInTheDocument();
    });
  });
});

