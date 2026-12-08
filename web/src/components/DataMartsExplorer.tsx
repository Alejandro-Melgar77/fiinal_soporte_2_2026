import React, { useState } from 'react';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
  Cell,
} from 'recharts';
import { ShoppingBag, Users, Landmark, Building2 } from 'lucide-react';
import type { DmComercialData, DmMarketingData, DmFinanzasData, DmOperacionesData } from '../types';

interface Props {
  comercial: DmComercialData;
  marketing: DmMarketingData;
  finanzas: DmFinanzasData;
  operaciones: DmOperacionesData;
}

type DmTab = 'comercial' | 'marketing' | 'finanzas' | 'operaciones';
type Granularidad = 'hora' | 'dia_semana' | 'dia' | 'mes' | 'semestre';

export const DataMartsExplorer: React.FC<Props> = ({ comercial, marketing, finanzas, operaciones }) => {
  const [activeDm, setActiveDm] = useState<DmTab>('comercial');
  const [gran, setGran] = useState<Granularidad>('mes');

  const getSerieComercial = () => {
    switch (gran) {
      case 'hora':
        return comercial.por_hora.map((r) => ({ label: `${String(r.hora).padStart(2, '0')}h`, ventasM: +(r.ventas / 1e6).toFixed(2), margenM: +(r.margen / 1e6).toFixed(2), txns: r.transacciones }));
      case 'dia_semana':
        return comercial.por_dia_semana.map((r) => ({ label: r.nombre_dia, ventasM: +(r.ventas / 1e6).toFixed(2), margenM: +(r.margen / 1e6).toFixed(2), txns: r.transacciones }));
      case 'dia':
        return comercial.por_dia.map((r) => ({ label: r.fecha.slice(5), ventasM: +(r.ventas / 1e6).toFixed(2), margenM: +(r.margen / 1e6).toFixed(2), txns: r.transacciones }));
      case 'semestre':
        return comercial.por_semestre.map((r) => ({ label: r.etiqueta, ventasM: +(r.ventas / 1e6).toFixed(2), margenM: +(r.margen / 1e6).toFixed(2), txns: r.transacciones }));
      default:
        return comercial.por_mes.map((r) => ({ label: r.nombre_mes.slice(0, 3), ventasM: +(r.ventas / 1e6).toFixed(2), margenM: +(r.margen / 1e6).toFixed(2), txns: r.transacciones }));
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div className="section-header">
        <div>
          <h2 className="section-title">Explorador de los 4 Data Marts (Datos Reales 2025)</h2>
          <p className="section-desc">Consulta directa sobre las vistas estáticas exportadas de DW_Elite_Retail_Reestructurado</p>
        </div>
      </div>

      {/* Sub-tabs accesibles para los 4 Data Marts */}
      <div role="tablist" aria-label="Data Marts Departamentales" className="tablist" style={{ background: '#fff', borderRadius: 10, border: '1px solid #cbd5e1', paddingInline: '0.5rem' }}>
        <button type="button" role="tab" aria-selected={activeDm === 'comercial'} className="tab-btn" onClick={() => setActiveDm('comercial')}>
          <ShoppingBag size={16} aria-hidden="true" /> DM1 Comercial
        </button>
        <button type="button" role="tab" aria-selected={activeDm === 'marketing'} className="tab-btn" onClick={() => setActiveDm('marketing')}>
          <Users size={16} aria-hidden="true" /> DM2 Marketing & RFM
        </button>
        <button type="button" role="tab" aria-selected={activeDm === 'finanzas'} className="tab-btn" onClick={() => setActiveDm('finanzas')}>
          <Landmark size={16} aria-hidden="true" /> DM3 Finanzas & Optimización
        </button>
        <button type="button" role="tab" aria-selected={activeDm === 'operaciones'} className="tab-btn" onClick={() => setActiveDm('operaciones')}>
          <Building2 size={16} aria-hidden="true" /> DM4 Operaciones & RR.HH.
        </button>
      </div>

      {/* DM1: COMERCIAL */}
      {activeDm === 'comercial' && (
        <div role="tabpanel" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <div className="card">
            <div className="section-header">
              <h3 className="card-title">Evolución de Ventas y Margen por Granularidad Temporal</h3>
              <div className="controls-bar" role="group" aria-label="Seleccionar granularidad temporal">
                {(['hora', 'dia_semana', 'dia', 'mes', 'semestre'] as Granularidad[]).map((g) => (
                  <button
                    key={g}
                    type="button"
                    className={`btn ${gran === g ? 'active' : ''}`}
                    onClick={() => setGran(g)}
                  >
                    {g === 'hora' ? 'Por Hora (24h)' : g === 'dia_semana' ? 'Día Semana' : g === 'dia' ? 'Diario (364d)' : g === 'mes' ? 'Mensual' : 'Semestral'}
                  </button>
                ))}
              </div>
            </div>
            <div style={{ width: '100%', height: 310 }}>
              <ResponsiveContainer>
                <LineChart data={getSerieComercial()}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                  <YAxis unit="M" />
                  <Tooltip formatter={(v: number) => `${v.toLocaleString('es-ES')} M`} />
                  <Legend />
                  <Line type="monotone" dataKey="ventasM" name="Ventas (M)" stroke="#1d4ed8" strokeWidth={2.5} dot={gran !== 'dia'} />
                  <Line type="monotone" dataKey="margenM" name="Margen Bruto (M)" stroke="#047857" strokeWidth={2} dot={gran !== 'dia'} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="grid-2">
            <div className="card">
              <h3 className="card-title">Ventas y Margen por Categoría</h3>
              <div style={{ width: '100%', height: 290 }}>
                <ResponsiveContainer>
                  <BarChart data={comercial.por_categoria.map((c) => ({ ...c, ventasM: +(c.ventas / 1e6).toFixed(1), margenM: +(c.margen / 1e6).toFixed(1) }))} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis type="number" unit="M" />
                    <YAxis type="category" dataKey="category_name" width={120} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="ventasM" name="Ventas (M)" fill="#1d4ed8" />
                    <Bar dataKey="margenM" name="Margen (M)" fill="#047857" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card">
              <h3 className="card-title">Desempeño por Región y Formato</h3>
              <div className="table-wrapper" tabIndex={0} role="region" aria-label="Desempeño por región y formato">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Región</th>
                      <th>Formato</th>
                      <th>Tiendas</th>
                      <th>Ventas (M)</th>
                      <th>Margen (M)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {comercial.por_region_formato.map((r, i) => (
                      <tr key={i}>
                        <th data-label="Región">{r.region}</th>
                        <td data-label="Formato">{r.store_type}</td>
                        <td data-label="Tiendas">{r.tiendas}</td>
                        <td data-label="Ventas">{(r.ventas / 1e6).toFixed(1)} M</td>
                        <td data-label="Margen">{(r.margen / 1e6).toFixed(1)} M</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* DM2: MARKETING & RFM */}
      {activeDm === 'marketing' && (
        <div role="tabpanel" className="grid-2">
          <div className="card">
            <h3 className="card-title">Segmentación RFM Real (99,996 Clientes Activos)</h3>
            <div style={{ width: '100%', height: 290 }}>
              <ResponsiveContainer>
                <BarChart data={marketing.rfm_segmentos} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" />
                  <YAxis type="category" dataKey="segmento_rfm" width={160} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="clientes" name="Clientes" fill="#6d28d9" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card">
            <h3 className="card-title">Gasto Promedio y Uso de Puntos por Nivel de Lealtad</h3>
            <div className="table-wrapper" tabIndex={0} role="region" aria-label="Niveles de lealtad">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Nivel</th>
                    <th>Clientes</th>
                    <th>Recencia (d)</th>
                    <th>Frecuencia</th>
                    <th>Gasto Anual</th>
                    <th>Pagos Points</th>
                  </tr>
                </thead>
                <tbody>
                  {marketing.loyalty_tiers.map((t) => (
                    <tr key={t.loyalty_tier_name}>
                      <th data-label="Nivel">{t.loyalty_tier_name}</th>
                      <td data-label="Clientes">{t.clientes.toLocaleString('es-ES')}</td>
                      <td data-label="Recencia">{t.recencia_prom}</td>
                      <td data-label="Frecuencia">{t.frecuencia_prom}</td>
                      <td data-label="Gasto">{t.valor_prom.toLocaleString('es-ES')}</td>
                      <td data-label="Pagos Points">{t.compras_puntos.toLocaleString('es-ES')}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* DM3: FINANZAS & OPTIMIZACIÓN */}
      {activeDm === 'finanzas' && (
        <div role="tabpanel" className="grid-2">
          <div className="card">
            <h3 className="card-title">Optimización Lineal: Ajuste de Mix (+85.5 M/año sin costo extra)</h3>
            <div style={{ width: '100%', height: 300 }}>
              <ResponsiveContainer>
                <BarChart data={finanzas.optimizacion.detalle_categorias} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" unit="%" domain={[-20, 40]} />
                  <YAxis type="category" dataKey="category_name" width={120} tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v: number) => `${v > 0 ? '+' : ''}${v}%`} />
                  <Bar dataKey="delta_unidades_pct" name="Variación recomendada">
                    {finanzas.optimizacion.detalle_categorias.map((c) => (
                      <Cell key={c.category_name} fill={c.delta_unidades_pct >= 0 ? '#047857' : '#be123c'} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card">
            <h3 className="card-title">Top 15 Proveedores con Mayor Descalce de Crédito</h3>
            <div className="table-wrapper" tabIndex={0} role="region" aria-label="Riesgo crédito proveedores">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Proveedor</th>
                    <th>Términos</th>
                    <th>Límite</th>
                    <th>Compra Mensual</th>
                    <th>Exceso (x)</th>
                  </tr>
                </thead>
                <tbody>
                  {finanzas.proveedores.slice(0, 15).map((p) => (
                    <tr key={p.supplier_id}>
                      <th data-label="Proveedor">{p.company_name}</th>
                      <td data-label="Términos">{p.payment_terms}</td>
                      <td data-label="Límite">{p.credit_limit.toLocaleString('es-ES')}</td>
                      <td data-label="Compra Mes">{(p.costo_compras_mensual_prom / 1e6).toFixed(2)} M</td>
                      <td data-label="Exceso"><span className="pill critica">{p.ratio_mensual_sobre_credito}x</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* DM4: OPERACIONES & RRHH */}
      {activeDm === 'operaciones' && (
        <div role="tabpanel" className="grid-2">
          <div className="card">
            <h3 className="card-title">Productividad por Pie² vs. Superficie (20 Tiendas)</h3>
            <div style={{ width: '100%', height: 290 }}>
              <ResponsiveContainer>
                <ScatterChart>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" dataKey="square_footage" name="Superficie" unit=" ft²" />
                  <YAxis type="number" dataKey="ventas_por_pie2" name="Ventas/ft²" />
                  <Tooltip cursor={{ strokeDasharray: '3 3' }} />
                  <Scatter name="Tiendas" data={operaciones.tiendas} fill="#1d4ed8" />
                </ScatterChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card">
            <h3 className="card-title">Cobertura de Inventario y Auditoría de Roles</h3>
            <div className="alert-box danger">
              <strong>{operaciones.cobertura_resumen.skus_criticos_menos_3d} SKUs críticos (36.65%):</strong>
              <span>Su reorder_level cubre menos de 3 días de demanda promedio (media global: {operaciones.cobertura_resumen.promedio_dias} días).</span>
            </div>
            <div className="table-wrapper" tabIndex={0} role="region" aria-label="Auditoría roles RR.HH.">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Rol</th>
                    <th>Tipo</th>
                    <th>Empleados</th>
                    <th>Transacciones</th>
                    <th>Otra Tienda</th>
                  </tr>
                </thead>
                <tbody>
                  {operaciones.rrhh_roles.map((r, i) => (
                    <tr key={i}>
                      <th data-label="Rol">{r.job_title}</th>
                      <td data-label="Tipo">{r.is_full_time ? 'Full-Time' : 'Part-Time'}</td>
                      <td data-label="Empleados">{r.empleados}</td>
                      <td data-label="Txns">{r.transacciones.toLocaleString('es-ES')}</td>
                      <td data-label="Otra Tienda">{r.txns_otra_tienda.toLocaleString('es-ES')}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
