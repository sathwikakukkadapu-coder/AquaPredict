/**
 * AquaPredict Frontend API Client
 * Interacts with FastAPI backend endpoints.
 */

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api';

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/health`);
  return res.json();
}

export async function fetchDistricts() {
  const res = await fetch(`${API_BASE}/districts`);
  return res.json();
}

export async function fetchDistrictsGeoJSON() {
  const res = await fetch(`${API_BASE}/districts/geojson`);
  return res.json();
}

export async function fetchDashboardSummary(district = 'Hyderabad') {
  const res = await fetch(`${API_BASE}/dashboard/summary?district=${encodeURIComponent(district)}`);
  return res.json();
}

export async function fetchRainfall(district = null, limit = 150) {
  let url = `${API_BASE}/rainfall?limit=${limit}`;
  if (district) url += `&district=${encodeURIComponent(district)}`;
  const res = await fetch(url);
  return res.json();
}

export async function fetchGroundwater(district = null, limit = 200) {
  let url = `${API_BASE}/groundwater?limit=${limit}`;
  if (district) url += `&district=${encodeURIComponent(district)}`;
  const res = await fetch(url);
  return res.json();
}

export async function fetchReservoirs(station = null, limit = 200) {
  let url = `${API_BASE}/reservoirs?limit=${limit}`;
  if (station) url += `&station=${encodeURIComponent(station)}`;
  const res = await fetch(url);
  return res.json();
}

export async function fetchReservoirStations() {
  const res = await fetch(`${API_BASE}/reservoirs/stations`);
  return res.json();
}

export async function fetchSatelliteObservations() {
  const res = await fetch(`${API_BASE}/satellite/observations`);
  return res.json();
}

export async function fetchSatelliteWaterExtent() {
  const res = await fetch(`${API_BASE}/satellite/water-extent`);
  return res.json();
}

export async function fetchWaterStress(district = null) {
  let url = `${API_BASE}/water-stress`;
  if (district) url += `?district=${encodeURIComponent(district)}`;
  const res = await fetch(url);
  return res.json();
}

export async function fetchGroundwaterForecast(district = 'Hyderabad', quarters = 4) {
  const res = await fetch(`${API_BASE}/forecast/groundwater?district=${encodeURIComponent(district)}&quarters_ahead=${quarters}`);
  return res.json();
}

export async function fetchReservoirForecast(station = 'SRI SAILAM PROJECT', days = 30) {
  const res = await fetch(`${API_BASE}/forecast/reservoir?station=${encodeURIComponent(station)}&days_ahead=${days}`);
  return res.json();
}

export async function fetchModelMetrics() {
  const res = await fetch(`${API_BASE}/models/metrics`);
  return res.json();
}

export async function runSimulator(payload) {
  const res = await fetch(`${API_BASE}/simulator/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  return res.json();
}

export async function fetchDataQuality() {
  const res = await fetch(`${API_BASE}/data-quality`);
  return res.json();
}
