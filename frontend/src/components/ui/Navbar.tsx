import { useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import { Leaf, Sun, Moon, Menu, X, Wind } from 'lucide-react'
import { useTheme } from '../../context/ThemeContext'
import clsx from 'clsx'

const NAV_LINKS = [
  { to: '/', label: 'Dashboard', exact: true },
  { to: '/forecast', label: 'Forecast' },
  { to: '/comparison', label: 'Model Comparison' },
  { to: '/analytics', label: 'Analytics' },
  { to: '/dataset', label: 'Dataset' },
  { to: '/about', label: 'About' },
]

export default function Navbar() {
  const { toggleTheme, isDark } = useTheme()
  const [mobileOpen, setMobileOpen] = useState(false)
  const location = useLocation()

  return (
    <header className="fixed top-0 left-0 right-0 z-50 glass-nav">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <NavLink
            to="/"
            className="flex items-center gap-2 group"
            onClick={() => setMobileOpen(false)}
          >
            <div className="relative flex items-center justify-center w-8 h-8 rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 shadow-glow-indigo group-hover:scale-110 transition-transform duration-200">
              <Leaf size={16} className="text-white" />
            </div>
            <div className="flex flex-col">
              <span className="text-sm font-bold leading-none gradient-text">
                Bangalore AQI
              </span>
              <span className="text-[10px] leading-none" style={{ color: 'var(--text-muted)' }}>
                Forecasting Platform
              </span>
            </div>
          </NavLink>

          {/* Desktop Nav */}
          <nav className="hidden lg:flex items-center gap-1">
            {NAV_LINKS.map(({ to, label, exact }) => (
              <NavLink
                key={to}
                to={to}
                end={exact}
                className={({ isActive }) =>
                  clsx(
                    'relative px-3 py-1.5 text-sm font-medium rounded-lg transition-all duration-200',
                    isActive
                      ? 'text-indigo-400 bg-indigo-500/10'
                      : 'text-gray-400 hover:text-gray-200 hover:bg-white/5 dark:hover:bg-white/5'
                  )
                }
              >
                {({ isActive }) => (
                  <>
                    {label}
                    {isActive && (
                      <span className="absolute bottom-0 left-1/2 -translate-x-1/2 w-4/5 h-0.5 bg-gradient-to-r from-indigo-500 to-violet-500 rounded-full" />
                    )}
                  </>
                )}
              </NavLink>
            ))}
          </nav>

          {/* Right controls */}
          <div className="flex items-center gap-2">
            {/* Theme Toggle */}
            <button
              onClick={toggleTheme}
              className={clsx(
                'flex items-center justify-center w-9 h-9 rounded-xl transition-all duration-200',
                'hover:bg-white/10 dark:hover:bg-white/10',
                isDark ? 'text-amber-400' : 'text-indigo-500'
              )}
              aria-label="Toggle theme"
            >
              {isDark ? <Sun size={18} /> : <Moon size={18} />}
            </button>

            {/* AQI live indicator */}
            <div className="hidden sm:flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/20">
              <Wind size={12} className="text-emerald-400" />
              <span className="text-xs font-medium text-emerald-400">Live</span>
            </div>

            {/* Mobile hamburger */}
            <button
              onClick={() => setMobileOpen((prev) => !prev)}
              className="lg:hidden flex items-center justify-center w-9 h-9 rounded-xl hover:bg-white/10 transition-colors"
              style={{ color: 'var(--text-secondary)' }}
              aria-label="Toggle menu"
            >
              {mobileOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu */}
      <div
        className={clsx(
          'lg:hidden overflow-hidden transition-all duration-300',
          mobileOpen ? 'max-h-96 opacity-100' : 'max-h-0 opacity-0'
        )}
      >
        <div
          className="px-4 py-3 space-y-1 border-t"
          style={{ borderColor: 'var(--border-color)', background: 'var(--bg-card)' }}
        >
          {NAV_LINKS.map(({ to, label, exact }) => {
            const isActive = exact
              ? location.pathname === to
              : location.pathname.startsWith(to) && (to !== '/' || location.pathname === '/')

            return (
              <NavLink
                key={to}
                to={to}
                end={exact}
                onClick={() => setMobileOpen(false)}
                className={clsx(
                  'flex items-center px-4 py-2.5 rounded-xl text-sm font-medium transition-all duration-200',
                  isActive
                    ? 'bg-indigo-500/15 text-indigo-400 border border-indigo-500/20'
                    : 'hover:bg-white/5 border border-transparent'
                )}
                style={{ color: isActive ? undefined : 'var(--text-secondary)' }}
              >
                {label}
              </NavLink>
            )
          })}
        </div>
      </div>
    </header>
  )
}
