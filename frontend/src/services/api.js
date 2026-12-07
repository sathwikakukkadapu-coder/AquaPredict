/**
 * AquaPredict Frontend API Client
 * Interacts with FastAPI backend endpoints when live, with seamless fallback
 * to validated pre-computed static JSON snapshots on static CDN hosts (e.g. Vercel).
 */

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api';
const STATIC_BASE = '/static-api';

let preferStaticFallback = false;

function slugify(name) {
  return String(name || '')
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '_')
    .replace(/^_+|_+$/g, '');
}

async function fetchJsonOrStatic(apiPath, staticFile, postTransform = null) {
  if (!preferStaticFallback) {
    try {
      const res = await fetch(`${API_BASE}${apiPath}`);
      const contentType = res.headers.get('content-type') || '';
      if (res.ok && contentType.includes('application/json')) {
        return await res.json();
      }
      if (!import.meta.env.VITE_API_BASE_URL) {
        preferStaticFallback = true;
      }
    } catch {
      if (!import.meta.env.VITE_API_BASE_URL) {
        preferStaticFallback = true;
      }
    }
  }

  const staticRes = await fetch(`${STATIC_BASE}/${staticFile}`);
  if (!staticRes.ok) {
    throw new Error(`Failed to fetch both live API (${apiPath}) and static snapshot (${staticFile})`);
  }
  const data = await staticRes.json();
  return postTransform ? postTransform(data) : data;
}

export async function fetchHealth() {
  return fetchJsonOrStatic('/health', 'health.json');
}

export async function fetchDistricts() {
  return fetchJsonOrStatic('/districts', 'districts.json');
}

export async function fetchDistrictsGeoJSON() {
  return fetchJsonOrStatic('/districts/geojson', 'districts_geojson.json');
}

export async function fetchDashboardSummary(district = 'Hyderabad') {
  return fetchJsonOrStatic(
    `/dashboard/summary?district=${encodeURIComponent(district)}`,
    `dashboard_summary_${slugify(district)}.json`
  );
}

export async function fetchRainfall(district = null, limit = 150) {
  let url = `/rainfall?limit=${limit}`;
  if (district) url += `&district=${encodeURIComponent(district)}`;
  const staticFile = district ? `rainfall_${slugify(district)}.json` : 'rainfall_all.json';
  return fetchJsonOrStatic(url, staticFile, (rows) =>
    Array.isArray(rows) && limit ? rows.slice(-limit) : rows
  );
}

export async function fetchGroundwater(district = null, limit = 200) {
  let url = `/groundwater?limit=${limit}`;
  if (district) url += `&district=${encodeURIComponent(district)}`;
  const staticFile = district ? `groundwater_${slugify(district)}.json` : 'groundwater_all.json';
  return fetchJsonOrStatic(url, staticFile, (rows) =>
    Array.isArray(rows) && limit ? rows.slice(-limit) : rows
  );
}

export async function fetchReservoirs(station = null, limit = 200) {
  let url = `/reservoirs?limit=${limit}`;
  if (station) url += `&station=${encodeURIComponent(station)}`;
  const staticFile = station ? `reservoirs_${slugify(station)}.json` : 'reservoirs_all.json';
  return fetchJsonOrStatic(url, staticFile, (rows) =>
    Array.isArray(rows) && limit ? rows.slice(-limit) : rows
  );
}

export async function fetchReservoirStations() {
  return fetchJsonOrStatic('/reservoirs/stations', 'reservoirs_stations.json');
}

export async function fetchSatelliteObservations() {
  return fetchJsonOrStatic('/satellite/observations', 'satellite_observations.json');
}

export async function fetchSatelliteWaterExtent() {
  return fetchJsonOrStatic('/satellite/water-extent', 'satellite_water_extent.json');
}

export async function fetchWaterStress(district = null) {
  let url = `/water-stress`;
  if (district) url += `?district=${encodeURIComponent(district)}`;
  return fetchJsonOrStatic(url, 'water_stress.json', (data) => {
    if (!district || !Array.isArray(data)) return data;
    const match = data.find((a) => a.district?.toLowerCase() === district.toLowerCase());
    return match || data[0];
  });
}

export async function fetchGroundwaterForecast(district = 'Hyderabad', quarters = 4) {
  return fetchJsonOrStatic(
    `/forecast/groundwater?district=${encodeURIComponent(district)}&quarters_ahead=${quarters}`,
    `forecast_groundwater_${slugify(district)}.json`,
    (res) => {
      if (res && Array.isArray(res.forecast_horizons)) {
        return {
          ...res,
          forecast_horizons: res.forecast_horizons.slice(0, Math.min(quarters, 4)),
        };
      }
      return res;
    }
  );
}

export async function fetchReservoirForecast(station = 'SRI SAILAM PROJECT', days = 30) {
  return fetchJsonOrStatic(
    `/forecast/reservoir?station=${encodeURIComponent(station)}&days_ahead=${days}`,
    `forecast_reservoir_${slugify(station)}.json`,
    (res) => {
      if (res && Array.isArray(res.daily_projections)) {
        return {
          ...res,
          daily_projections: res.daily_projections.slice(0, Math.min(days, 60)),
        };
      }
      return res;
    }
  );
}

export async function fetchModelMetrics() {
  return fetchJsonOrStatic('/models/metrics', 'models_metrics.json');
}

const MONTHLY_PROFILE = [
  { name: 'Jan', inflow_fraction: 0.02, evap_pct: 3.0, demand_factor: 0.9 },
  { name: 'Feb', inflow_fraction: 0.01, evap_pct: 4.0, demand_factor: 1.0 },
  { name: 'Mar', inflow_fraction: 0.01, evap_pct: 5.5, demand_factor: 1.15 },
  { name: 'Apr', inflow_fraction: 0.01, evap_pct: 6.5, demand_factor: 1.25 },
  { name: 'May', inflow_fraction: 0.02, evap_pct: 7.5, demand_factor: 1.3 },
  { name: 'Jun', inflow_fraction: 0.10, evap_pct: 5.0, demand_factor: 1.1 },
  { name: 'Jul', inflow_fraction: 0.25, evap_pct: 3.5, demand_factor: 0.9 },
  { name: 'Aug', inflow_fraction: 0.30, evap_pct: 3.0, demand_factor: 0.85 },
  { name: 'Sep', inflow_fraction: 0.18, evap_pct: 3.2, demand_factor: 0.85 },
  { name: 'Oct', inflow_fraction: 0.06, evap_pct: 3.8, demand_factor: 0.95 },
  { name: 'Nov', inflow_fraction: 0.03, evap_pct: 3.2, demand_factor: 0.9 },
  { name: 'Dec', inflow_fraction: 0.01, evap_pct: 2.8, demand_factor: 0.85 },
];

function computeLocalMassBalanceSimulation(req) {
  const totalCapacityMcm = 500.0;
  const baselineAnnualInflow = 380.0;
  const baselineAnnualDemand = 310.0;

  const startingPct = Number(req.starting_storage_pct ?? 65);
  const rainfallChangePct = Number(req.rainfall_change_pct ?? 0);
  const demandChangePct = Number(req.demand_change_pct ?? 0);
  const durationMonths = Number(req.duration_months ?? 12);

  const startingStorageMcm = (startingPct / 100.0) * totalCapacityMcm;
  let currBase = startingStorageMcm;
  let currSim = startingStorageMcm;
  let currStress = startingStorageMcm;

  const simInflowFactor = 1.0 + rainfallChangePct / 100.0;
  const simDemandFactor = 1.0 + demandChangePct / 100.0;
  const stressInflowFactor = Math.min(simInflowFactor, 0.70);
  const stressDemandFactor = Math.max(simDemandFactor, 1.20);

  let minSimPct = startingPct;
  let depletionMonth = null;
  const timeline = [];

  for (let mIdx = 0; mIdx < durationMonths; mIdx++) {
    const prof = MONTHLY_PROFILE[mIdx % 12];
    const mInflowBase = baselineAnnualInflow * prof.inflow_fraction;
    const mDemandBase = (baselineAnnualDemand / 12.0) * prof.demand_factor;

    const mEvapBase = currBase * (prof.evap_pct / 100.0);
    currBase = Math.max(0.0, Math.min(totalCapacityMcm, currBase + mInflowBase - mDemandBase - mEvapBase));

    const mInflowSim = mInflowBase * simInflowFactor;
    const mDemandSim = mDemandBase * simDemandFactor;
    const mEvapSim = currSim * (prof.evap_pct / 100.0);
    currSim = Math.max(0.0, Math.min(totalCapacityMcm, currSim + mInflowSim - mDemandSim - mEvapSim));

    const mInflowStress = mInflowBase * stressInflowFactor;
    const mDemandStress = mDemandBase * stressDemandFactor;
    const mEvapStress = currStress * (prof.evap_pct / 100.0);
    currStress = Math.max(0.0, Math.min(totalCapacityMcm, currStress + mInflowStress - mDemandStress - mEvapStress));

    const simPct = Math.round((currSim / totalCapacityMcm) * 1000) / 10;
    const basePct = Math.round((currBase / totalCapacityMcm) * 1000) / 10;
    const stressPct = Math.round((currStress / totalCapacityMcm) * 1000) / 10;

    if (simPct < minSimPct) minSimPct = simPct;
    if (simPct <= 15.0 && depletionMonth === null) depletionMonth = mIdx + 1;

    timeline.push({
      month: mIdx + 1,
      month_name: `${prof.name} (M${mIdx + 1})`,
      baseline_storage_pct: basePct,
      simulated_storage_pct: simPct,
      stress_storage_pct: stressPct,
      inflow_mcm: Math.round(mInflowSim * 100) / 100,
      demand_mcm: Math.round(mDemandSim * 100) / 100,
      evaporation_mcm: Math.round(mEvapSim * 100) / 100,
    });
  }

  return {
    district: req.district || 'Hyderabad',
    parameters: {
      rainfall_change_pct: rainfallChangePct,
      demand_change_pct: demandChangePct,
      starting_storage_pct: startingPct,
      duration_months: durationMonths,
      total_regional_capacity_mcm: totalCapacityMcm,
    },
    timeline,
    metrics: {
      initial_storage_mcm: Math.round(startingStorageMcm * 10) / 10,
      final_simulated_storage_pct: timeline.length ? timeline[timeline.length - 1].simulated_storage_pct : 0.0,
      minimum_storage_reached_pct: minSimPct,
      critical_buffer_breached: minSimPct <= 20.0,
      months_until_critical_threshold: depletionMonth || 'No Breach (>20% buffer maintained)',
      water_balance_deficit_mcm: Math.round(Math.max(0.0, ((20.0 - minSimPct) / 100.0) * totalCapacityMcm) * 10) / 10,
    },
  };
}

export async function runSimulator(payload) {
  if (!preferStaticFallback) {
    try {
      const res = await fetch(`${API_BASE}/simulator/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const contentType = res.headers.get('content-type') || '';
      if (res.ok && contentType.includes('application/json')) {
        return await res.json();
      }
      if (!import.meta.env.VITE_API_BASE_URL) {
        preferStaticFallback = true;
      }
    } catch {
      if (!import.meta.env.VITE_API_BASE_URL) {
        preferStaticFallback = true;
      }
    }
  }
  return computeLocalMassBalanceSimulation(payload);
}

export async function fetchDataQuality() {
  return fetchJsonOrStatic('/data-quality', 'data_quality.json');
}
