import { Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { AboutPage } from './pages/AboutPage'
import { AlertsPage } from './pages/AlertsPage'
import { DashboardPage } from './pages/DashboardPage'
import { DataPage } from './pages/DataPage'
import { EvacuationPage } from './pages/EvacuationPage'
import { HistoryPage } from './pages/HistoryPage'
import { MapPage } from './pages/MapPage'
import { PredictionPage } from './pages/PredictionPage'

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/flood-prediction" element={<PredictionPage />} />
        <Route path="/map" element={<MapPage />} />
        <Route path="/evacuation" element={<EvacuationPage />} />
        <Route path="/history" element={<HistoryPage />} />
        <Route path="/data" element={<DataPage />} />
        <Route path="/alerts" element={<AlertsPage />} />
        <Route path="/about" element={<AboutPage />} />
      </Routes>
    </Layout>
  )
}
