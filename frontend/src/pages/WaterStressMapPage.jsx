import React, { useState, useEffect } from 'react';
import { useOutletContext } from 'react-router-dom';
import { 
  AlertTriangle, ShieldCheck, Info, Layers, CheckCircle2, 
  MapPin, Sparkles, Filter, ChevronRight
} from 'lucide-react';
import { MapContainer, TileLayer, GeoJSON } from 'react-leaflet';
import { fetchDistrictsGeoJSON, fetchWaterStress } from '../services/api';

export default function WaterStressMapPage() {
  const { selectedDistrict } = useOutletContext();
  const [activeDistrict, setActiveDistrict] = useState(selectedDistrict || "Hyderabad");
  const [geoData, setGeoData] = useState(null);
  const [stressData, setStressData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      fetchDistrictsGeoJSON(),
      fetchWaterStress()
    ])
      .then(([geoRes, stressRes]) => {
        setGeoData(geoRes);
        setStressData(Array.isArray(stressRes) ? stressRes : [stressRes]);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  const activeAssessment = stressData.find(s => s.district.toLowerCase() === activeDistrict.toLowerCase()) || stressData[0];

  const getStyle = (feature) => {
    const dName = feature.properties.district;
    const isSelected = dName && dName.toLowerCase() === activeDistrict.toLowerCase();
    const stressMatch = stressData.find(s => s.district.toLowerCase() === (dName || '').toLowerCase());
    
    let fillColor = "#cbd5e1";
    let fillOpacity = 0.4;
    
    if (stressMatch) {
      fillColor = stressMatch.color_hex;
      fillOpacity = isSelected ? 0.85 : 0.6;
    }

    return {
      fillColor: fillColor,
      weight: isSelected ? 3 : 1.5,
      opacity: 1,
      color: isSelected ? '#0f172a' : '#64748b',
      fillOpacity: fillOpacity
    };
  };

  const onEachFeature = (feature, layer) => {
    const dName = feature.properties.district;
    layer.on({
      click: () => {
        if (dName) setActiveDistrict(dName);
      }
    });
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-semibold text-amber-600 uppercase tracking-wider mb-1">
            <span>Geospatial Risk Screening</span>
            <span>•</span>
            <span>Multi-Criteria Assessment</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
            Telangana Water Stress & Scarcity Map
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Transparent Composite Water Scarcity Index (CWSI) integrating rainfall, groundwater, reservoir, and satellite layers.
          </p>
        </div>

        {/* District Quick Select */}
        <div className="flex items-center space-x-2">
          <label className="text-xs font-semibold text-slate-500">Selected:</label>
          <select 
            value={activeDistrict}
            onChange={(e) => setActiveDistrict(e.target.value)}
            className="bg-slate-50 border border-slate-300 text-slate-900 text-sm font-semibold rounded-lg px-3 py-2 cursor-pointer focus:outline-none"
          >
            {stressData.map(s => (
              <option key={s.district} value={s.district}>{s.district} ({s.cwsi_score})</option>
            ))}
          </select>
        </div>
      </div>

      {/* Main Grid: Interactive Map + Explainability Drawer */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Map View (7 Columns) */}
        <div className="lg:col-span-7 bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
          <div className="flex items-center justify-between text-xs text-slate-600">
            <span className="font-semibold">Interactive Study Layer</span>
            <span>Click any study polygon to inspect underlying indicators</span>
          </div>

          <div className="h-[480px] w-full rounded-xl overflow-hidden border border-slate-200 relative">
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
                  style={getStyle}
                  onEachFeature={onEachFeature}
                />
              </MapContainer>
            )}
          </div>

          {/* Choropleth Legend */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-2 text-xs">
            <div className="flex items-center p-2 rounded-lg bg-emerald-50 border border-emerald-200">
              <span className="w-3 h-3 rounded-full bg-emerald-500 mr-2 shrink-0"></span>
              <div>
                <div className="font-bold text-emerald-800">Low Stress</div>
                <div className="text-[10px] text-emerald-600">&lt; 35.0 score</div>
              </div>
            </div>
            <div className="flex items-center p-2 rounded-lg bg-amber-50 border border-amber-200">
              <span className="w-3 h-3 rounded-full bg-amber-500 mr-2 shrink-0"></span>
              <div>
                <div className="font-bold text-amber-800">Moderate</div>
                <div className="text-[10px] text-amber-600">35.0 - 54.9 score</div>
              </div>
            </div>
            <div className="flex items-center p-2 rounded-lg bg-orange-50 border border-orange-200">
              <span className="w-3 h-3 rounded-full bg-orange-500 mr-2 shrink-0"></span>
              <div>
                <div className="font-bold text-orange-800">High Stress</div>
                <div className="text-[10px] text-orange-600">55.0 - 74.9 score</div>
              </div>
            </div>
            <div className="flex items-center p-2 rounded-lg bg-red-50 border border-red-200">
              <span className="w-3 h-3 rounded-full bg-red-500 mr-2 shrink-0"></span>
              <div>
                <div className="font-bold text-red-800">Critical</div>
                <div className="text-[10px] text-red-600">&ge; 75.0 score</div>
              </div>
            </div>
          </div>
        </div>

        {/* Explainability Breakdown (5 Columns) */}
        <div className="lg:col-span-5 space-y-4">
          {activeAssessment && (
            <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
              <div className="border-b border-slate-100 pb-3">
                <div className="text-xs text-slate-400 font-medium">Detailed Vulnerability Audit</div>
                <div className="flex items-center justify-between mt-1">
                  <h3 className="text-xl font-bold text-slate-900">{activeAssessment.district}</h3>
                  <span className={`text-xs font-bold px-2.5 py-1 rounded-lg text-white ${
                    activeAssessment.cwsi_score < 35 ? 'bg-emerald-600' :
                    activeAssessment.cwsi_score < 55 ? 'bg-amber-600' :
                    activeAssessment.cwsi_score < 75 ? 'bg-orange-600' : 'bg-red-600'
                  }`}>
                    {activeAssessment.risk_category}
                  </span>
                </div>
                <div className="text-2xl font-extrabold text-slate-900 mt-2">
                  {activeAssessment.cwsi_score} <span className="text-xs font-normal text-slate-400">/ 100 Index Score</span>
                </div>
              </div>

              {/* Contributing Indicators */}
              <div className="space-y-3">
                <div className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  Indicator Weights & Observed Values
                </div>

                {/* Rainfall Breakdown */}
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold text-slate-800">1. Rainfall Anomaly (25% Weight)</span>
                    <span className="font-semibold text-blue-600">Score: {activeAssessment.indicator_breakdown?.rainfall?.score}</span>
                  </div>
                  <div className="text-xs text-slate-600">
                    Observation: <strong>{activeAssessment.indicator_breakdown?.rainfall?.raw_value}</strong>
                  </div>
                  <div className="text-[10px] text-slate-400">
                    Classification: {activeAssessment.indicator_breakdown?.rainfall?.classification}
                  </div>
                </div>

                {/* Groundwater Breakdown */}
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold text-slate-800">2. Groundwater Depletion (35% Weight)</span>
                    <span className="font-semibold text-cyan-600">Score: {activeAssessment.indicator_breakdown?.groundwater?.score}</span>
                  </div>
                  <div className="text-xs text-slate-600">
                    Observation: <strong>{activeAssessment.indicator_breakdown?.groundwater?.raw_value}</strong>
                  </div>
                  <div className="text-[10px] text-slate-400">
                    Classification: {activeAssessment.indicator_breakdown?.groundwater?.classification}
                  </div>
                </div>

                {/* Reservoir Breakdown */}
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold text-slate-800">3. Reservoir Storage Buffer (25% Weight)</span>
                    <span className="font-semibold text-emerald-600">Score: {activeAssessment.indicator_breakdown?.reservoir?.score}</span>
                  </div>
                  <div className="text-xs text-slate-600">
                    Observation: <strong>{activeAssessment.indicator_breakdown?.reservoir?.raw_value}</strong>
                  </div>
                  <div className="text-[10px] text-slate-400">
                    Classification: {activeAssessment.indicator_breakdown?.reservoir?.classification}
                  </div>
                </div>

                {/* Satellite Breakdown */}
                <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold text-slate-800">4. Surface Water Extent Loss (15% Weight)</span>
                    <span className="font-semibold text-purple-600">Score: {activeAssessment.indicator_breakdown?.satellite_water_extent?.score}</span>
                  </div>
                  <div className="text-xs text-slate-600">
                    Observation: <strong>{activeAssessment.indicator_breakdown?.satellite_water_extent?.raw_value}</strong>
                  </div>
                  <div className="text-[10px] text-slate-400">
                    Classification: {activeAssessment.indicator_breakdown?.satellite_water_extent?.classification}
                  </div>
                </div>
              </div>

              {/* Action Recommendations */}
              <div className="pt-2 border-t border-slate-100 space-y-2">
                <div className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  Targeted Interventions
                </div>
                {activeAssessment.recommendations?.map((r, i) => (
                  <div key={i} className="text-xs p-2.5 rounded-lg bg-blue-50/70 border border-blue-200/60 text-blue-900 leading-relaxed">
                    <strong>{r.type}:</strong> {r.message}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
