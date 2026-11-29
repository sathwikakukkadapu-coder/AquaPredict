"""
AquaPredict Water Digital Twin / Scenario Simulator Service
Executes mass-balance hydrological scenario simulation:
Next Storage = Previous Storage + Inflow - Demand - Evaporation
Clearly distinguishes illustrative simulation models from actual observational data.
"""

from typing import Dict, Any, List
from app.schemas.water_schemas import SimulatorRequest, SimulatorResponse, ScenarioTimelinePoint

class SimulatorService:
    # Typical monthly climatological inflows (MCM), demands (MCM), and evaporation rates for Telangana study basins
    MONTHLY_PROFILE = [
        {"name": "Jan", "inflow_fraction": 0.02, "evap_pct": 3.0, "demand_factor": 0.9},
        {"name": "Feb", "inflow_fraction": 0.01, "evap_pct": 4.0, "demand_factor": 1.0},
        {"name": "Mar", "inflow_fraction": 0.01, "evap_pct": 5.5, "demand_factor": 1.15},
        {"name": "Apr", "inflow_fraction": 0.01, "evap_pct": 6.5, "demand_factor": 1.25},
        {"name": "May", "inflow_fraction": 0.02, "evap_pct": 7.5, "demand_factor": 1.3},
        {"name": "Jun", "inflow_fraction": 0.10, "evap_pct": 5.0, "demand_factor": 1.1},
        {"name": "Jul", "inflow_fraction": 0.25, "evap_pct": 3.5, "demand_factor": 0.9},
        {"name": "Aug", "inflow_fraction": 0.30, "evap_pct": 3.0, "demand_factor": 0.85},
        {"name": "Sep", "inflow_fraction": 0.18, "evap_pct": 3.2, "demand_factor": 0.85},
        {"name": "Oct", "inflow_fraction": 0.06, "evap_pct": 3.8, "demand_factor": 0.95},
        {"name": "Nov", "inflow_fraction": 0.03, "evap_pct": 3.2, "demand_factor": 0.9},
        {"name": "Dec", "inflow_fraction": 0.01, "evap_pct": 2.8, "demand_factor": 0.85}
    ]

    def run_simulation(self, req: SimulatorRequest) -> SimulatorResponse:
        # Reference capacity for study district water system: ~500 MCM total regional active capacity
        total_capacity_mcm = 500.0
        
        # Inflows & Demands
        baseline_annual_inflow = 380.0 # MCM
        baseline_annual_demand = 310.0 # MCM
        
        starting_storage_mcm = (req.starting_storage_pct / 100.0) * total_capacity_mcm
        
        # State tracking
        curr_base = starting_storage_mcm
        curr_sim = starting_storage_mcm
        curr_stress = starting_storage_mcm
        
        timeline: List[ScenarioTimelinePoint] = []
        
        sim_inflow_factor = 1.0 + (req.rainfall_change_pct / 100.0)
        sim_demand_factor = 1.0 + (req.demand_change_pct / 100.0)
        stress_inflow_factor = min(sim_inflow_factor, 0.70) # Combined stress
        stress_demand_factor = max(sim_demand_factor, 1.20)
        
        min_sim_pct = req.starting_storage_pct
        depletion_month = None
        
        for m_idx in range(req.duration_months):
            prof = self.MONTHLY_PROFILE[m_idx % 12]
            month_name = prof["name"]
            
            # Base month volumes
            m_inflow_base = baseline_annual_inflow * prof["inflow_fraction"]
            m_demand_base = (baseline_annual_demand / 12.0) * prof["demand_factor"]
            m_evap_base = curr_base * (prof["evap_pct"] / 100.0)
            
            # 1. Baseline Step
            curr_base = max(0.0, min(total_capacity_mcm, curr_base + m_inflow_base - m_demand_base - m_evap_base))
            
            # 2. Simulated Step (User-selected adjustment)
            m_inflow_sim = m_inflow_base * sim_inflow_factor
            m_demand_sim = m_demand_base * sim_demand_factor
            m_evap_sim = curr_sim * (prof["evap_pct"] / 100.0)
            curr_sim = max(0.0, min(total_capacity_mcm, curr_sim + m_inflow_sim - m_demand_sim - m_evap_sim))
            
            # 3. Severe Stress Step (Drought + Demand Surge)
            m_inflow_stress = m_inflow_base * stress_inflow_factor
            m_demand_stress = m_demand_base * stress_demand_factor
            m_evap_stress = curr_stress * (prof["evap_pct"] / 100.0)
            curr_stress = max(0.0, min(total_capacity_mcm, curr_stress + m_inflow_stress - m_demand_stress - m_evap_stress))
            
            sim_pct = round((curr_sim / total_capacity_mcm) * 100.0, 1)
            base_pct = round((curr_base / total_capacity_mcm) * 100.0, 1)
            stress_pct = round((curr_stress / total_capacity_mcm) * 100.0, 1)
            
            if sim_pct < min_sim_pct:
                min_sim_pct = sim_pct
            if sim_pct <= 15.0 and depletion_month is None:
                depletion_month = m_idx + 1
                
            timeline.append(ScenarioTimelinePoint(
                month=m_idx + 1,
                month_name=f"{month_name} (M{m_idx+1})",
                baseline_storage_pct=base_pct,
                simulated_storage_pct=sim_pct,
                stress_storage_pct=stress_pct,
                inflow_mcm=round(m_inflow_sim, 2),
                demand_mcm=round(m_demand_sim, 2),
                evaporation_mcm=round(m_evap_sim, 2)
            ))
            
        metrics = {
            "initial_storage_mcm": round(starting_storage_mcm, 1),
            "final_simulated_storage_pct": timeline[-1].simulated_storage_pct if timeline else 0.0,
            "minimum_storage_reached_pct": min_sim_pct,
            "critical_buffer_breached": min_sim_pct <= 20.0,
            "months_until_critical_threshold": depletion_month if depletion_month else "No Breach (>20% buffer maintained)",
            "water_balance_deficit_mcm": round(max(0.0, (20.0 - min_sim_pct) / 100.0 * total_capacity_mcm), 1)
        }
        
        return SimulatorResponse(
            district=req.district,
            parameters={
                "rainfall_change_pct": req.rainfall_change_pct,
                "demand_change_pct": req.demand_change_pct,
                "starting_storage_pct": req.starting_storage_pct,
                "duration_months": req.duration_months,
                "total_regional_capacity_mcm": total_capacity_mcm
            },
            timeline=timeline,
            metrics=metrics
        )

simulator_service = SimulatorService()
