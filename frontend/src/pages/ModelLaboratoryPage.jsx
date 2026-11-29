import React, { useState, useEffect } from 'react';
import { 
  FlaskConical, Cpu, BarChart2, ShieldCheck, 
  AlertCircle, CheckCircle2, FileText, ArrowUpRight
} from 'lucide-react';
import { fetchModelMetrics } from '../services/api';

export default function ModelLaboratoryPage() {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchModelMetrics()
      .then(res => {
        setMetrics(res);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  const gwModel = metrics?.models?.groundwater_forecasting || {};
  const resModel = metrics?.models?.reservoir_storage_forecasting || {};
  const rainModel = metrics?.models?.rainfall_forecasting_feasibility || {};

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs">
        <div className="flex items-center space-x-2 text-xs font-semibold text-blue-700 uppercase tracking-wider mb-1">
          <span>Model Laboratory</span>
          <span>•</span>
          <span>Algorithmic Benchmark & Audit</span>
        </div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">
          Machine Learning Model Laboratory
        </h1>
        <p className="text-xs text-slate-500 mt-1">
          Comprehensive evaluation of time-series machine learning models evaluated on out-of-time chronological test partitions.
        </p>

        <div className="mt-4 p-3 bg-slate-50 border border-slate-200 rounded-xl text-xs text-slate-700 flex items-start space-x-2">
          <ShieldCheck size={16} className="text-emerald-700 shrink-0 mt-0.5" />
          <p>
            <strong>Evaluation Standard:</strong> All models were trained using <strong>chronological splits</strong> without random shuffling, 
            guaranteeing zero future data leakage. Every candidate model is systematically benchmarked against persistence or seasonal naive baselines.
          </p>
        </div>
      </div>

      {/* Model 1: Groundwater Depth Model */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 border-b border-slate-100 pb-3">
          <div>
            <span className="text-xs font-bold text-blue-600 uppercase">Model 1 • Hydrogeology</span>
            <h3 className="text-lg font-bold text-slate-900">Groundwater Depth Forecaster (mbgl)</h3>
            <p className="text-xs text-slate-500">Train: {gwModel.training_window} • Test: {gwModel.testing_window}</p>
          </div>
          <div className="text-xs font-bold bg-blue-50 text-blue-700 px-3 py-1.5 rounded-lg border border-blue-200">
            Selected: {gwModel.selected_best_model} (R² = {gwModel.best_performance?.r2_score})
          </div>
        </div>

        {/* Algorithm Comparison Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-50 text-slate-500 uppercase border-b border-slate-200">
              <tr>
                <th className="px-4 py-3 font-semibold">Algorithm Candidate</th>
                <th className="px-4 py-3 font-semibold">MAE (mbgl)</th>
                <th className="px-4 py-3 font-semibold">RMSE (mbgl)</th>
                <th className="px-4 py-3 font-semibold">R² Score</th>
                <th className="px-4 py-3 font-semibold">MAPE (%)</th>
                <th className="px-4 py-3 font-semibold">Evaluation Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {gwModel.algorithm_comparison?.map((m, i) => (
                <tr key={i} className={m.model === gwModel.selected_best_model ? "bg-blue-50/50 font-semibold text-blue-900" : "hover:bg-slate-50/80"}>
                  <td className="px-4 py-3 font-medium text-slate-900">{m.model}</td>
                  <td className="px-4 py-3">{m.mae_mbgl} m</td>
                  <td className="px-4 py-3">{m.rmse_mbgl} m</td>
                  <td className="px-4 py-3 font-bold text-slate-900">{m.r2_score}</td>
                  <td className="px-4 py-3">{m.mape_percent}%</td>
                  <td className="px-4 py-3">
                    {m.model === gwModel.selected_best_model ? (
                      <span className="bg-blue-100 text-blue-800 px-2 py-0.5 rounded font-bold">Selected Best</span>
                    ) : (
                      <span className="text-slate-500">Benchmarked</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <p className="text-xs text-slate-600 bg-slate-50 p-3 rounded-xl border border-slate-200 leading-relaxed">
          <strong>Scientific Finding:</strong> {gwModel.scientific_conclusion}
        </p>

        {/* Visual Inspection Plots */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
          <div className="border border-slate-200 rounded-xl overflow-hidden p-2 bg-slate-50">
            <div className="text-xs font-bold text-slate-700 mb-1 px-1">Actual vs Predicted Scatter Plot</div>
            <img 
              src="/plots/groundwater_actual_vs_predicted.png" 
              alt="Actual vs Predicted Groundwater Depth" 
              className="w-full rounded-lg shadow-xs"
            />
          </div>
          <div className="border border-slate-200 rounded-xl overflow-hidden p-2 bg-slate-50">
            <div className="text-xs font-bold text-slate-700 mb-1 px-1">Residual Error Distribution</div>
            <img 
              src="/plots/groundwater_residuals.png" 
              alt="Groundwater Depth Residuals" 
              className="w-full rounded-lg shadow-xs"
            />
          </div>
        </div>
      </div>

      {/* Model 2: Reservoir Storage Forecaster */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 border-b border-slate-100 pb-3">
          <div>
            <span className="text-xs font-bold text-emerald-600 uppercase">Model 2 • Surface Storage</span>
            <h3 className="text-lg font-bold text-slate-900">Reservoir Storage Forecaster (MCM)</h3>
            <p className="text-xs text-slate-500">Train: {resModel.training_window} • Test: {resModel.testing_window}</p>
          </div>
          <div className="text-xs font-bold bg-emerald-50 text-emerald-700 px-3 py-1.5 rounded-lg border border-emerald-200">
            Selected: {resModel.selected_best_model} (R² = {resModel.best_performance?.r2_score})
          </div>
        </div>

        {/* Algorithm Comparison Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-50 text-slate-500 uppercase border-b border-slate-200">
              <tr>
                <th className="px-4 py-3 font-semibold">Algorithm Candidate</th>
                <th className="px-4 py-3 font-semibold">MAE (MCM)</th>
                <th className="px-4 py-3 font-semibold">RMSE (MCM)</th>
                <th className="px-4 py-3 font-semibold">R² Score</th>
                <th className="px-4 py-3 font-semibold">MAPE (%)</th>
                <th className="px-4 py-3 font-semibold">Evaluation Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {resModel.algorithm_comparison?.map((m, i) => (
                <tr key={i} className={m.model === resModel.selected_best_model ? "bg-emerald-50/50 font-semibold text-emerald-900" : "hover:bg-slate-50/80"}>
                  <td className="px-4 py-3 font-medium text-slate-900">{m.model}</td>
                  <td className="px-4 py-3">{m.mae_mcm} MCM</td>
                  <td className="px-4 py-3">{m.rmse_mcm} MCM</td>
                  <td className="px-4 py-3 font-bold text-slate-900">{m.r2_score}</td>
                  <td className="px-4 py-3">{m.mape_percent}%</td>
                  <td className="px-4 py-3">
                    {m.model === resModel.selected_best_model ? (
                      <span className="bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded font-bold">Selected Best</span>
                    ) : (
                      <span className="text-slate-500">Benchmarked</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Visual Inspection Plots */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
          <div className="border border-slate-200 rounded-xl overflow-hidden p-2 bg-slate-50">
            <div className="text-xs font-bold text-slate-700 mb-1 px-1">Actual vs Predicted Storage (MCM)</div>
            <img 
              src="/plots/reservoir_actual_vs_predicted.png" 
              alt="Actual vs Predicted Reservoir Storage" 
              className="w-full rounded-lg shadow-xs"
            />
          </div>
          <div className="border border-slate-200 rounded-xl overflow-hidden p-2 bg-slate-50">
            <div className="text-xs font-bold text-slate-700 mb-1 px-1">Residual Error Distribution (MCM)</div>
            <img 
              src="/plots/reservoir_residuals.png" 
              alt="Reservoir Storage Residuals" 
              className="w-full rounded-lg shadow-xs"
            />
          </div>
        </div>
      </div>

      {/* Model 3: Rainfall Predictability Audit */}
      <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-xs space-y-4">
        <div>
          <span className="text-xs font-bold text-amber-600 uppercase">Model 3 • Meteorology</span>
          <h3 className="text-lg font-bold text-slate-900">Precipitation Predictability & Physical Audit</h3>
          <p className="text-xs text-slate-500 mt-1">Honest assessment of short-term statistical rainfall predictability</p>
        </div>

        <div className="p-4 bg-amber-50 border border-amber-200 rounded-xl text-xs text-amber-900 space-y-2 leading-relaxed">
          <p>
            <strong>Hydrological Reality Check:</strong> Daily precipitation in tropical semi-arid zones exhibits extreme zero-inflation and intermittency. 
            Pure autoregressive tabular models cannot substitute physics-based Numerical Weather Prediction (NWP).
          </p>
          <p>
            {rainModel.scientific_conclusion}
          </p>
        </div>
      </div>
    </div>
  );
}
