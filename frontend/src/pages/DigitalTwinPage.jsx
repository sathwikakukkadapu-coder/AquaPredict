import React, { useState, useEffect } from 'react';
import { useOutletContext } from 'react-router-dom';
import { 
  Cpu, Sliders, Play, RotateCcw, AlertTriangle, 
  CheckCircle2, Info, ArrowRight, ShieldAlert, Waves
} from 'lucide-react';
import { 
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, 
  Tooltip, CartesianGrid, Legend 
} from 'recharts';
import { runSimulator } from '../services/api';

export default function DigitalTwinPage() {
  const { selectedDistrict } = useOutletContext();
  
  // Simulation Controls
  const [rainfallChange, setRainfallChange] = useState(-25);
  const [demandChange, setDemandChange] = useState(20);
  const [startingStorage, setStartingStorage] = useState(65);
  const [duration, setDuration] = useState(12);

  const [simResult, setSimResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSimulate = () => {
    setLoading(true);
    runSimulator({
      district: selectedDistrict,
      rainfall_change_pct: Number(rainfallChange),
      demand_change_pct: Number(demandChange),
      starting_storage_pct: Number(startingStorage),
      duration_months: Number(duration)
    })
      .then(res => {
        setSimResult(res);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  };

  useEffect(() => {
    handleSimulate();
  }, [selectedDistrict]);

  const timeline = simResult?.timeline || [];
  const metrics = simResult?.metrics || {};

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs">
        <div className="flex items-center space-x-2 text-xs font-semibold text-cyan-600 uppercase tracking-wider mb-1">
          <span>Hydrological Simulation Model</span>
          <span>•</span>
          <span>Physical Mass-Balance Twin</span>
        </div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
          Water Digital Twin & Scenario Simulator
        </h1>
        <p className="text-xs text-slate-500 mt-1">
          Explore hydrological resilience by simulating synthetic precipitation shifts and water demand surges across {selectedDistrict}.
        </p>

        <div className="mt-4 p-3 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-600 flex items-start space-x-2">
          <Info size={16} className="text-blue-500 shrink-0 mt-0.5" />
          <p>
            <strong>Hydrological Mass Balance:</strong> Storage<sub>t+1</sub> = Storage<sub>t</sub> + Inflow<sub>t</sub> - Demand<sub>t</sub> - Evaporation<sub>t</sub>. 
            This is an illustrative physical scenario simulator to guide contingency planning, distinguished from empirical ML forecasts.
          </p>
        </div>
      </div>

      {/* Simulator Controls & Key Outcomes Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Controls Card (4 Columns) */}
        <div className="lg:col-span-4 bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-5">
          <div className="flex items-center justify-between border-b border-slate-100 pb-3">
            <h3 className="text-base font-bold text-slate-900 flex items-center">
              <Sliders size={18} className="mr-2 text-blue-600" />
              <span>Scenario Parameters</span>
            </h3>
            <button 
              onClick={() => {
                setRainfallChange(-25);
                setDemandChange(20);
                setStartingStorage(65);
                setDuration(12);
              }}
              className="text-xs text-slate-400 hover:text-slate-600 flex items-center"
              title="Reset to drought stress default"
            >
              <RotateCcw size={12} className="mr-1" />
              <span>Reset</span>
            </button>
          </div>

          {/* Slider 1: Rainfall Shift */}
          <div className="space-y-2">
            <div className="flex items-center justify-between text-xs font-semibold">
              <span className="text-slate-700">Rainfall Inflow Shift</span>
              <span className={`px-2 py-0.5 rounded ${rainfallChange >= 0 ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-700'}`}>
                {rainfallChange > 0 ? `+${rainfallChange}%` : `${rainfallChange}%`}
              </span>
            </div>
            <input 
              type="range" 
              min="-60" 
              max="60" 
              step="5"
              value={rainfallChange}
              onChange={(e) => setRainfallChange(e.target.value)}
              className="w-full accent-blue-600 cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-slate-400">
              <span>-60% Severe Drought</span>
              <span>Baseline</span>
              <span>+60% Excess</span>
            </div>
          </div>

          {/* Slider 2: Demand Surge */}
          <div className="space-y-2">
            <div className="flex items-center justify-between text-xs font-semibold">
              <span className="text-slate-700">Consumption / Demand Shift</span>
              <span className={`px-2 py-0.5 rounded ${demandChange <= 0 ? 'bg-emerald-50 text-emerald-700' : 'bg-orange-50 text-orange-700'}`}>
                {demandChange > 0 ? `+${demandChange}%` : `${demandChange}%`}
              </span>
            </div>
            <input 
              type="range" 
              min="-40" 
              max="60" 
              step="5"
              value={demandChange}
              onChange={(e) => setDemandChange(e.target.value)}
              className="w-full accent-blue-600 cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-slate-400">
              <span>-40% Rationing</span>
              <span>Baseline</span>
              <span>+60% Urban Surge</span>
            </div>
          </div>

          {/* Slider 3: Starting Storage */}
          <div className="space-y-2">
            <div className="flex items-center justify-between text-xs font-semibold">
              <span className="text-slate-700">Starting Buffer Storage</span>
              <span className="bg-slate-100 text-slate-800 px-2 py-0.5 rounded">
                {startingStorage}%
              </span>
            </div>
            <input 
              type="range" 
              min="15" 
              max="100" 
              step="5"
              value={startingStorage}
              onChange={(e) => setStartingStorage(e.target.value)}
              className="w-full accent-blue-600 cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-slate-400">
              <span>15% Depleted</span>
              <span>65% Normal</span>
              <span>100% Full</span>
            </div>
          </div>

          {/* Slider 4: Duration */}
          <div className="space-y-2">
            <div className="flex items-center justify-between text-xs font-semibold">
              <span className="text-slate-700">Simulation Horizon</span>
              <span className="bg-slate-100 text-slate-800 px-2 py-0.5 rounded">
                {duration} Months
              </span>
            </div>
            <input 
              type="range" 
              min="3" 
              max="24" 
              step="3"
              value={duration}
              onChange={(e) => setDuration(e.target.value)}
              className="w-full accent-blue-600 cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-slate-400">
              <span>3m (Quarter)</span>
              <span>12m (Annual)</span>
              <span>24m (Multi-Year)</span>
            </div>
          </div>

          <button
            onClick={handleSimulate}
            disabled={loading}
            className="w-full py-2.5 px-4 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-bold text-sm shadow-md transition-all flex items-center justify-center space-x-2"
          >
            <Play size={16} />
            <span>{loading ? "Simulating..." : "Execute Simulation"}</span>
          </button>
        </div>

        {/* Results & Visual Trajectory (8 Columns) */}
        <div className="lg:col-span-8 space-y-6">
          {/* Key Metrics Strip */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
              <div className="text-[11px] text-slate-500 font-medium">Final Storage</div>
              <div className="text-2xl font-bold text-slate-900 mt-1">
                {metrics.final_simulated_storage_pct}%
              </div>
            </div>

            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
              <div className="text-[11px] text-slate-500 font-medium">Lowest Trough Level</div>
              <div className={`text-2xl font-bold mt-1 ${metrics.minimum_storage_reached_pct <= 20 ? 'text-red-600' : 'text-slate-900'}`}>
                {metrics.minimum_storage_reached_pct}%
              </div>
            </div>

            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
              <div className="text-[11px] text-slate-500 font-medium">Buffer Breach Status</div>
              <div className="mt-1 font-bold text-xs">
                {metrics.critical_buffer_breached ? (
                  <span className="text-red-600 flex items-center">
                    <AlertTriangle size={14} className="mr-1" /> Critical &le;20%
                  </span>
                ) : (
                  <span className="text-emerald-600 flex items-center">
                    <CheckCircle2 size={14} className="mr-1" /> Safe Reserve
                  </span>
                )}
              </div>
            </div>

            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
              <div className="text-[11px] text-slate-500 font-medium">Estimated Deficit</div>
              <div className="text-2xl font-bold text-orange-600 mt-1">
                {metrics.water_balance_deficit_mcm} <span className="text-xs font-normal text-slate-400">MCM</span>
              </div>
            </div>
          </div>

          {/* Interactive Multi-Scenario Comparison Chart */}
          <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
              <div>
                <h3 className="text-base font-bold text-slate-900">Scenario Storage Trajectory (%)</h3>
                <p className="text-xs text-slate-500">Multi-scenario water balance comparison over {duration} months</p>
              </div>
              <div className="flex items-center space-x-3 text-xs font-semibold">
                <span className="flex items-center"><span className="w-3 h-1 bg-emerald-500 rounded mr-1.5"></span>Baseline</span>
                <span className="flex items-center"><span className="w-3 h-1 bg-blue-600 rounded mr-1.5"></span>User Scenario</span>
                <span className="flex items-center"><span className="w-3 h-1 bg-red-500 rounded mr-1.5"></span>Extreme Stress</span>
              </div>
            </div>

            <div className="h-[340px] w-full pt-2">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={timeline} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                  <XAxis dataKey="month_name" tick={{ fontSize: 10, fill: '#64748b' }} tickLine={false} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 10, fill: '#64748b' }} tickLine={false} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', borderRadius: '0.75rem', color: '#fff', fontSize: '11px' }}
                    formatter={(v) => [`${v}%`, 'Storage']}
                  />
                  <Line type="monotone" dataKey="baseline_storage_pct" stroke="#10b981" strokeWidth={2} dot={false} name="Baseline Normal" />
                  <Line type="monotone" dataKey="simulated_storage_pct" stroke="#2563eb" strokeWidth={3} dot={{ r: 3 }} name="Simulated Scenario" />
                  <Line type="monotone" dataKey="stress_storage_pct" stroke="#ef4444" strokeWidth={2} strokeDasharray="4 4" dot={false} name="Combined Stress" />
                </LineChart>
              </ResponsiveContainer>
            </div>

            {/* Inflow vs Demand Sub-Metrics */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 pt-2 border-t border-slate-100 text-xs text-slate-600">
              <div>Simulated Inflow Peak: <strong>{Math.max(...timeline.map(t => t.inflow_mcm || 0), 0)} MCM</strong></div>
              <div>Average Monthly Demand: <strong>{(timeline.reduce((a, b) => a + (b.demand_mcm || 0), 0) / (timeline.length || 1)).toFixed(1)} MCM</strong></div>
              <div>Estimated Evaporation: <strong>{(timeline.reduce((a, b) => a + (b.evaporation_mcm || 0), 0) / (timeline.length || 1)).toFixed(1)} MCM/mo</strong></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
