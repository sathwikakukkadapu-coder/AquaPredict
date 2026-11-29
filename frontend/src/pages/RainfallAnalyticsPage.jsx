import React, { useState, useEffect } from 'react';
import { useOutletContext } from 'react-router-dom';
import { 
  CloudRain, TrendingUp, AlertCircle, BarChart3, 
  Calendar, Droplets, Filter, Info
} from 'lucide-react';
import { 
  ResponsiveContainer, ComposedChart, Bar, Line, 
  XAxis, YAxis, Tooltip, CartesianGrid, Legend 
} from 'recharts';
import { fetchRainfall } from '../services/api';

export default function RainfallAnalyticsPage() {
  const { selectedDistrict } = useOutletContext();
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    fetchRainfall(selectedDistrict, 90)
      .then(res => {
        setData(res);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, [selectedDistrict]);

  const totalRain = data.reduce((acc, r) => acc + (r.daily_rainfall_mm || 0), 0);
  const maxRain = Math.max(...data.map(r => r.daily_rainfall_mm || 0), 0);
  const avgDep = data.length > 0 ? (data.reduce((acc, r) => acc + (r.departure_percentage || 0), 0) / data.length) : 0;
  const rainyDays = data.filter(r => (r.daily_rainfall_mm || 0) > 2.5).length;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs">
        <div className="flex items-center space-x-2 text-xs font-semibold text-blue-700 uppercase tracking-wider mb-1">
          <span>Meteorological Observations</span>
          <span>•</span>
          <span>IMD Station Network</span>
        </div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
          Rainfall Analytics — {selectedDistrict}
        </h1>
        <p className="text-xs text-slate-500 mt-1">
          Official daily precipitation observations from the India Meteorological Department (IMD) via NWIC.
        </p>
      </div>

      {/* Metric Highlights */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
          <div className="text-xs text-slate-500 font-medium">90-Day Cumulative</div>
          <div className="text-2xl font-bold text-slate-900 mt-1">{totalRain.toFixed(1)} <span className="text-xs font-normal text-slate-500">mm</span></div>
        </div>
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
          <div className="text-xs text-slate-500 font-medium">Peak Single-Day Event</div>
          <div className="text-2xl font-bold text-blue-600 mt-1">{maxRain.toFixed(1)} <span className="text-xs font-normal text-slate-500">mm</span></div>
        </div>
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
          <div className="text-xs text-slate-500 font-medium">Average Departure</div>
          <div className={`text-2xl font-bold mt-1 ${avgDep >= 0 ? 'text-emerald-600' : 'text-amber-600'}`}>
            {avgDep > 0 ? `+${avgDep.toFixed(1)}%` : `${avgDep.toFixed(1)}%`}
          </div>
        </div>
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs">
          <div className="text-xs text-slate-500 font-medium">Active Rainy Days (&gt;2.5mm)</div>
          <div className="text-2xl font-bold text-slate-900 mt-1">{rainyDays} <span className="text-xs font-normal text-slate-500">days</span></div>
        </div>
      </div>

      {/* Main Time-Series Chart */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
          <div>
            <h3 className="text-base font-bold text-slate-900">Daily Rainfall & Normal Baseline</h3>
            <p className="text-xs text-slate-500">Actual precipitation vs IMD daily climatological normal</p>
          </div>
          <div className="flex items-center space-x-3 text-xs font-medium text-slate-600">
            <span className="flex items-center"><span className="w-3 h-3 bg-blue-500 rounded mr-1.5"></span>Daily Actual (mm)</span>
            <span className="flex items-center"><span className="w-3 h-1 bg-red-500 rounded mr-1.5"></span>Normal Climatology</span>
          </div>
        </div>

        <div className="h-[360px] w-full pt-4">
          <ResponsiveContainer width="100%" height="100%">
            <ComposedChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis dataKey="date" tick={{ fontSize: 10, fill: '#64748b' }} tickLine={false} />
              <YAxis tick={{ fontSize: 10, fill: '#64748b' }} tickLine={false} />
              <Tooltip 
                contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', borderRadius: '0.75rem', color: '#fff', fontSize: '11px' }}
                labelFormatter={(v) => `Date: ${v}`}
              />
              <Bar dataKey="daily_rainfall_mm" fill="#3b82f6" radius={[4, 4, 0, 0]} name="Actual Rainfall (mm)" />
              <Line type="monotone" dataKey="daily_normal_mm" stroke="#ef4444" strokeWidth={2} dot={false} name="Normal (mm)" />
            </ComposedChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Rolling Trends Chart */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
        <div>
          <h3 className="text-base font-bold text-slate-900">7-Day & 30-Day Rolling Cumulative Rainfall</h3>
          <p className="text-xs text-slate-500">Filters high-frequency daily noise to reveal sustained soil moisture and recharge potential.</p>
        </div>

        <div className="h-[280px] w-full pt-2">
          <ResponsiveContainer width="100%" height="100%">
            <ComposedChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis dataKey="date" tick={{ fontSize: 10, fill: '#64748b' }} tickLine={false} />
              <YAxis tick={{ fontSize: 10, fill: '#64748b' }} tickLine={false} />
              <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', borderRadius: '0.75rem', color: '#fff', fontSize: '11px' }} />
              <Line type="monotone" dataKey="rainfall_7d_mm" stroke="#06b6d4" strokeWidth={2} dot={false} name="7-Day Rolling (mm)" />
              <Line type="monotone" dataKey="rainfall_30d_mm" stroke="#1d4ed8" strokeWidth={2.5} dot={false} name="30-Day Rolling (mm)" />
            </ComposedChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
