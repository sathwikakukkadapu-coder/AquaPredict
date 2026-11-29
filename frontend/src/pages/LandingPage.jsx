import React from 'react';
import { Link } from 'react-router-dom';
import { 
  Droplet, ArrowRight, Satellite, Activity, CloudRain, 
  Database, ShieldCheck, Map, Cpu, Layers
} from 'lucide-react';

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 flex flex-col font-sans selection:bg-cyan-500 selection:text-white">
      {/* Top Banner */}
      <div className="bg-gradient-to-r from-blue-900 via-indigo-900 to-navy-900 border-b border-blue-800/40 py-2.5 px-4 text-center text-xs text-cyan-300">
        <span className="font-semibold tracking-wide">GNITS – NRSC Hackathon 2026</span>
        <span className="mx-2 text-slate-400">•</span>
        <span>In Collaboration with National Remote Sensing Centre (NRSC), ISRO</span>
      </div>

      {/* Hero Section */}
      <section className="relative overflow-hidden pt-16 pb-20 lg:pt-24 lg:pb-28">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 text-center relative z-10">
          <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-blue-950/80 border border-cyan-500/30 text-cyan-400 text-xs font-semibold mb-6 shadow-sm">
            <span className="w-2 h-2 rounded-full bg-cyan-400 animate-ping"></span>
            <span>Research-Oriented Water Intelligence Platform</span>
          </div>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-white mb-6 leading-tight">
            Aqua<span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-blue-500">Predict</span>
          </h1>

          <p className="text-lg sm:text-xl text-slate-300 max-w-3xl mx-auto font-normal leading-relaxed mb-10">
            Satellite-Assisted AI-Based Water Availability Forecasting and Geospatial Scarcity Assessment System for Telangana.
          </p>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <Link 
              to="/dashboard"
              className="w-full sm:w-auto inline-flex items-center justify-center px-6 py-3.5 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-navy-900 font-bold text-base shadow-lg shadow-cyan-500/20 transition-all hover:scale-105"
            >
              <span>Launch Dashboard</span>
              <ArrowRight size={18} className="ml-2" />
            </Link>

            <Link 
              to="/digital-twin"
              className="w-full sm:w-auto inline-flex items-center justify-center px-6 py-3.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-semibold text-base border border-slate-700 transition-all"
            >
              <Cpu size={18} className="mr-2 text-cyan-400" />
              <span>Simulate Scenarios</span>
            </Link>
          </div>

          {/* Scope Tag Pills */}
          <div className="mt-12 flex flex-wrap items-center justify-center gap-2 text-xs text-slate-300">
            <span className="text-slate-400">Target Study Region:</span>
            {["Hyderabad", "Rangareddy", "Medchal-Malkajgiri", "Sangareddy", "Siddipet"].map(d => (
              <span key={d} className="bg-slate-800/80 px-2.5 py-1 rounded-md border border-slate-700 text-cyan-300 font-medium">
                {d}
              </span>
            ))}
          </div>
        </div>
      </section>

      {/* Core Capabilities Grid */}
      <section className="bg-slate-950 py-16 border-t border-slate-800/60">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-12">
            <h2 className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
              Integrated Multi-Source Hydrological Intelligence
            </h2>
            <p className="mt-2 text-slate-400 text-sm">
              Combining ground telemetry, multi-spectral satellite remote sensing, and chronological machine learning models.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 transition-all space-y-3">
              <div className="w-12 h-12 rounded-xl bg-blue-500/10 flex items-center justify-center text-blue-400">
                <Satellite size={24} />
              </div>
              <h3 className="text-base font-bold text-white">Sentinel-2 NDWI Extent</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Derives Normalized Difference Water Index (B03/B08) at 10m spatial resolution to track seasonal surface water changes across reservoirs.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 transition-all space-y-3">
              <div className="w-12 h-12 rounded-xl bg-cyan-500/10 flex items-center justify-center text-cyan-400">
                <Activity size={24} />
              </div>
              <h3 className="text-base font-bold text-white">Groundwater Forecaster</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Machine learning models trained on 150k+ quarterly telemetry observations predicting water table depth below ground level (mbgl).
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 transition-all space-y-3">
              <div className="w-12 h-12 rounded-xl bg-emerald-500/10 flex items-center justify-center text-emerald-400">
                <Database size={24} />
              </div>
              <h3 className="text-base font-bold text-white">Reservoir Dynamics</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Tracks daily live storage and gross capacity percentages across key regional reservoirs with Random Forest storage estimators.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-slate-900/80 border border-slate-800 hover:border-cyan-500/40 transition-all space-y-3">
              <div className="w-12 h-12 rounded-xl bg-amber-500/10 flex items-center justify-center text-amber-400">
                <Cpu size={24} />
              </div>
              <h3 className="text-base font-bold text-white">Digital Twin Simulator</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                Physical mass-balance scenario simulator assessing municipal resilience under rainfall deficits and demand surges.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Scientific Data Integrity */}
      <section className="py-14 bg-slate-900 border-t border-slate-800">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 text-center space-y-6">
          <div className="inline-flex items-center space-x-2 text-emerald-400 text-xs font-semibold uppercase tracking-wider">
            <ShieldCheck size={18} />
            <span>Strict Scientific Standards</span>
          </div>
          <h3 className="text-xl sm:text-2xl font-bold text-white">
            100% Real Datasets — Zero Synthetic Inferences
          </h3>
          <p className="text-slate-300 text-sm max-w-2xl mx-auto leading-relaxed">
            AquaPredict was built upon authentic telemetry from NWIC, India Meteorological Department, Telangana Ground Water Department, and Copernicus DataSpace. No fake observations or synthetic accuracy metrics.
          </p>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-4 text-left">
            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800">
              <div className="text-xl font-bold text-cyan-400">73,471</div>
              <div className="text-xs text-slate-400 mt-1">IMD Daily Rainfall Records</div>
            </div>
            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800">
              <div className="text-xl font-bold text-blue-400">154,509</div>
              <div className="text-xs text-slate-400 mt-1">Groundwater Well Measurements</div>
            </div>
            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800">
              <div className="text-xl font-bold text-emerald-400">98,823</div>
              <div className="text-xs text-slate-400 mt-1">Daily Reservoir Observations</div>
            </div>
            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800">
              <div className="text-xl font-bold text-purple-400">6,409</div>
              <div className="text-xs text-slate-400 mt-1">Satellite Water Body Polygons</div>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="mt-auto border-t border-slate-800 py-6 text-center text-xs text-slate-400">
        <p>AquaPredict — Developed for GNITS – NRSC Hackathon 2026</p>
      </footer>
    </div>
  );
}
