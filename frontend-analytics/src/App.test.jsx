/**
 * Tests for the Analytics component
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Analytics from './components/Analytics';
import { analyticsService } from './services/api';
import {
  mockDashboard,
  mockTopProducts,
  mockLoyalCustomers,
  mockSupermarketComparison,
  mockBasketMetrics,
} from './test/mocks';

// Mock the API services
vi.mock('./services/api', () => ({
  analyticsService: {
    getDashboard: vi.fn(),
    getTopProducts: vi.fn(),
    getLoyalCustomers: vi.fn(),
    getUniqueCustomersCount: vi.fn(),
    getSupermarketComparison: vi.fn(),
    getBasketMetrics: vi.fn(),
  },
}));

describe('Analytics Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();

    analyticsService.getDashboard.mockResolvedValue({ data: mockDashboard });
    analyticsService.getTopProducts.mockResolvedValue({ data: mockTopProducts });
    analyticsService.getLoyalCustomers.mockResolvedValue({ data: mockLoyalCustomers });
    analyticsService.getUniqueCustomersCount.mockResolvedValue({ data: { unique_customers: 120 } });
    analyticsService.getSupermarketComparison.mockResolvedValue({ data: mockSupermarketComparison });
    analyticsService.getBasketMetrics.mockResolvedValue({ data: mockBasketMetrics });
  });

  it('should render loading state initially', () => {
    render(<Analytics />);
    expect(screen.getByText(/Loading analytics/i)).toBeInTheDocument();
  });

  it('should render analytics dashboard after loading', async () => {
    render(<Analytics />);

    await waitFor(() => {
      expect(screen.getByText('📊 Analytics Dashboard')).toBeInTheDocument();
    });
  });

  it('should display tab navigation', async () => {
    render(<Analytics />);

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Overview/i })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /Top Products/i })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /Customers/i })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /Stores/i })).toBeInTheDocument();
    });
  });

  it('should display today\'s revenue', async () => {
    render(<Analytics />);

    await waitFor(() => {
      expect(screen.getByText("Today's Revenue")).toBeInTheDocument();
      expect(screen.getByText('$150.00')).toBeInTheDocument();
    });
  });

  it('should display transactions count', async () => {
    render(<Analytics />);

    await waitFor(() => {
      expect(screen.getByText("Today's Transactions")).toBeInTheDocument();
      expect(screen.getByText('25')).toBeInTheDocument();
    });
  });

  it('should switch to Top Products tab', async () => {
    const user = userEvent.setup();
    render(<Analytics />);

    await waitFor(() => {
      expect(screen.getByText('📊 Analytics Dashboard')).toBeInTheDocument();
    });

    const productsTab = screen.getByRole('button', { name: /Top Products/i });
    await user.click(productsTab);

    await waitFor(() => {
      expect(screen.getByText(/Top.*Purchased Products/i)).toBeInTheDocument();
    });
  });

  it('should switch to Customers tab', async () => {
    const user = userEvent.setup();
    render(<Analytics />);

    await waitFor(() => {
      expect(screen.getByText('📊 Analytics Dashboard')).toBeInTheDocument();
    });

    const customersTab = screen.getByRole('button', { name: /Customers/i });
    await user.click(customersTab);

    await waitFor(() => {
      expect(screen.getByText('👤 Unique Shoppers')).toBeInTheDocument();
    });
  });

  it('should switch to Stores tab', async () => {
    const user = userEvent.setup();
    render(<Analytics />);

    await waitFor(() => {
      expect(screen.getByText('📊 Analytics Dashboard')).toBeInTheDocument();
    });

    const storesTab = screen.getByRole('button', { name: /Stores/i });
    await user.click(storesTab);

    await waitFor(() => {
      expect(screen.getByText('🏪 Supermarket Performance Comparison')).toBeInTheDocument();
    });
  });

  it('should have a refresh button', async () => {
    render(<Analytics />);

    await waitFor(() => {
      expect(screen.getByText('🔄 Refresh')).toBeInTheDocument();
    });
  });

  it('should show error on API failure', async () => {
    analyticsService.getDashboard.mockRejectedValue(new Error('Network error'));

    render(<Analytics />);

    await waitFor(() => {
      expect(screen.getByText(/Failed to load analytics/i)).toBeInTheDocument();
    });
  });

  it('should display loyal customers count', async () => {
    const user = userEvent.setup();
    render(<Analytics />);

    await waitFor(() => {
      expect(screen.getByText('📊 Analytics Dashboard')).toBeInTheDocument();
    });

    const customersTab = screen.getByRole('button', { name: /Customers/i });
    await user.click(customersTab);

    await waitFor(() => {
      expect(screen.getByText('⭐ Loyal Customers')).toBeInTheDocument();
      expect(screen.getByText('2')).toBeInTheDocument();
    });
  });
});

