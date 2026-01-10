/**
 * App Component - Cash Register Application
 *
 * Root component for the iCash Cash Register application.
 * Provides the cash register transaction interface.
 *
 * @component
 */

import CashRegister from './components/CashRegister'
import './App.css'

function App() {
  return (
    <div className="app">
      {/* Application Header */}
      <header className="app-header">
        <div className="logo">
          <span className="logo-icon">🛒</span>
          <h1>iCash</h1>
          <span className="tagline">Cash Register</span>
        </div>
      </header>

      {/* Main Content Area */}
      <main>
        <CashRegister />
      </main>

      {/* Application Footer */}
      <footer className="app-footer">
        <p>© 2026 iCash - Cash Register System</p>
      </footer>
    </div>
  )
}

export default App

