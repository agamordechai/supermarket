/**
 * App Component - Main Application Shell
 *
 * Root component for the iCash supermarket management application. Provides the main
 * application layout with navigation between Cash Register and Analytics modules.
 *
 * Layout:
 * - Header: Logo, application title, and main navigation
 * - Main: Route-based content area
 * - Footer: Copyright information
 *
 * Routes:
 * - /          - CashRegister component (Cash register transaction interface)
 * - /analytics - Analytics component (Business intelligence dashboard)
 *
 * @component
 * @example
 * import App from './App';
 *
 * export default App;
 *
 * @returns {React.ReactElement} The main application shell with routing
 */

import { BrowserRouter as Router, Routes, Route, NavLink } from 'react-router-dom'
import CashRegister from './components/CashRegister'
import Analytics from './components/Analytics'
import './App.css'

/**
 * Main App component
 * @function
 * @returns {React.ReactElement} Application shell with navigation and routes
 */
function App() {
  return (
    <Router>
      <div className="app">
        {/* Application Header */}
        <header className="app-header">
          <div className="logo">
            <span className="logo-icon">🛒</span>
            <h1>iCash</h1>
            <span className="tagline">Supermarket System</span>
          </div>

          {/* Main Navigation */}
          <nav>
            {/* Cash Register Navigation Link */}
            <NavLink to="/" className={({ isActive }) => isActive ? 'active' : ''}>
              💰 Cash Register
            </NavLink>

            {/* Analytics Navigation Link */}
            <NavLink to="/analytics" className={({ isActive }) => isActive ? 'active' : ''}>
              📊 Analytics
            </NavLink>
          </nav>
        </header>

        {/* Main Content Area */}
        <main>
          <Routes>
            {/* Cash Register Route */}
            <Route path="/" element={<CashRegister />} />

            {/* Analytics Route */}
            <Route path="/analytics" element={<Analytics />} />
          </Routes>
        </main>

        {/* Application Footer */}
        <footer className="app-footer">
          <p>© 2026 iCash - Supermarket Management System</p>
        </footer>
      </div>
    </Router>
  )
}

export default App

