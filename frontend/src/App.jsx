import React, { useState } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import DashboardLayout from './layouts/DashboardLayout';
import LandingPage from './pages/LandingPage';
import DashboardPage from './pages/DashboardPage';
import RainfallAnalyticsPage from './pages/RainfallAnalyticsPage';
import GroundwaterAnalyticsPage from './pages/GroundwaterAnalyticsPage';
import ReservoirMonitoringPage from './pages/ReservoirMonitoringPage';
import SatelliteIntelligencePage from './pages/SatelliteIntelligencePage';
import WaterStressMapPage from './pages/WaterStressMapPage';
import DigitalTwinPage from './pages/DigitalTwinPage';
import ModelLaboratoryPage from './pages/ModelLaboratoryPage';
import AboutSourcesPage from './pages/AboutSourcesPage';

export default function App() {
  const [selectedDistrict, setSelectedDistrict] = useState("Hyderabad");

  return (
    <BrowserRouter>
      <Routes>
        {/* Landing Page (Standalone Hero) */}
        <Route path="/" element={<LandingPage />} />

        {/* Dashboard Pages Wrapped in Unified Shell */}
        <Route 
          element={
            <DashboardLayout 
              selectedDistrict={selectedDistrict} 
              onDistrictChange={setSelectedDistrict} 
            />
          }
        >
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/rainfall" element={<RainfallAnalyticsPage />} />
          <Route path="/groundwater" element={<GroundwaterAnalyticsPage />} />
          <Route path="/reservoirs" element={<ReservoirMonitoringPage />} />
          <Route path="/satellite" element={<SatelliteIntelligencePage />} />
          <Route path="/water-stress" element={<WaterStressMapPage />} />
          <Route path="/digital-twin" element={<DigitalTwinPage />} />
          <Route path="/models" element={<ModelLaboratoryPage />} />
          <Route path="/about" element={<AboutSourcesPage />} />
        </Route>

        {/* Catch-all fallback */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
