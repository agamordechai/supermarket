import { BrowserRouter as Router, Routes, Route, NavLink } from 'react-router-dom'
import CashRegister from './components/CashRegister'
import Analytics from './components/Analytics'
import './App.css'

function App() {
  return (
    <Router>
      <div className="app">
        <header className="app-header">
          <div className="logo">
            <span className="logo-icon">🛒</span>
            <h1>iCash</h1>
            <span className="tagline">Supermarket System</span>
          </div>
          <nav>
            <NavLink to="/" className={({ isActive }) => isActive ? 'active' : ''}>
              💰 Cash Register
            </NavLink>
            <NavLink to="/analytics" className={({ isActive }) => isActive ? 'active' : ''}>
              📊 Analytics
            </NavLink>
          </nav>
        </header>
        <main>
          <Routes>
            <Route path="/" element={<CashRegister />} />
            <Route path="/analytics" element={<Analytics />} />
          </Routes>
        </main>
        <footer className="app-footer">
          <p>© 2026 iCash - Supermarket Management System</p>
        </footer>
      </div>
    </Router>
  )
}

export default App

