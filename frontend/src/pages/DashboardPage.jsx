import React, { useState, useEffect } from 'react';
import { useOutletContext, Link } from 'react-router-dom';
import { 
  CloudRain, Activity, Database, Satellite, AlertTriangle, 
  ArrowUpRight, ArrowDownRight, Info, CheckCircle2, AlertCircle, 
  ShieldAlert, Sparkles, MapPin, Calendar, Layers
} from 'lucide-react';
import { MapContainer, TileLayer, GeoJSON } from 'react-leaflet';
import { 
  fetchDashboardSummary, fetchDistrictsGeoJSON, 
  fetchWaterStress, fetchGroundwaterForecast 
} from '../services/api';

export default function DashboardPage() {
  const { selectedDistrict } = useOutletContext();
  const [summary, setSummary] = useState(null);
  const [geoData, setGeoData] = useState(null);
  const [stressData, setStressData] = useState([]);
  const [gwForecast, setGwForecast] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      fetchDashboardSummary(selectedDistrict),
      fetchDistrictsGeoJSON(),
      fetchWaterStress(),
      fetchGroundwaterForecast(selectedDistrict, 4)
    ])
      .then(([sumRes, geoRes, stressRes, fcRes]) => {
        setSummary(sumRes);
        setGeoData(geoRes);
        setStressData(Array.isArray(stressRes) ? stressRes : [stressRes]);
        setGwForecast(fcRes);
        setLoading(false);
      })
      .catch(err => {
        console.error("Dashboard load error:", err);
        setLoading(false);
      });
  }, [selectedDistrict]);

  // Color generator for Map polygons
  const getFeatureStyle = (feature) => {
    const dName = feature.properties.district;
    const isSelected = dName && dName.toLowerCase() === selectedDistrict.toLowerCase();
    const stressMatch = stressData.find(s => s.district.toLowerCase() === (dName || '').toLowerCase());
    
    let fillColor = "#cbd5e1"; // default slate for non-study
    let fillOpacity = 0.35;
    
    if (stressMatch) {
      fillColor = stressMatch.color_hex;
      fillOpacity = isSelected ? 0.75 : 0.55;
    }

    return {
      fillColor: fillColor,
      weight: isSelected ? 3 : 1.5,
      opacity: 1,
      color: isSelected ? '#1e3a8a' : '#64748b',
      fillOpacity: fillOpacity
    };
  };

  const onEachDistrict = (feature, layer) => {
    const dName = feature.properties.district;
    const stressMatch = stressData.find(s => s.district.toLowerCase() === (dName || '').toLowerCase());
    const area = feature.properties.area_sq_km || "N/A";
    
    const popupContent = `
      <div style="font-family: Inter, sans-serif; padding: 4px;">
        <h4 style="font-weight: bold; margin: 0 0 4px 0; color: #0f172a;">${dName}</h4>
        <p style="margin: 0; font-size: 11px; color: #475569;">Area: <strong>${area} km²</strong></p>
        ${stressMatch ? `
          <div style="margin-top: 6px; padding: 4px 8px; border-radius: 4px; background: ${stressMatch.color_hex}20; border: 1px solid ${stressMatch.color_hex}50; font-size: 11px;">
            <strong style="color: ${stressMatch.color_hex};">${stressMatch.risk_category}</strong><br/>
            CWSI Score: <strong>${stressMatch.cwsi_score} / 100</strong>
          </div>
        ` : '<p style="margin-top: 4px; font-size: 10px; color: #94a3b8;">Telangana Administrative Boundary</p>'}
      </div>
    `;
    layer.bindPopup(popupContent);
  };

  if (loading && !summary) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="flex flex-col items-center space-y-3">
          <div className="w-10 h-10 border-4 border-cyan-500 border-t-transparent rounded-full animate-spin"></div>
          <p className="text-sm text-slate-500 font-medium">Loading telemetry and hydrological layers...</p>
        </div>
      </div>
    );
  }

  const ind = summary?.indicators || {};
  const freshness = summary?.data_freshness || {};
  const recs = summary?.recommendations || [];

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 bg-white p-5 rounded-2xl border border-slate-200 shadow-xs">
        <div>
          <div className="flex items-center space-x-2 text-xs font-semibold text-blue-700 uppercase tracking-wider mb-1">
            <span>Executive Overview</span>
            <span>•</span>
            <span>District Assessment</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight flex items-center">
            <span>{selectedDistrict} Water Intelligence</span>
            <span className="ml-3 text-xs font-medium px-2.5 py-1 rounded-full bg-slate-100 text-slate-600 border border-slate-200">
              Telangana State
            </span>
          </h1>
        </div>

        {/* CWSI Score Badge */}
        <div className="flex items-center space-x-3 bg-slate-50 border border-slate-200 p-2.5 rounded-xl">
          <div className="text-right">
            <div className="text-[11px] font-medium text-slate-700">Water Scarcity Index (CWSI)</div>
            <div className="text-lg font-extrabold text-slate-900">{ind.cwsi_score} <span className="text-xs font-normal text-slate-700">/ 100</span></div>
          </div>
          <div className={`px-3 py-1.5 rounded-lg text-xs font-bold text-white shadow-xs ${
            ind.cwsi_score < 35 ? 'bg-emerald-700' :
            ind.cwsi_score < 55 ? 'bg-amber-700' :
            ind.cwsi_score < 75 ? 'bg-orange-700' : 'bg-red-700'
          }`}>
            {ind.water_stress_category}
          </div>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Rainfall Card */}
        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-3">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Observed Rainfall</span>
            <div className="w-8 h-8 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
              <CloudRain size={18} />
            </div>
          </div>
          <div>
            <div className="text-2xl font-bold text-slate-900">{ind.latest_rainfall_mm} <span className="text-sm font-normal text-slate-500">mm</span></div>
            <div className="flex items-center text-xs mt-1 font-medium text-slate-600">
              <span>Departure: </span>
              <span className={`ml-1 font-bold ${ind.rainfall_departure_pct >= 0 ? 'text-emerald-600' : 'text-amber-600'}`}>
                {ind.rainfall_departure_pct > 0 ? `+${ind.rainfall_departure_pct}%` : `${ind.rainfall_departure_pct}%`}
              </span>
            </div>
          </div>
          <div className="text-[11px] text-slate-700 flex items-center pt-2 border-t border-slate-100">
            <Calendar size={12} className="mr-1 text-slate-500" />
            <span>Obs Date: {freshness.rainfall_latest_date}</span>
          </div>
        </div>

        {/* Groundwater Card */}
        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-3">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Groundwater Depth</span>
            <div className="w-8 h-8 rounded-lg bg-cyan-50 text-cyan-600 flex items-center justify-center">
              <Activity size={18} />
            </div>
          </div>
          <div>
            <div className="text-2xl font-bold text-slate-900">{ind.latest_groundwater_mbgl} <span className="text-sm font-normal text-slate-500">mbgl</span></div>
            <div className="text-xs text-slate-500 mt-1">
              Status: <span className="font-semibold text-slate-800">{ind.groundwater_status}</span>
            </div>
          </div>
          <div className="text-[11px] text-slate-700 flex items-center pt-2 border-t border-slate-100">
            <Calendar size={12} className="mr-1 text-slate-500" />
            <span>Obs Date: {freshness.groundwater_latest_date}</span>
          </div>
        </div>

        {/* Reservoir Card */}
        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-3">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Regional Storage</span>
            <div className="w-8 h-8 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <Database size={18} />
            </div>
          </div>
          <div>
            <div className="text-2xl font-bold text-slate-900">{ind.latest_reservoir_storage_mcm} <span className="text-sm font-normal text-slate-500">MCM</span></div>
            <div className="text-xs text-slate-500 mt-1">
              Active Buffer: <span className="font-bold text-emerald-600">{ind.reservoir_capacity_pct}%</span>
            </div>
          </div>
          <div className="text-[11px] text-slate-700 flex items-center pt-2 border-t border-slate-100">
            <Calendar size={12} className="mr-1 text-slate-500" />
            <span>Obs Date: {freshness.reservoir_latest_date}</span>
          </div>
        </div>

        {/* Satellite Water Extent Card */}
        <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-3">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Satellite Surface Water</span>
            <div className="w-8 h-8 rounded-lg bg-purple-50 text-purple-600 flex items-center justify-center">
              <Satellite size={18} />
            </div>
          </div>
          <div>
            <div className="text-2xl font-bold text-slate-900">10m <span className="text-sm font-normal text-slate-500">Resolution</span></div>
            <div className="text-xs text-slate-500 mt-1">
              Sensor: <span className="font-semibold text-slate-800">Sentinel-2 L2A (NDWI)</span>
            </div>
          </div>
          <div className="text-[11px] text-slate-700 flex items-center pt-2 border-t border-slate-100">
            <Calendar size={12} className="mr-1 text-slate-500" />
            <span>Epoch: {freshness.satellite_latest_epoch}</span>
          </div>
        </div>
      </div>

      {/* Main Grid: Map & Predictive Intelligence */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Geospatial Map Container (2 Columns) */}
        <div className="lg:col-span-2 bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-slate-900 flex items-center">
                <Layers size={18} className="mr-2 text-blue-600" />
                <span>Telangana Administrative & Stress Map</span>
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Choropleth overlay showing calibrated water vulnerability index across study districts.
              </p>
            </div>
            <Link to="/water-stress" className="text-xs font-semibold text-blue-600 hover:text-blue-800 flex items-center">
              <span>Full GIS View</span>
              <ArrowUpRight size={14} className="ml-1" />
            </Link>
          </div>

          <div className="h-[380px] w-full rounded-xl overflow-hidden border border-slate-200 relative">
            {geoData && (
              <MapContainer 
                center={[17.8, 78.8]} 
                zoom={7} 
                scrollWheelZoom={false}
                style={{ height: '100%', width: '100%' }}
              >
                <TileLayer
                  attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                  url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />
                <GeoJSON 
                  data={geoData} 
                  style={getFeatureStyle}
                  onEachFeature={onEachDistrict}
                />
              </MapContainer>
            )}
          </div>

          {/* Legend */}
          <div className="flex flex-wrap items-center justify-between text-xs text-slate-600 pt-2 border-t border-slate-100">
            <div className="flex items-center space-x-3">
              <span className="font-semibold text-slate-700">Risk Scale:</span>
              <span className="flex items-center"><span className="w-3 h-3 rounded-full bg-emerald-500 mr-1.5"></span>Low (&lt;35)</span>
              <span className="flex items-center"><span className="w-3 h-3 rounded-full bg-amber-500 mr-1.5"></span>Moderate (35-55)</span>
              <span className="flex items-center"><span className="w-3 h-3 rounded-full bg-orange-500 mr-1.5"></span>High (55-75)</span>
              <span className="flex items-center"><span className="w-3 h-3 rounded-full bg-red-500 mr-1.5"></span>Critical (&gt;75)</span>
            </div>
            <span className="text-[11px] text-slate-600">Click a polygon to view properties</span>
          </div>
        </div>

        {/* Right Panel: Recommendations & ML Forecast Summary */}
        <div className="space-y-6">
          {/* Action Recommendations */}
          <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-slate-900 flex items-center">
                <Sparkles size={18} className="mr-2 text-cyan-600" />
                <span>Explainable Advisories</span>
              </h3>
              <span className="text-xs bg-blue-50 text-blue-700 px-2 py-0.5 rounded font-semibold">
                Rule-Engine
              </span>
            </div>

            <div className="space-y-2.5">
              {recs.map((r, i) => (
                <div key={i} className="p-3 rounded-xl bg-slate-50 border border-slate-200 space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-slate-900">{r.type}</span>
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded uppercase ${
                      r.severity === 'Critical' ? 'bg-red-100 text-red-800' :
                      r.severity === 'High' ? 'bg-orange-100 text-orange-800' :
                      r.severity === 'Medium' ? 'bg-amber-100 text-amber-800' : 'bg-slate-200 text-slate-800'
                    }`}>
                      {r.severity} Priority
                    </span>
                  </div>
                  <p className="text-xs text-slate-600 leading-relaxed">{r.message}</p>
                </div>
              ))}
            </div>
          </div>

          {/* ML Groundwater Forecast Preview */}
          <div className="bg-gradient-to-br from-navy-900 to-navy-800 text-white p-5 rounded-2xl shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-white flex items-center">
                <Activity size={16} className="mr-2 text-cyan-400" />
                <span>ML Quarterly Forecast (mbgl)</span>
              </h3>
              <span className="text-[10px] font-semibold bg-cyan-950 text-cyan-300 px-2 py-0.5 rounded border border-cyan-800/40">
                {gwForecast?.model_used || "Trained Model"}
              </span>
            </div>

            <div className="grid grid-cols-2 gap-2 text-xs">
              {gwForecast?.forecast_horizons?.slice(0, 4).map((h, i) => (
                <div key={i} className="bg-navy-800/80 p-2.5 rounded-xl border border-navy-700/80">
                  <div className="text-[10px] text-cyan-300 font-semibold">{h.target_quarter} ({h.season})</div>
                  <div className="text-base font-extrabold text-white mt-0.5">{h.predicted_depth_mbgl} m</div>
                  <div className="text-[10px] text-slate-400 mt-0.5">
                    CI: {h.confidence_interval_95?.lower_bound_mbgl} - {h.confidence_interval_95?.upper_bound_mbgl} m
                  </div>
                </div>
              ))}
            </div>

            <div className="text-[11px] text-slate-300 pt-2 border-t border-navy-700/60 flex items-center justify-between">
              <span>Model Test RMSE: <strong>{gwForecast?.model_rmse_mbgl} m</strong></span>
              <Link to="/groundwater" className="text-cyan-400 hover:text-cyan-300 font-semibold flex items-center">
                <span>View Series</span>
                <ArrowUpRight size={12} className="ml-0.5" />
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
