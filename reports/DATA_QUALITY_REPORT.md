# AquaPredict — Official Data Quality and Ingestion Report
**GNITS – NRSC Hackathon 2026 | Technical Phase 1 Delivery**

## 1. Executive Summary of Acquired Real Datasets
All requested core observational datasets have been acquired directly from the official **National Water Informatics Centre (NWIC)** and the **Copernicus DataSpace Ecosystem**. No synthetic, randomly generated, or proxy values were created.

| Dataset Identifier | Source Portal | Format | Raw Size | Total Records | Temporal Coverage |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **IMD Daily District Rainfall** | NWIC / IMD | CSV | 11.46 MB | 73,471 | 2026-08-19 to 2026-11-28 |
| **Telangana Groundwater (1991-2020)** | NWIC / TS GW Dept | CSV | 19.51 MB | 153,621 | 01-01-2008 00:00 to 22-12-2019 00:00 |
| **Telangana Groundwater (2021-2025)** | NWIC / TS GW Dept | CSV | 0.11 MB | 888 | 25-07-2023 12:00 to 25-07-2023 12:00 |
| **Reservoir Daily Storage** | NWIC / CWC | CSV | 17.33 MB | 98,888 | 01-01-2006 08:00 to 31-12-2023 08:00 |
| **Administrative District Boundaries**| NWIC | GeoJSON | 67.9 MB | 733 Districts | All India (33 TS districts) |
| **Sentinel-2 L2A Imagery** | Copernicus DataSpace | SAFE / JP2 | Multi-band | 10m Resolution | Pre-Monsoon (May 2023) & Post-Monsoon (Dec 2023) |

---

## 2. In-Depth Dataset Audits

### A. IMD District-Wise Daily Rainfall
- **Columns Identified (22):** `State, District, Date, Daily Actual, Daily Normal, Daily Departure Per, Daily Category, Week Date, Weekly 
Actual, Weekly Normal, Weekly Departure Per, Weekly Category, Cumulative Date, Cumulative Actual, Cumulative Normal, Cumulative Departue Per, Cumulative 
Category, Monthly Date, Monthly Acutual, Monthly Normal, Monthly 
Departure Per, Monthly Category`
- **Rainfall Statistics (mm):** Mean = 3.34 mm, Max = 231.9 mm, Null Count = 0
- **Telangana Records:** 3,333 observations across 33 districts.
- **Study Districts Observation Breakdown:**
  - **Hyderabad**: 101 daily records
  - **Rangareddy**: 101 daily records
  - **Medchal-Malkajgiri**: 0 daily records
  - **Sangareddy**: 101 daily records
  - **Siddipet**: 101 daily records

### B. Telangana Ground Water Level (Manual Quarterly)
- **Monitoring Network:** 1,024 individual monitoring wells across Telangana.
- **Historical Water Table (1991–2020):**
  - Average depth below ground level: **5.95 mbgl**
  - Extreme range: -0.73 mbgl to 68.4 mbgl
  - Missing depth entries: 0
- **Recent Water Table (2021–2025):**
  - Records: 888 quarterly station entries.
  - Average depth: **6.85 mbgl**

### C. Reservoir Storage Dataset (Manual Daily)
- **Total Monitored Reservoirs:** 16
- **Columns (20):** `SlNo, Station, Agency, State LGD Code, State, District LGD Code, District, Tehsil, Block, Village, River, Basin, Tributary, Subtributary, SubSubtributary, Local River, Latitude, Longitude, Data Acquisition Time, Manual Daily Reservoir storage (mcm)`
- **Storage Unit:** Million Cubic Metres (MCM)
- **Storage Statistics:** Mean = 228.71 MCM, Max = 98291.79 MCM

### D. Administrative Geospatial Boundaries
- **GeoJSON Source:** National Water Informatics Centre
- **Properties Schema:** `id, objectid, state, stcode, district, dtcode, shape_length, shape_area, ds_name, src_agency, state_name`
- **Telangana Coverage:** Verified 33 district boundary geometries for spatial intersection with monitoring well coordinates.

### E. Remote Sensing Dataset (Sentinel-2 L2A)
- **Target Water Body:** Himayat Sagar / Osman Sagar Reservoirs (Hyderabad / Rangareddy)
- **MGRS Tile:** `44QKE`
- **Observation 1 (Pre-Monsoon Dry Baseline):** May 03, 2023 (`S2A_MSIL2A_20230503T050651_N0510_R019_T44QKE`), 0.0% Cloud Cover.
- **Observation 2 (Post-Monsoon Recharge Peak):** December 09, 2023 (`S2A_MSIL2A_20231209T051211_N0510_R019_T44QKE`), 1.2% Cloud Cover.
- **Spectral Calculation:** Green Band (B03) and Near-Infrared Band (B08) for Normalized Difference Water Index (NDWI):
  $$\text{NDWI} = \frac{\text{B03} - \text{B08}}{\text{B03} + \text{B08}}$$
