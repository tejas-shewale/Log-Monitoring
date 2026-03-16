
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar'
import Dashboard from './pages/Dashboard'
import ApplicationDetails from './pages/ApplicationDetails'

function App() {
  return (
    <Router>
      <Navbar />
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/application/:appName" element={<ApplicationDetails />} />
      </Routes>
    </Router>
  )
}

export default App
