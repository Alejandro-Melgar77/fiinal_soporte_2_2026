import React, { useState } from 'react';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { TrendingUp, Layers } from 'lucide-react';
import type { ProyeccionesData } from '../types';

interface Props {
  data: ProyeccionesData;
}

type HorizonKey = 'h1' | 'h2' | 'h3';
type GranKey = 'hora' | 'dia' | 'mes' | 'semestre';

export const ProjectionsView: React.FC<Props> = ({ data }) => {
  const [selectedH, setSelectedH] = useState<HorizonKey>('h3');
  const [gran, setGran] = useState<GranKey>('mes');

  const hInfo = data.resumen_horizontes.find((h) => h.id === selectedH)!;
  const baseInfo = data.resumen_horizontes[0];

  const horizonField = selectedH === 'h1' ? 'ventas_h1' : selectedH === 'h2' ? 'ventas_h2' : 'ventas_h3';
  const horizonLabel = hInfo.nombre;

  const buildSeries = () => {
    if (gran === 'hora') {
      return data.horaria.map((r) => ({
        label: r.etiqueta,
        actual: +(r.ventas_actual / 1e6).toFixed(1),
        proyectado: +(r[horizonField] / 1e6).toFixed(1),
      }));
    }
    if (gran === 'dia') {
      // Agrupado cada 7 días o últimos 60 días para legibilidad, o serie completa
      return data.diaria.filter((_, idx) => idx % 3 === 0).map((r) => ({
        label: r.fecha.slice(5),
        actual: +(r.ventas_actual / 1e6).toFixed(2),
        proyectado: +(r[horizonField] / 1e6).toFixed(2),
      }));
    }
    if (gran === 'semestre') {
      return data.semestral.map((r) => ({
        label: r.etiqueta,
        actual: +(r.ventas_actual / 1e6).toFixed(1),
        proyectado: +(r[horizonField] / 1e6).toFixed(1),
      }));
    }
    return data.mensual.map((r) => ({
      label: r.nombre_mes.slice(0, 3),
      actual: +(r.ventas_actual / 1e6).toFixed(1),
      proyectado: +(r[horizonField] / 1e6).toFixed(1),
    }));
  };

  const chartData = buildSeries();

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div className="section-header">
        <div>
          <h2 className="section-title">Proyecciones por Fases de Implementación (Actual vs. Soluciones)</h2>
          <p className="section-desc">
            Simula cómo evolucionan los KPIs y la curva de ventas en cada granularidad tras ejecutar los 3 Horizontes
          </p>
        </div>
        <div className="controls-bar" role="group" aria-label="Seleccionar Horizonte proyectado">
          {(['h1', 'h2', 'h3'] as HorizonKey[]).map((hk) => (
            <button
              key={hk}
              type="button"
              className={`btn ${selectedH === hk ? 'primary' : ''}`}
              onClick={() => setSelectedH(hk)}
            >
              {hk === 'h1' ? 'Horizonte 1 (Sem 1–4)' : hk === 'h2' ? 'Horizonte 2 (Mes 2–4)' : 'Horizonte 3 (Mes 4–9)'}
            </button>
          ))}
        </div>
      </div>

      {/* Comparativa KPIs Base vs Horizonte seleccionado */}
      <div className="kpi-grid">
        <div className="kpi-card success">
          <div className="kpi-label"><TrendingUp size={16} aria-hidden="true" /> Margen Bruto Proyectado</div>
          <div className="kpi-value">{(hInfo.margen_bruto / 1e6).toLocaleString('es-ES', { maximumFractionDigits: 1 })} M</div>
          <div className="kpi-sub">
            Base: {(baseInfo.margen_bruto / 1e6).toLocaleString('es-ES', { maximumFractionDigits: 1 })} M · Margen%: {baseInfo.margen_pct}% → <strong>{hInfo.margen_pct}%</strong>
          </div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label"><Layers size={16} aria-hidden="true" /> Transacciones Limpias</div>
          <div className="kpi-value">{hInfo.txns_limpias_pct}%</div>
          <div className="kpi-sub">Desde {baseInfo.txns_limpias_pct}% actual (bloqueo POS + MDM + ERP)</div>
        </div>
        <div className="kpi-card success">
          <div className="kpi-label">Cobertura Stock Promedio</div>
          <div className="kpi-value">{hInfo.dias_cobertura_stock} días</div>
          <div className="kpi-sub">Desde {baseInfo.dias_cobertura_stock} días actuales (reorden dinámico)</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Brecha Productividad ft²</div>
          <div className="kpi-value">{hInfo.brecha_productividad_ft2}x</div>
          <div className="kpi-sub">Desde {baseInfo.brecha_productividad_ft2}x actual · Exposición crédito: {hInfo.ratio_credito_prom}x</div>
        </div>
      </div>

      {/* Gráfico comparativo con selector de granularidad */}
      <div className="card">
        <div className="section-header">
          <h3 className="card-title">Comparativa Temporal: Actual 2025 vs. {horizonLabel}</h3>
          <div className="controls-bar" role="group" aria-label="Granularidad de proyección">
            {(['hora', 'dia', 'mes', 'semestre'] as GranKey[]).map((g) => (
              <button
                key={g}
                type="button"
                className={`btn ${gran === g ? 'active' : ''}`}
                onClick={() => setGran(g)}
              >
                {g === 'hora' ? 'Por Hora' : g === 'dia' ? 'Diaria (2025)' : g === 'mes' ? 'Mensual' : 'Semestral'}
              </button>
            ))}
          </div>
        </div>

        <div style={{ width: '100%', height: 340 }}>
          <ResponsiveContainer>
            {gran === 'semestre' ? (
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="label" />
                <YAxis unit="M" />
                <Tooltip formatter={(v: number) => `${v.toLocaleString('es-ES')} M`} />
                <Legend />
                <Bar dataKey="actual" name="Actual 2025 (M)" fill="#64748b" />
                <Bar dataKey="proyectado" name={`${horizonLabel} (M)`} fill="#047857" />
              </BarChart>
            ) : (
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                <YAxis unit="M" />
                <Tooltip formatter={(v: number) => `${v.toLocaleString('es-ES')} M`} />
                <Legend />
                <Line type="monotone" dataKey="actual" name="Actual 2025 (M)" stroke="#64748b" strokeWidth={2} dot={gran !== 'dia'} />
                <Line type="monotone" dataKey="proyectado" name={`${horizonLabel} (M)`} stroke="#047857" strokeWidth={2.5} dot={gran !== 'dia'} />
              </LineChart>
            )}
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};
