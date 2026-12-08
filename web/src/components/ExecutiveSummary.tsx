import React from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  TrendingUp,
  ShieldAlert,
  CalendarClock,
  DollarSign,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts';
import type { ResumenEjecutivoData } from '../types';

interface Props {
  data: ResumenEjecutivoData;
}

const fmtM = (n: number) => `${(n / 1e6).toLocaleString('es-ES', { maximumFractionDigits: 1 })} M`;

export const ExecutiveSummary: React.FC<Props> = ({ data }) => {
  const { kpis_global: k, audit, soluciones_gantt, estadistica } = data;
  const dirtyPct = 100 - (k.transacciones_limpias / k.total_transacciones) * 100;
  const auditProblemas = audit.filter((a) => a.severidad !== 'INFO');

  const ganttColors: Record<string, string> = {
    'Horizonte 1 (Inmediato)': '#047857',
    'Horizonte 2 (Corto/Mediano)': '#1d4ed8',
    'Horizonte 3 (Largo Plazo)': '#6d28d9',
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div className="section-header">
        <div>
          <h2 className="section-title">Resumen Ejecutivo y Priorización de Problemas</h2>
          <p className="section-desc">
            Diagnóstico integral sobre {k.total_transacciones.toLocaleString('es-ES')} transacciones reales del año 2025
          </p>
        </div>
      </div>

      {/* KPIs principales */}
      <div className="kpi-grid">
        <div className="kpi-card">
          <div className="kpi-label"><DollarSign size={16} aria-hidden="true" /> Ventas Brutas 2025</div>
          <div className="kpi-value">{fmtM(k.ventas_totales)}</div>
          <div className="kpi-sub">{k.total_unidades.toLocaleString('es-ES')} unidades en {k.clientes_activos.toLocaleString('es-ES')} clientes</div>
        </div>
        <div className="kpi-card success">
          <div className="kpi-label"><TrendingUp size={16} aria-hidden="true" /> Margen Bruto Global</div>
          <div className="kpi-value">{fmtM(k.margen_bruto)}</div>
          <div className="kpi-sub">74.78% sobre ventas (Ticket prom: {k.ticket_promedio.toLocaleString('es-ES')})</div>
        </div>
        <div className="kpi-card danger">
          <div className="kpi-label"><ShieldAlert size={16} aria-hidden="true" /> Transacciones 100% Limpias</div>
          <div className="kpi-value">3.52%</div>
          <div className="kpi-sub">{dirtyPct.toFixed(2)}% presenta al menos 1 anomalía operativa o de control</div>
        </div>
        <div className="kpi-card warning">
          <div className="kpi-label"><AlertTriangle size={16} aria-hidden="true" /> Fuga en SKUs Inactivos</div>
          <div className="kpi-value">930.7 M</div>
          <div className="kpi-sub">106,026 ventas facturadas con productos dados de baja</div>
        </div>
      </div>

      {/* Gráfico de Auditoría + Hallazgos Estadísticos */}
      <div className="grid-2">
        <section className="card" aria-labelledby="chart-audit-title">
          <h3 id="chart-audit-title" className="card-title">
            <AlertTriangle size={18} aria-hidden="true" /> Porcentaje de Registros Afectados por Regla ETL
          </h3>
          <div style={{ width: '100%', height: 290 }}>
            <ResponsiveContainer>
              <BarChart data={auditProblemas} layout="vertical" margin={{ left: 10, right: 25 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" domain={[0, 105]} unit="%" />
                <YAxis type="category" dataKey="regla_calidad" width={210} tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v: number) => `${v.toFixed(2)}%`} />
                <Bar dataKey="porcentaje_sobre_total" radius={[0, 6, 6, 0]}>
                  {auditProblemas.map((entry) => (
                    <Cell
                      key={entry.audit_id}
                      fill={entry.severidad === 'CRÍTICA' ? '#be123c' : entry.severidad === 'ALTA' ? '#b45309' : '#1d4ed8'}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="card" aria-labelledby="stats-summary-title">
          <h3 id="stats-summary-title" className="card-title">
            <CheckCircle2 size={18} aria-hidden="true" /> Evidencia Estadística Clave (Por qué reestructurar)
          </h3>
          <div className="alert-box info">
            <strong>Programa de Lealtad sin efecto (ANOVA p = {estadistica.anova_loyalty_tier.p_value}):</strong>
            <span>Los clientes Bronze, Silver, Gold y Platinum gastan prácticamente igual (~86k/año) y usan Puntos por igual (Chi² p = {estadistica.chi2_tier_payment.p_value}).</span>
          </div>
          <div className="alert-box danger">
            <strong>Tiendas grandes subutilizadas (r = {estadistica.corr_sqft_productividad.r}):</strong>
            <span>A mayor superficie en pies², cae drásticamente la venta por pie². Express, Supermarket y Online venden lo mismo (~431 M/tienda, ANOVA p = {estadistica.anova_store_type.p_value}).</span>
          </div>
          <div className="alert-box success">
            <strong>Oportunidad de Optimización Lineal (+85.5 M/año):</strong>
            <span>Reasignando inventario hacia categorías de mayor aporte por peso y costo, el margen sube +1.33% sin gastar un peso extra en compras.</span>
          </div>
        </section>
      </div>

      {/* Tabla Priorizada de Problemas */}
      <section className="card" aria-labelledby="tabla-auditoria-title">
        <h3 id="tabla-auditoria-title" className="card-title">
          Matriz de Auditoría y Priorización de Problemas
        </h3>
        <div className="table-wrapper" tabIndex={0} role="region" aria-labelledby="tabla-auditoria-title">
          <table className="data-table">
            <thead>
              <tr>
                <th>Regla / Problema Detectado</th>
                <th>Tabla</th>
                <th>Registros</th>
                <th>% Afectado</th>
                <th>Impacto Monetario</th>
                <th>Severidad</th>
              </tr>
            </thead>
            <tbody>
              {audit.map((a) => (
                <tr key={a.audit_id}>
                  <th data-label="Regla">{a.regla_calidad}</th>
                  <td data-label="Tabla">{a.tabla_afectada}</td>
                  <td data-label="Registros">{a.registros_afectados.toLocaleString('es-ES')}</td>
                  <td data-label="% Afectado">{a.porcentaje_sobre_total.toFixed(2)}%</td>
                  <td data-label="Impacto">{a.impacto_monetario > 0 ? fmtM(a.impacto_monetario) : 'Estructural'}</td>
                  <td data-label="Severidad">
                    <span className={`pill ${a.severidad === 'CRÍTICA' ? 'critica' : a.severidad === 'ALTA' ? 'alta' : a.severidad === 'MEDIA' ? 'media' : 'ok'}`}>
                      {a.severidad === 'INFO' ? <CheckCircle2 size={13} aria-hidden="true" /> : <AlertTriangle size={13} aria-hidden="true" />}
                      {a.severidad}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Planificación Gantt de Soluciones Tecnológicas */}
      <section className="card" aria-labelledby="gantt-title">
        <div className="section-header">
          <div>
            <h3 id="gantt-title" className="card-title">
              <CalendarClock size={18} aria-hidden="true" /> Planificación Gantt de Soluciones Tecnológicas (36 Semanas)
            </h3>
            <p className="section-desc">
              Ordenadas desde soluciones de impacto inmediato (Semanas 1–4) hasta transformación estructural (9 meses)
            </p>
          </div>
          <div className="controls-bar">
            <span className="pill ok">Horizonte 1 (Sem 1–4)</span>
            <span className="pill media">Horizonte 2 (Sem 5–16)</span>
            <span className="pill critica">Horizonte 3 (Sem 15–36)</span>
          </div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
          {soluciones_gantt.map((s) => {
            const leftPct = ((s.inicio_semana - 1) / 36) * 100;
            const widthPct = ((s.fin_semana - s.inicio_semana + 1) / 36) * 100;
            return (
              <div key={s.id} className="gantt-row">
                <div>
                  <strong style={{ fontSize: '0.88rem' }}>{s.id}: {s.nombre}</strong>
                  <div style={{ fontSize: '0.78rem', color: '#475569' }}>{s.descripcion}</div>
                </div>
                <div className="gantt-track" aria-label={`Semana ${s.inicio_semana} a ${s.fin_semana}`}>
                  <div
                    className="gantt-bar"
                    style={{
                      left: `${leftPct}%`,
                      width: `${Math.max(widthPct, 8)}%`,
                      backgroundColor: ganttColors[s.horizonte] || '#1d4ed8',
                    }}
                  >
                    Sem {s.inicio_semana}–{s.fin_semana}
                  </div>
                </div>
                <div style={{ textAlign: 'right', fontSize: '0.84rem' }}>
                  <strong style={{ color: '#047857' }}>+{fmtM(s.beneficio_anual_proyectado)}/año</strong>
                  <div style={{ fontSize: '0.75rem', color: '#475569' }}>
                    Inv: {(s.inversion_estimada / 1000).toFixed(0)}k · Payback {s.payback_meses}m
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
};
