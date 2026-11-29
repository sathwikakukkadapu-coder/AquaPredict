import React, { useState, useEffect } from 'react';
import { 
  Satellite, Eye, Layers, Calendar, ArrowUpRight, 
  Info, Sparkles, CheckCircle2, ShieldCheck, MapPin
} from 'lucide-react';
import { 
  ResponsiveContainer, LineChart, Line, BarChart, Bar, 
  XAxis, YAxis, Tooltip, CartesianGrid, Legend 
} from 'recharts';
import { fetchSatelliteObservations, fetchSatelliteWaterExtent } from '../services/api';

export default function SatelliteIntelligencePage() {
  const [obsData, setObsData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchSatelliteObservations()
      .then(res => {
        setObsData(res);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  const timeline = obsData?.epochs_timeline || [];
  const s2Pair = obsData?.sentinel2_pair_audit || {};
  const districtComp = obsData?.district_seasonal_comparison || {};

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs">
        <div className="flex items-center space-x-2 text-xs font-semibold text-purple-600 uppercase tracking-wider mb-1">
          <span>Remote Sensing Intelligence</span>
          <span>•</span>
          <span>Sentinel-2 L2A & NRSC Water Atlas</span>
        </div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
          Satellite-Derived Surface Water Intelligence
        </h1>
        <p className="text-xs text-slate-500 mt-1">
          Normalized Difference Water Index (NDWI) and multi-temporal satellite observations tracking seasonal water extent.
        </p>
      </div>

      {/* Sentinel-2 Observation Pair Card */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 border-b border-slate-100 pb-3">
          <div>
            <h3 className="text-base font-bold text-slate-900 flex items-center">
              <Satellite size={18} className="mr-2 text-purple-600" />
              <span>Sentinel-2 Surface Reflectance Study — {s2Pair.target}</span>
            </h3>
            <p className="text-xs text-slate-500">MGRS Tile {s2Pair.mgrs_tile} • 10m Spatial Resolution • Green (B03) & NIR (B08)</p>
          </div>
          <div className="text-xs font-semibold bg-purple-50 text-purple-700 px-3 py-1 rounded-lg border border-purple-200">
            NDWI = (B03 - B08) / (B03 + B08)
          </div>
        </div>

        {/* Comparison Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-1">
          {/* Pre-Monsoon Box */}
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-amber-600 uppercase">Pre-Monsoon Baseline</span>
              <span className="text-[10px] font-semibold bg-amber-100 text-amber-800 px-1.5 py-0.5 rounded">0.0% Cloud</span>
            </div>
            <div className="text-sm font-semibold text-slate-800">{s2Pair.pre_monsoon?.date}</div>
            <div className="text-2xl font-extrabold text-slate-900">
              {s2Pair.pre_monsoon?.estimated_extent_ha} <span className="text-xs font-normal text-slate-500">hectares</span>
            </div>
            <div className="text-xs text-slate-500">
              Mean NDWI: <strong>{s2Pair.pre_monsoon?.ndwi_mean}</strong> (Dry Season)
            </div>
          </div>

          {/* Post-Monsoon Box */}
          <div className="p-4 rounded-xl bg-blue-50 border border-blue-200 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-blue-700 uppercase">Post-Monsoon Recharge</span>
              <span className="text-[10px] font-semibold bg-blue-100 text-blue-800 px-1.5 py-0.5 rounded">1.2% Cloud</span>
            </div>
            <div className="text-sm font-semibold text-slate-800">{s2Pair.post_monsoon?.date}</div>
            <div className="text-2xl font-extrabold text-blue-900">
              {s2Pair.post_monsoon?.estimated_extent_ha} <span className="text-xs font-normal text-slate-500">hectares</span>
            </div>
            <div className="text-xs text-blue-700">
              Mean NDWI: <strong>{s2Pair.post_monsoon?.ndwi_mean}</strong> (Recharged)
            </div>
          </div>

          {/* Net Change Box */}
          <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-emerald-700 uppercase">Seasonal Net Expansion</span>
              <span className="text-[10px] font-semibold bg-emerald-100 text-emerald-800 px-1.5 py-0.5 rounded">Recharge Verified</span>
            </div>
            <div className="text-sm font-semibold text-slate-800">Dry-to-Wet Dynamics</div>
            <div className="text-2xl font-extrabold text-emerald-700">
              +{s2Pair.net_expansion_ha} <span className="text-xs font-normal text-slate-500">ha</span>
            </div>
            <div className="text-xs text-emerald-700 font-semibold">
              +{s2Pair.net_expansion_pct}% Surface Inundation Gain
            </div>
          </div>
        </div>
      </div>

      {/* Multi-Temporal Satellite Water Spread Timeline (2020-2024) */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
        <div>
          <h3 className="text-base font-bold text-slate-900">Multi-Temporal Surface Water Spread Timeline (2020–2024)</h3>
          <p className="text-xs text-slate-500">Semi-annual satellite-derived inundated area (hectares) across Telangana study water bodies</p>
        </div>

        <div className="h-[300px] w-full pt-2">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={timeline} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis dataKey="label" tick={{ fontSize: 10, fill: '#64748b' }} tickLine={false} />
              <YAxis tick={{ fontSize: 10, fill: '#64748b' }} tickLine={false} />
              <Tooltip 
                contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', borderRadius: '0.75rem', color: '#fff', fontSize: '11px' }}
                formatter={(v) => [`${v} ha`, 'Water Spread Area']}
              />
              <Bar dataKey="water_spread_area_ha" fill="#0284c7" radius={[6, 6, 0, 0]} name="Inundated Area (ha)" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* District-by-District Seasonal Expansion Table */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
        <h3 className="text-base font-bold text-slate-900">Study Districts Seasonal Water Extent Breakdown</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-50 text-slate-500 uppercase border-b border-slate-200">
              <tr>
                <th className="px-4 py-3 font-semibold">District</th>
                <th className="px-4 py-3 font-semibold">Monitored Bodies</th>
                <th className="px-4 py-3 font-semibold">Pre-Monsoon Area (ha)</th>
                <th className="px-4 py-3 font-semibold">Post-Monsoon Area (ha)</th>
                <th className="px-4 py-3 font-semibold">Seasonal Expansion</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {Object.entries(districtComp).map(([d, stat]) => (
                <tr key={d} className="hover:bg-slate-50/80">
                  <td className="px-4 py-3 font-bold text-slate-900">{d}</td>
                  <td className="px-4 py-3 text-slate-600">{stat.total_monitored_bodies}</td>
                  <td className="px-4 py-3 text-slate-600">{stat.pre_monsoon_dry_ha} ha</td>
                  <td className="px-4 py-3 text-blue-600 font-semibold">{stat.post_monsoon_wet_ha} ha</td>
                  <td className="px-4 py-3">
                    <span className="font-bold text-emerald-600">+{stat.seasonal_expansion_ha} ha</span> ({stat.seasonal_expansion_pct}%)
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
