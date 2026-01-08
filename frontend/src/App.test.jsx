/**
 * Tests for the App component
 */
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import App from './App';

describe('App Component', () => {
  it('should render the app header', () => {
    render(<App />);
    expect(screen.getByText('iCash')).toBeInTheDocument();
  });

  it('should render navigation links', () => {
    render(<App />);
    expect(screen.getByText(/Cash Register/i)).toBeInTheDocument();
    expect(screen.getByText(/Analytics/i)).toBeInTheDocument();
  });

  it('should render the footer', () => {
    render(<App />);
    expect(screen.getByText(/iCash - Supermarket Management System/i)).toBeInTheDocument();
  });

  it('should render the default route (Cash Register)', () => {
    render(<App />);
    // Cash Register component should be rendered by default
    expect(screen.getByText(/Cash Register/i)).toBeInTheDocument();
  });
});

