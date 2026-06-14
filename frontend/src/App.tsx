import { Routes, Route } from 'react-router-dom'
import { ThemeProvider } from './context/ThemeContext'
import Navbar from './components/ui/Navbar'
import Dashboard from './pages/Dashboard'
import Forecast from './pages/Forecast'
import ModelComparison from './pages/ModelComparison'
import Analytics from './pages/Analytics'
import DatasetExplorer from './pages/DatasetExplorer'
import About from './pages/About'

export default function App() {
  return (
    <ThemeProvider>
      <div className="min-h-screen transition-theme" style={{ background: 'var(--bg-primary)' }}>
        <Navbar />
        <main className="pt-16">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/forecast" element={<Forecast />} />
            <Route path="/comparison" element={<ModelComparison />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/dataset" element={<DatasetExplorer />} />
            <Route path="/about" element={<About />} />
          </Routes>
        </main>
      </div>
    </ThemeProvider>
  )
}
