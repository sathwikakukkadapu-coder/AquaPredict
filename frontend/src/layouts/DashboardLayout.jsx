import React, { useState, useEffect } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import { 
  Droplet, LayoutDashboard, CloudRain, Activity, Database, 
  Satellite, AlertTriangle, Cpu, FlaskConical, Info, Menu, X, 
  ChevronRight, MapPin, RefreshCw
} from 'lucide-react';
import { fetchDistricts } from '../services/api';

const NAV_ITEMS = [
  { path: '/dashboard', label: 'Main Dashboard', icon: LayoutDashboard },
  { path: '/rainfall', label: 'Rainfall Analytics', icon: CloudRain },
  { path: '/groundwater', label: 'Groundwater Analytics', icon: Activity },
  { path: '/reservoirs', label: 'Reservoir Monitoring', icon: Database },
  { path: '/satellite', label: 'Satellite Intelligence', icon: Satellite },
  { path: '/water-stress', label: 'Water Stress Map', icon: AlertTriangle },
  { path: '/digital-twin', label: 'Digital Twin Simulator', icon: Cpu },
  { path: '/models', label: 'Model Laboratory', icon: FlaskConical },
  { path: '/about', label: 'About & Data Sources', icon: Info },
];

export default function DashboardLayout({ selectedDistrict, onDistrictChange }) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [districts, setDistricts] = useState([
    "Hyderabad", "Rangareddy", "Medchal-Malkajgiri", "Sangareddy", "Siddipet"
  ]);
  const location = useLocation();

  useEffect(() => {
    fetchDistricts()
      .then(data => {
        if (Array.isArray(data) && data.length > 0) {
          const study = data.filter(d => d.is_study_district).map(d => d.district);
          if (study.length > 0) setDistricts(study);
        }
      })
      .catch(err => console.error("Districts load error:", err));
  }, []);

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-sans">
      {/* Top Header */}
      <header className="bg-navy-900 border-b border-navy-700 text-white sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <button 
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="md:hidden p-2 rounded-md hover:bg-navy-800 text-slate-300"
            >
              {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
            <NavLink to="/" className="flex items-center space-x-2">
              <div className="w-9 h-9 rounded-lg bg-gradient-to-tr from-cyan-500 to-blue-600 flex items-center justify-center shadow-md">
                <Droplet className="text-white fill-white" size={20} />
              </div>
              <div>
                <span className="text-xl font-bold tracking-tight text-white">Aqua<span className="text-cyan-400">Predict</span></span>
                <span className="hidden sm:inline-block ml-2 text-xs font-semibold px-2 py-0.5 rounded bg-blue-950 text-cyan-300 border border-cyan-800/50">
                  ISRO-NRSC 2026
                </span>
              </div>
            </NavLink>
          </div>

          {/* Right Controls: District Selector & Status */}
          <div className="flex items-center space-x-4">
            <div className="flex items-center bg-navy-800 border border-navy-700 rounded-lg px-2.5 py-1.5 shadow-inner">
              <MapPin size={16} className="text-cyan-400 mr-2 shrink-0" />
              <span className="text-xs text-slate-400 mr-2 hidden sm:inline">Study District:</span>
              <select 
                value={selectedDistrict}
                onChange={(e) => onDistrictChange(e.target.value)}
                className="bg-transparent text-sm font-semibold text-white focus:outline-none cursor-pointer"
              >
                {districts.map(d => (
                  <option key={d} value={d} className="bg-navy-900 text-white">
                    {d}
                  </option>
                ))}
              </select>
            </div>

            <div className="hidden lg:flex items-center space-x-2 text-xs text-emerald-400 bg-emerald-950/60 border border-emerald-800/40 px-2.5 py-1.5 rounded-full">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
              <span>Telemetry Connected</span>
            </div>
          </div>
        </div>
      </header>

      <div className="flex-1 flex max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 gap-6">
        {/* Sidebar Navigation */}
        <aside className={`
          fixed md:static inset-y-0 left-0 z-40 w-64 bg-white md:bg-transparent p-4 md:p-0 
          shadow-xl md:shadow-none transition-transform duration-200 ease-in-out border-r md:border-none border-slate-200
          ${sidebarOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0'}
        `}>
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-3 space-y-1">
            <div className="px-3 py-2 text-xs font-bold uppercase tracking-wider text-slate-600">
              Navigation
            </div>
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  onClick={() => setSidebarOpen(false)}
                  className={({ isActive }) => `
                    flex items-center justify-between px-3 py-2.5 rounded-lg text-sm font-medium transition-colors
                    ${isActive 
                      ? 'bg-blue-50 text-blue-700 font-semibold shadow-xs' 
                      : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'}
                  `}
                >
                  <div className="flex items-center space-x-3">
                    <Icon size={18} className={location.pathname === item.path ? 'text-blue-600' : 'text-slate-400'} />
                    <span>{item.label}</span>
                  </div>
                  {location.pathname === item.path && (
                    <ChevronRight size={14} className="text-blue-500" />
                  )}
                </NavLink>
              );
            })}
          </div>

          {/* Quick Context Card */}
          <div className="mt-4 p-4 rounded-xl bg-gradient-to-br from-navy-900 to-navy-800 text-white text-xs shadow-sm space-y-2">
            <div className="font-semibold text-cyan-300 flex items-center justify-between">
              <span>Study Scope</span>
              <span className="bg-cyan-950 text-cyan-300 px-1.5 py-0.5 rounded text-[10px] border border-cyan-800/40">Telangana</span>
            </div>
            <p className="text-slate-300 leading-relaxed">
              Evaluating groundwater depletion, rainfall anomalies, and reservoir storage across 5 priority districts.
            </p>
          </div>
        </aside>

        {/* Main View Area */}
        <main className="flex-1 min-w-0">
          <Outlet context={{ selectedDistrict }} />
        </main>
      </div>

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200 py-4 mt-auto">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-xs text-slate-500 flex flex-col sm:flex-row items-center justify-between gap-2">
          <div>
            <strong>AquaPredict</strong> — Satellite-Assisted AI Water Availability Forecasting & Geospatial Scarcity System
          </div>
          <div className="flex items-center space-x-3">
            <span>GNITS – NRSC Hackathon 2026</span>
            <span>•</span>
            <span>In collaboration with NRSC, ISRO</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
