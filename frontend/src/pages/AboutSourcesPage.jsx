import React, { useState, useEffect } from 'react';
import { 
  Info, ExternalLink, ShieldCheck, Database, 
  Satellite, CloudRain, Activity, Layers, CheckCircle2
} from 'lucide-react';
import { fetchDataQuality } from '../services/api';

export default function AboutSourcesPage() {
  const [dataQuality, setDataQuality] = useState(null);

  useEffect(() => {
    fetchDataQuality()
      .then(res => setDataQuality(res))
      .catch(err => console.error(err));
  }, []);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs">
        <div className="flex items-center space-x-2 text-xs font-semibold text-blue-700 uppercase tracking-wider mb-1">
          <span>Provenance & Scientific Methodology</span>
          <span>•</span>
          <span>Official Data Ingestion</span>
        </div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
          About AquaPredict & Authoritative Data Sources
        </h1>
        <p className="text-xs text-slate-500 mt-1">
          Developed for GNITS – NRSC Hackathon 2026 in collaboration with the National Remote Sensing Centre (NRSC), ISRO.
        </p>
      </div>

      {/* Objectives */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-xs space-y-3">
        <h3 className="text-base font-bold text-slate-900">Project Mission & Scientific Objectives</h3>
        <p className="text-xs text-slate-600 leading-relaxed">
          AquaPredict delivers an explainable geospatial decision-support system that unifies historical hydrological time-series observations, 
          spaceborne optical remote sensing, and machine learning models to forecast water table dynamics, monitor surface reservoirs, 
          and screen district-scale vulnerability across five priority Telangana districts: <strong>Hyderabad, Rangareddy, Medchal-Malkajgiri, Sangareddy, and Siddipet</strong>.
        </p>
      </div>

      {/* Data Source Registry */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-xs space-y-4">
        <h3 className="text-base font-bold text-slate-900">Official Datasets & Portal Provenance</h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
          {/* Source 1 */}
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-2">
            <div className="flex items-center justify-between">
              <span className="font-bold text-slate-900 flex items-center">
                <CloudRain size={16} className="text-blue-500 mr-1.5" />
                <span>IMD Daily District Rainfall</span>
              </span>
              <a 
                href="https://nwdp.nwic.gov.in/en/dataset/rainfall-daily-imd" 
                target="_blank" 
                rel="noreferrer"
                className="text-blue-600 hover:text-blue-800 flex items-center"
              >
                <span>NWDP Portal</span>
                <ExternalLink size={12} className="ml-1" />
              </a>
            </div>
            <p className="text-slate-600 leading-relaxed">
              Official district-wise daily rainfall observations compiled by India Meteorological Department (IMD) through the National Water Data Portal (NWIC).
            </p>
            <div className="text-[11px] text-slate-400">
              Coverage: All 33 Telangana districts • Units: mm
            </div>
          </div>

          {/* Source 2 */}
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-2">
            <div className="flex items-center justify-between">
              <span className="font-bold text-slate-900 flex items-center">
                <Activity size={16} className="text-cyan-500 mr-1.5" />
                <span>Telangana Groundwater Telemetry & Manual</span>
              </span>
              <a 
                href="https://nwdp.nwic.gov.in/dataset/ground-water-level-manual-quarterly-telangana-gw-department" 
                target="_blank" 
                rel="noreferrer"
                className="text-blue-600 hover:text-blue-800 flex items-center"
              >
                <span>NWDP Portal</span>
                <ExternalLink size={12} className="ml-1" />
              </a>
            </div>
            <p className="text-slate-600 leading-relaxed">
              1,024 monitoring well stations monitored quarterly across Telangana by the Telangana Ground Water Department.
            </p>
            <div className="text-[11px] text-slate-400">
              Coverage: 1991–2025 • Target: Water table depth in mbgl
            </div>
          </div>

          {/* Source 3 */}
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-2">
            <div className="flex items-center justify-between">
              <span className="font-bold text-slate-900 flex items-center">
                <Database size={16} className="text-emerald-500 mr-1.5" />
                <span>Central Water Commission (CWC) Reservoirs</span>
              </span>
              <a 
                href="https://data.gov.in/catalog/reservoir" 
                target="_blank" 
                rel="noreferrer"
                className="text-blue-600 hover:text-blue-800 flex items-center"
              >
                <span>Data.gov.in</span>
                <ExternalLink size={12} className="ml-1" />
              </a>
            </div>
            <p className="text-slate-600 leading-relaxed">
              Daily live reservoir storage, full reservoir levels (FRL), and gross capacity metrics across Krishna and regional basins.
            </p>
            <div className="text-[11px] text-slate-400">
              Coverage: 2006–2025 • Target: Daily storage in MCM
            </div>
          </div>

          {/* Source 4 */}
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-2">
            <div className="flex items-center justify-between">
              <span className="font-bold text-slate-900 flex items-center">
                <Satellite size={16} className="text-purple-500 mr-1.5" />
                <span>Sentinel-2 L2A & NRSC Water Atlas</span>
              </span>
              <a 
                href="https://dataspace.copernicus.eu/" 
                target="_blank" 
                rel="noreferrer"
                className="text-blue-600 hover:text-blue-800 flex items-center"
              >
                <span>Copernicus</span>
                <ExternalLink size={12} className="ml-1" />
              </a>
            </div>
            <p className="text-slate-600 leading-relaxed">
              Copernicus Sentinel-2 Level-2A MultiSpectral surface reflectance (Green Band 3, NIR Band 8) for NDWI surface extent extraction at 10m resolution.
            </p>
            <div className="text-[11px] text-slate-400">
              Target: Himayat Sagar & Osman Sagar reservoirs (MGRS Tile 44QKE)
            </div>
          </div>
        </div>
      </div>

      {/* Limitations & Roadmap */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-xs space-y-3">
        <h3 className="text-base font-bold text-slate-900">Documented Limitations & Research Roadmap</h3>
        <ul className="list-disc list-inside text-xs text-slate-600 space-y-1.5 leading-relaxed">
          <li><strong>Quarterly Subsurface Resolution:</strong> Groundwater observations are collected quarterly; short-term intra-month fluctuations cannot be directly observed from manual well measurements without high-density hourly telemetry piezometers.</li>
          <li><strong>Optical Cloud Occlusion:</strong> Optical remote sensing (Sentinel-2) is constrained during heavy monsoon overcast events; integration of SAR (Sentinel-1 / RISAT C-band radar) is planned for future rainy season surface water mapping.</li>
          <li><strong>Precipitation Predictability:</strong> As confirmed in the Model Laboratory, daily rainfall exhibits high stochastic variance; AquaPredict uses official IMD climatological normals and observations rather than claiming unvalidated long-term daily weather forecasts.</li>
        </ul>
      </div>
    </div>
  );
}
