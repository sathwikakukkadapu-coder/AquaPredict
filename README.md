# AquaPredict 🌊🛰️
**Satellite-Assisted AI-Based Water Availability Forecasting and Geospatial Scarcity Assessment System**  
*GNITS – NRSC Hackathon 2026 (In Collaboration with the National Remote Sensing Centre, ISRO)*

---

## 1. System Overview & Research Purpose

AquaPredict is a full-stack, research-oriented geospatial water intelligence platform developed for the semi-arid regions of **Telangana, India**. Focusing initially on five priority districts—**Hyderabad, Rangareddy, Medchal-Malkajgiri, Sangareddy, and Siddipet**—AquaPredict unifies multi-source ground hydrological telemetry, spaceborne optical remote sensing, chronological machine learning models, and a mass-balance digital twin to provide transparent, explainable decision support for water resource managers.

> **Scientific Integrity Standard:** AquaPredict operates entirely on authoritative datasets acquired directly from the National Water Informatics Centre (NWIC), India Meteorological Department (IMD), Telangana Ground Water Department, and Copernicus DataSpace Ecosystem (Sentinel-2 L2A). Zero synthetic observations or fabricated accuracy metrics are present.

---

## 2. System Architecture & Workflows

### A. High-Level System Architecture
```mermaid
flowchart TD
    subgraph Data Layer
        D1["IMD Daily Rainfall (NWIC)"]
        D2["Telangana Groundwater Telemetry (1991-2025)"]
        D3["Central Water Commission Reservoirs (2006-2025)"]
        D4["Sentinel-2 L2A Surface Reflectance (ESA)"]
        D5["Telangana District Boundaries GeoJSON (NWIC)"]
    end

    subgraph Data Engineering & Preprocessing
        P1["Data Cleaning & District Name Normalization"]
        P2["UTM 44N Metric Area Calculation & Geometry Repair"]
        P3["GeoPandas Spatial Join (Well Coordinates -> 2024 Boundaries)"]
        P4["Temporal Resampling (Daily Rainfall -> 90d Inflows)"]
        P5["Feature Engineering (Lags, YoY Lags, Moving Averages)"]
    end

    subgraph Intelligence Core
        ML1["Groundwater Forecaster (Linear Regression / RF / XGBoost)"]
        ML2["Reservoir Daily Storage Model (Random Forest R2=0.9975)"]
        RS1["Sentinel-2 NDWI Processor (10m Resolution)"]
        CWSI["Composite Water Scarcity Index (CWSI Engine)"]
        SIM["Hydrological Digital Twin (Mass-Balance Simulator)"]
    end

    subgraph FastAPI Backend
        API["FastAPI REST Endpoints (/api/dashboard, /api/forecast, /api/simulator)"]
    end

    subgraph React Scientific Dashboard
        FE1["Executive Dashboard & Multi-Layer Leaflet Map"]
        FE2["Rainfall, Groundwater & Reservoir Analytics Pages"]
        FE3["Satellite NDWI & Seasonal Expansion Inspector"]
        FE4["Water Stress Risk Choropleth & Indicator Drawer"]
        FE5["Interactive Water Balance Scenario Simulator"]
        FE6["Transparent Model Laboratory Audit & Plots"]
    end

    D1 & D2 & D3 & D4 & D5 --> P1 --> P2 --> P3 --> P4 --> P5
    P5 --> ML1 & ML2 & CWSI & SIM
    D4 --> RS1 --> CWSI
    ML1 & ML2 & RS1 & CWSI & SIM --> API --> FE1 & FE2 & FE3 & FE4 & FE5 & FE6
```

### B. Machine Learning Chronological Workflow
```mermaid
flowchart LR
    subgraph Time Series Data
        TS["Quarterly Telemetry (2007 - 2023)"]
    end

    subgraph Chronological Separation
        TR["Train Partition (2007Q4 - 2018Q4: 1,485 rows)"]
        TE["Out-of-Time Test Partition (2019Q1 - 2023Q3: 198 rows)"]
    end

    subgraph Benchmark Comparison
        BASE["Persistence Baseline (yt = yt-1)"]
        LR["Linear Regression (Selected Best)"]
        RF["Random Forest Regressor"]
        XGB["XGBoost Regressor"]
    end

    subgraph Validation
        METRICS["Metrics: MAE=1.547m, RMSE=2.101m, R2=0.7677"]
        PLOTS["Actual vs Predicted & Residual Plots"]
    end

    TS --> TR & TE
    TR --> BASE & LR & RF & XGB
    TE --> BASE & LR & RF & XGB
    BASE & LR & RF & XGB --> METRICS --> PLOTS
```

---

## 3. Machine Learning Model Benchmark

All models were evaluated on chronologically unseen future quarters (no future data leakage):

| Model Domain | Algorithm Architecture | Target Unit | Chronological Test Window | MAE | RMSE | $R^2$ Score | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Groundwater Depth** | Persistence Baseline | mbgl | 2019Q1 – 2023Q3 | 1.904 m | 2.438 m | 0.6874 | Benchmark |
| **Groundwater Depth** | **Linear Regression** | mbgl | 2019Q1 – 2023Q3 | **1.547 m** | **2.101 m** | **0.7677** | **Selected Best** |
| **Groundwater Depth** | Random Forest Regressor | mbgl | 2019Q1 – 2023Q3 | 1.589 m | 2.183 m | 0.7494 | Candidate |
| **Groundwater Depth** | XGBoost Regressor | mbgl | 2019Q1 – 2023Q3 | 1.639 m | 2.222 m | 0.7402 | Candidate |
| **Reservoir Storage** | Persistence Baseline | MCM | 2021 – 2025 | 3.480 MCM | 41.869 MCM | 0.9974 | Benchmark |
| **Reservoir Storage** | **Random Forest** | MCM | 2021 – 2025 | **3.572 MCM** | **41.205 MCM** | **0.9975** | **Selected Best** |
| **Daily Precipitation**| Climatological Baseline | mm | 2026 Oct – Nov | 2.099 mm | 4.088 mm | Baseline | Scientific Audit |

---

## 4. Multi-Criteria Water Scarcity Index (CWSI) Framework

The Composite Water Scarcity Index integrates four distinct physical indicators calibrated against regional hydrological thresholds:

$$\text{CWSI} = 0.25 \cdot S_{\text{rainfall}} + 0.35 \cdot S_{\text{groundwater}} + 0.25 \cdot S_{\text{reservoir}} + 0.15 \cdot S_{\text{satellite}}$$

- **Rainfall Departure ($S_{\text{rainfall}}$, 25%):** IMD 30-day deviation from seasonal normal ($>+20\%$ Excess to $<-60\%$ Severe Deficit).
- **Groundwater Depletion ($S_{\text{groundwater}}$, 35%):** Water table depth in mbgl ($<5$ m Safe to $>18$ m Over-Exploited).
- **Reservoir Buffer ($S_{\text{reservoir}}$, 25%):** Gross active capacity percentage ($>70\%$ Adequate to $<20\%$ Critical).
- **Surface Extent Loss ($S_{\text{satellite}}$, 15%):** Sentinel-2 optical water spread seasonal recharge ($>+25\%$ Strong to Negative Contraction).

**Classification Scale:**
- **Low Stress ($<35.0$):** Green `#10b981`
- **Moderate Stress ($35.0 - 54.9$):** Amber `#f59e0b`
- **High Stress ($55.0 - 74.9$):** Orange `#f97316`
- **Critical Stress ($\ge 75.0$):** Red `#ef4444`

---

## 5. Project Directory Structure

```
AquaPredict/
│
├── frontend/                     # React 18 + Vite + Tailwind + Leaflet UI
│   ├── src/
│   │   ├── components/           # Reusable UI widgets
│   │   ├── layouts/              # DashboardLayout with district selector & navigation
│   │   ├── pages/                # 10 dedicated pages
│   │   │   ├── LandingPage.jsx
│   │   │   ├── DashboardPage.jsx
│   │   │   ├── RainfallAnalyticsPage.jsx
│   │   │   ├── GroundwaterAnalyticsPage.jsx
│   │   │   ├── ReservoirMonitoringPage.jsx
│   │   │   ├── SatelliteIntelligencePage.jsx
│   │   │   ├── WaterStressMapPage.jsx
│   │   │   ├── DigitalTwinPage.jsx
│   │   │   ├── ModelLaboratoryPage.jsx
│   │   │   └── AboutSourcesPage.jsx
│   │   ├── services/api.js       # Centralized REST API client
│   │   └── App.jsx               # React Router configuration
│   └── package.json
│
├── backend/                      # Python FastAPI REST Server
│   ├── app/
│   │   ├── api/endpoints.py      # 14 REST endpoints
│   │   ├── config/settings.py    # Path & environment settings
│   │   ├── schemas/water_schemas.py # Pydantic v2 schemas
│   │   ├── services/             # DataService, ForecastService, SimulatorService
│   │   └── main.py               # FastAPI entrypoint & CORS middleware
│   └── requirements.txt
│
├── data/
│   ├── raw/                      # Downloaded official raw datasets
│   ├── processed/                # Harmonized, cleaned CSVs & GeoJSON layers
│   │   ├── telangana_districts.geojson
│   │   ├── rainfall_cleaned.csv
│   │   ├── groundwater_cleaned.csv
│   │   ├── reservoir_cleaned.csv
│   │   ├── groundwater_features.csv
│   │   ├── satellite_water_extent.geojson
│   │   └── water_stress_assessment.json
│   └── metadata/
│
├── ml/
│   ├── preprocessing/clean_datasets.py
│   ├── training/                 # Model training scripts
│   └── evaluation/evaluate_models.py
│
├── models/                       # Serialized Scikit-learn & XGBoost joblib files
├── reports/                      # Quality audits, metrics JSONs, and evaluation plots
├── tests/                        # 30 automated Pytest verification suites
└── README.md
```

---

## 6. Local Setup & Execution Guide

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm
- Windows 11 / Linux / macOS (16 GB RAM recommended)

### Step 1: Backend Installation & Startup
```powershell
# In project root
cd AquaPredict/backend
pip install -r requirements.txt

# Start FastAPI server on port 8000
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
Interactive Swagger API documentation is available at: `http://127.0.0.1:8000/docs`

### Step 2: Frontend Startup
```powershell
# In a separate terminal
cd AquaPredict/frontend
npm install
npm run dev
```
Open your browser at: `http://localhost:5173`

---

## 7. Automated Test Verification

Run the master test suite (30 unit, data-integrity, spatial, machine learning, and API endpoint tests):
```powershell
python -m pytest AquaPredict/tests/test_phase1_ingestion.py AquaPredict/tests/test_phase2_engineering.py AquaPredict/tests/test_phase3_ml.py AquaPredict/tests/test_phase5_api_direct.py -v
```

---

## 8. Authoritative References & Citations

1. **National Water Informatics Centre (NWIC):** Ministry of Jal Shakti, Government of India. *District-wise Daily Rainfall and Groundwater Observation Records*. [https://nwdp.nwic.gov.in](https://nwdp.nwic.gov.in)
2. **Central Water Commission (CWC):** *Reservoir Storage Monitoring System (RSMS)*. Ministry of Jal Shakti, Government of India.
3. **Copernicus Sentinel-2:** European Space Agency (ESA). *Sentinel-2 Level-2A Surface Reflectance Product Specification*. [https://dataspace.copernicus.eu](https://dataspace.copernicus.eu)
4. **McFeeters, S. K. (1996):** *The use of the Normalized Difference Water Index (NDWI) in the delineation of open water features*. International Journal of Remote Sensing, 17(7), 1425-1432.
5. **Telangana Ground Water Department:** *State Groundwater Monitoring Network & Aquifer Characterization Reports (1991–2025)*.
