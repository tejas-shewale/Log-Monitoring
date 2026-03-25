
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar'
import Dashboard from './pages/Dashboard'
import ApplicationDetails from './pages/ApplicationDetails'
import Report from './pages/Report'

function App() {
  return (
    <Router>
      <Navbar />
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/application/:appName" element={<ApplicationDetails />} />
        <Route path="/report/:appName" element={<Report />} />
      </Routes>
    </Router>
  )
}

export default App
