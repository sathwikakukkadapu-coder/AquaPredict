import React, { useState, useEffect } from 'react';
import { useOutletContext } from 'react-router-dom';
import { 
  Activity, TrendingDown, TrendingUp, AlertTriangle, 
  MapPin, Calendar, Sparkles, ShieldAlert, Layers
} from 'lucide-react';
import { 
  ResponsiveContainer, LineChart, Line, AreaChart, Area, 
  XAxis, YAxis, Tooltip, CartesianGrid, Legend 
} from 'recharts';
import { fetchGroundwater, fetchGroundwaterForecast } from '../services/api';

export default function GroundwaterAnalyticsPage() {
  const { selectedDistrict } = useOutletContext();
  const [history, setHistory] = useState([]);
  const [forecast, setForecast] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      fetchGroundwater(selectedDistrict, 120),
      fetchGroundwaterForecast(selectedDistrict, 4)
    ])
      .then(([histRes, fcRes]) => {
        setHistory(histRes);
        setForecast(fcRes);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, [selectedDistrict]);

  const depths = history.map(h => h.depth_mbgl).filter(v => v !== undefined && v !== null);
  const avgDepth = depths.length > 0 ? (depths.reduce((a, b) => a + b, 0) / depths.length).toFixed(2) : "0.0";
  const minDepth = depths.length > 0 ? Math.min(...depths).toFixed(2) : "0.0";
  const maxDepth = depths.length > 0 ? Math.max(...depths).toFixed(2) : "0.0";

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs">
        <div className="flex items-center space-x-2 text-xs font-semibold text-cyan-600 uppercase tracking-wider mb-1">
          <span>Subsurface Hydrology</span>
          <span>•</span>
          <span>Observation Well Network</span>
        </div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
          Groundwater Analytics — {selectedDistrict}
        </h1>
        <p className="text-xs text-slate-500 mt-1">
          Telemetry & quarterly manual monitoring observations from the Telangana Ground Water Department.
        </p>

        {/* Scientific Alert Box */}
        <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-xl text-xs text-blue-900 flex items-start space-x-2">
          <ShieldAlert size={16} className="text-blue-600 shrink-0 mt-0.5" />
          <p>
            <strong>Measurement Interpretation:</strong> Groundwater depth is reported in <strong>metres below ground level (mbgl)</strong>. 
            Higher numerical values denote a deeper water table (increased depletion / stress), whereas lower values signify shallower water tables (recharge).
          </p>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
          <div className="text-xs text-slate-500 font-medium">Mean Water Table Depth</div>
          <div className="text-2xl font-bold text-slate-900 mt-1">{avgDepth} <span className="text-xs font-normal text-slate-500">mbgl</span></div>
          <div className="text-[11px] text-slate-400 mt-1">Average across historical wells</div>
        </div>
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
          <div className="text-xs text-slate-500 font-medium">Shallowest (Post-Monsoon Peak)</div>
          <div className="text-2xl font-bold text-emerald-600 mt-1">{minDepth} <span className="text-xs font-normal text-slate-500">mbgl</span></div>
          <div className="text-[11px] text-slate-400 mt-1">Maximum seasonal recharge observed</div>
        </div>
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
          <div className="text-xs text-slate-500 font-medium">Deepest (Summer Deficit)</div>
          <div className="text-2xl font-bold text-red-600 mt-1">{maxDepth} <span className="text-xs font-normal text-slate-500">mbgl</span></div>
          <div className="text-[11px] text-slate-400 mt-1">Peak seasonal draw-down</div>
        </div>
      </div>

      {/* Historical Trend Chart */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
        <div>
          <h3 className="text-base font-bold text-slate-900">Historical Water Table Depth Observations</h3>
          <p className="text-xs text-slate-500">Quarterly station-level depth below ground level</p>
        </div>

        <div className="h-[320px] w-full pt-2">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={history} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis dataKey="date" tick={{ fontSize: 10, fill: '#64748b' }} tickLine={false} />
              <YAxis reversed domain={['auto', 'auto']} tick={{ fontSize: 10, fill: '#64748b' }} tickLine={false} />
              <Tooltip 
                contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', borderRadius: '0.75rem', color: '#fff', fontSize: '11px' }}
                formatter={(v) => [`${v} mbgl`, 'Depth']}
              />
              <Line type="monotone" dataKey="depth_mbgl" stroke="#0284c7" strokeWidth={1.5} dot={{ r: 2 }} name="Water Table Depth (mbgl)" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* ML Forward Forecasting Panel */}
      <div className="bg-gradient-to-br from-navy-900 to-navy-800 text-white p-6 rounded-2xl shadow-sm space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 border-b border-navy-700/80 pb-4">
          <div>
            <div className="inline-flex items-center space-x-1.5 text-xs text-cyan-400 font-semibold mb-1">
              <Sparkles size={14} />
              <span>Machine Learning Projection</span>
            </div>
            <h3 className="text-lg font-bold text-white">
              Upcoming 4-Quarter Groundwater Forecast
            </h3>
          </div>
          <div className="text-xs bg-navy-800 border border-navy-700 px-3 py-1.5 rounded-lg text-slate-300">
            Model: <strong className="text-white">{forecast?.model_used}</strong> (RMSE: {forecast?.model_rmse_mbgl} m)
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {forecast?.forecast_horizons?.map((h, idx) => (
            <div key={idx} className="bg-navy-800/90 p-4 rounded-xl border border-navy-700 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-cyan-300">{h.target_quarter}</span>
                <span className="text-[10px] uppercase font-semibold bg-navy-950 text-slate-300 px-2 py-0.5 rounded">
                  {h.season}
                </span>
              </div>
              <div className="text-3xl font-extrabold text-white mt-1">
                {h.predicted_depth_mbgl} <span className="text-xs font-normal text-slate-400">mbgl</span>
              </div>
              <div className="text-[11px] text-slate-300 pt-2 border-t border-navy-700">
                <span>95% CI: </span>
                <strong className="text-cyan-300">{h.confidence_interval_95?.lower_bound_mbgl}m</strong> to <strong className="text-cyan-300">{h.confidence_interval_95?.upper_bound_mbgl}m</strong>
              </div>
              <div className="text-[10px] text-slate-400">
                Assumed Rain: {h.assumed_seasonal_rainfall_mm} mm
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
