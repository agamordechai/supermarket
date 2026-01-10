/**
 * App Component - Analytics Dashboard Application
 *
 * Root component for the iCash Analytics Dashboard.
 * Provides business intelligence and analytics interface.
 *
 * @component
 */

import Analytics from './components/Analytics'
import './App.css'

function App() {
  return (
    <div className="app">
      {/* Application Header */}
      <header className="app-header">
        <div className="logo">
          <span className="logo-icon">📊</span>
          <h1>iCash</h1>
          <span className="tagline">Analytics Dashboard</span>
        </div>
      </header>

      {/* Main Content Area */}
      <main>
        <Analytics />
      </main>

      {/* Application Footer */}
      <footer className="app-footer">
        <p>© 2026 iCash - Analytics Dashboard</p>
      </footer>
    </div>
  )
}

export default App

