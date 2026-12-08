import React, { useState } from 'react';
import {
  ShieldCheck,
  ShieldAlert,
  BellRing,
  Globe,
  Users,
  CheckCircle2,
  XCircle,
  Sparkles,
} from 'lucide-react';
import type { MuestraPrototiposData } from '../types';

interface Props {
  data: MuestraPrototiposData;
}

type ProtoTab = 'pos' | 'credito' | 'ecommerce' | 'rrhh';

export const PrototypesHub: React.FC<Props> = ({ data }) => {
  const [activeProto, setActiveProto] = useState<ProtoTab>('pos');

  // --- Prototipo 1: POS Validation Gate ---
  const [posStoreId, setPosStoreId] = useState<number>(data.tiendas[0]?.store_id ?? 1);
  const [posStaffId, setPosStaffId] = useState<number>(data.empleados[0]?.staff_id ?? 201);
  const [posCustId, setPosCustId] = useState<number>(data.clientes[0]?.customer_id ?? 1);
  const [posProdId, setPosProdId] = useState<number>(
    data.productos.find((p) => p.is_active === 0)?.product_id ?? data.productos[0]?.product_id ?? 1
  );
  const [posPayMethod, setPosPayMethod] = useState<string>('Points');
  const [posQty, setPosQty] = useState<number>(2);
  const [posResult, setPosResult] = useState<{ ok: boolean; mensajes: string[]; monto: number } | null>(null);

  const runPosValidation = (e: React.FormEvent) => {
    e.preventDefault();
    const prod = data.productos.find((p) => p.product_id === posProdId);
    const cust = data.clientes.find((c) => c.customer_id === posCustId);
    const staff = data.empleados.find((s) => s.staff_id === posStaffId);
    const msgs: string[] = [];

    if (prod && prod.is_active === 0) {
      msgs.push(`SKU bloqueado (${prod.sku_code} - ${prod.product_name}): está marcado como INACTIVO (is_active = 0).`);
    }
    if (cust && cust.flag_registro_futuro === 1) {
      msgs.push(`Cliente (${cust.full_name}): fecha de registro inválida (2026) respecto a la venta actual.`);
    }
    if (cust && cust.es_email_duplicado === 1) {
      msgs.push(`Alerta MDM: el cliente (${cust.full_name}) posee correo duplicado en el maestro; requiere unificación.`);
    }
    if (cust && cust.loyalty_tier_name === 'Bronze' && posPayMethod === 'Points') {
      msgs.push(`Pago con Points bloqueado: el nivel Bronze no posee saldo ni beneficio de canje habilitado.`);
    }
    if (staff && staff.assigned_store_id !== posStoreId) {
      msgs.push(`Control RBAC/Sucursal: ${staff.staff_name} pertenece a Tienda #${staff.assigned_store_id}, no a Tienda #${posStoreId}.`);
    }
    if (staff && staff.job_title === 'Inventory Clerk') {
      msgs.push(`Control de Rol: ${staff.staff_name} tiene cargo Inventory Clerk y no tiene permiso de cobro en caja.`);
    }

    const monto = (prod?.retail_price_catalogo ?? 500) * posQty;
    setPosResult({ ok: msgs.length === 0, mensajes: msgs, monto });
  };

  // --- Prototipo 2: Alertas Crédito y Reorden Dinámico ---
  const [targetDays, setTargetDays] = useState<number>(14);
  const [selectedSupId, setSelectedSupId] = useState<number>(data.proveedores[0]?.supplier_id ?? 7);
  const selSup = data.proveedores.find((s) => s.supplier_id === selectedSupId) ?? data.proveedores[0];
  const suggestedLimit = selSup ? Math.ceil((selSup.costo_compras_mensual_prom * 1.25) / 1000) * 1000 : 3000000;

  // --- Prototipo 3: Portal E-Commerce & Incentivos Web ---
  const [webCustId, setWebCustId] = useState<number>(data.clientes[0]?.customer_id ?? 1);
  const [cartIds, setCartIds] = useState<number[]>([]);
  const webCust = data.clientes.find((c) => c.customer_id === webCustId) ?? data.clientes[0];
  const activeWebProds = data.productos.filter((p) => p.is_active === 1).slice(0, 6);
  const tierDiscountMap: Record<string, number> = { Bronze: 0, Silver: 5, Gold: 10, Platinum: 15 };
  const discPct = tierDiscountMap[webCust?.loyalty_tier_name ?? 'Bronze'] ?? 0;
  const cartSubtotal = cartIds.reduce((acc, id) => {
    const p = activeWebProds.find((x) => x.product_id === id);
    return acc + (p?.retail_price_catalogo ?? 0);
  }, 0);
  const cartTotal = cartSubtotal * (1 - discPct / 100);

  // --- Prototipo 4: Asignador Automático de Personal y Surtido ---
  const [opsStoreId, setOpsStoreId] = useState<number>(data.tiendas[19]?.store_id ?? 18);
  const opsStore = data.tiendas.find((t) => t.store_id === opsStoreId) ?? data.tiendas[0];
  const cajerosRecomendados =
    opsStore?.store_type === 'Online Warehouse' ? 2 : opsStore?.store_type === 'Express' ? 6 : 10;
  const pickersRecomendados =
    opsStore?.store_type === 'Online Warehouse' ? 12 : opsStore?.store_type === 'Supermarket' ? 5 : 2;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
      <div className="section-header">
        <div>
          <h2 className="section-title">Prototipos Funcionales de las Soluciones Tecnológicas</h2>
          <p className="section-desc">
            Maquetas interactivas alimentadas con registros reales de Elite Retail UK para validar con gerencia
          </p>
        </div>
      </div>

      <div role="tablist" aria-label="Prototipos de soluciones" className="tablist" style={{ background: '#fff', borderRadius: 10, border: '1px solid #cbd5e1', paddingInline: '0.5rem' }}>
        <button type="button" role="tab" aria-selected={activeProto === 'pos'} className="tab-btn" onClick={() => setActiveProto('pos')}>
          <ShieldCheck size={16} aria-hidden="true" /> 1. POS con Bloqueo (SOL-01)
        </button>
        <button type="button" role="tab" aria-selected={activeProto === 'credito'} className="tab-btn" onClick={() => setActiveProto('credito')}>
          <BellRing size={16} aria-hidden="true" /> 2. Alertas Crédito & Stock (SOL-03)
        </button>
        <button type="button" role="tab" aria-selected={activeProto === 'ecommerce'} className="tab-btn" onClick={() => setActiveProto('ecommerce')}>
          <Globe size={16} aria-hidden="true" /> 3. E-Commerce & Lealtad (SOL-06/08)
        </button>
        <button type="button" role="tab" aria-selected={activeProto === 'rrhh'} className="tab-btn" onClick={() => setActiveProto('rrhh')}>
          <Users size={16} aria-hidden="true" /> 4. Asignador Sucursal & Surtido (SOL-05/07)
        </button>
      </div>

      {/* PROTOTIPO 1: POS INTELIGENTE */}
      {activeProto === 'pos' && (
        <div role="tabpanel" className="card">
          <h3 className="card-title"><ShieldAlert size={18} aria-hidden="true" /> Simulador de Caja POS con Reglas de Validación (SOL-01 + SOL-05)</h3>
          <p className="section-desc">
            Prueba intentar facturar un producto inactivo (<code>is_active=0</code>), un cliente con registro futuro o un empleado asignado a otra tienda:
          </p>
          <form onSubmit={runPosValidation} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div className="form-grid">
              <div className="form-field">
                <label htmlFor="pos-store">Sucursal donde se cobra</label>
                <select id="pos-store" value={posStoreId} onChange={(e) => setPosStoreId(Number(e.target.value))}>
                  {data.tiendas.map((t) => (
                    <option key={t.store_id} value={t.store_id}>#{t.store_id} {t.store_name} ({t.store_type})</option>
                  ))}
                </select>
              </div>
              <div className="form-field">
                <label htmlFor="pos-staff">Empleado en caja</label>
                <select id="pos-staff" value={posStaffId} onChange={(e) => setPosStaffId(Number(e.target.value))}>
                  {data.empleados.map((s) => (
                    <option key={s.staff_id} value={s.staff_id}>{s.staff_name} — {s.job_title} (Tienda #{s.assigned_store_id})</option>
                  ))}
                </select>
              </div>
              <div className="form-field">
                <label htmlFor="pos-cust">Cliente</label>
                <select id="pos-cust" value={posCustId} onChange={(e) => setPosCustId(Number(e.target.value))}>
                  {data.clientes.map((c) => (
                    <option key={c.customer_id} value={c.customer_id}>
                      {c.full_name} ({c.loyalty_tier_name}) {c.flag_registro_futuro ? '[Reg. 2026]' : ''} {c.es_email_duplicado ? '[Email Dup]' : ''}
                    </option>
                  ))}
                </select>
              </div>
              <div className="form-field">
                <label htmlFor="pos-prod">Producto del catálogo</label>
                <select id="pos-prod" value={posProdId} onChange={(e) => setPosProdId(Number(e.target.value))}>
                  {data.productos.map((p) => (
                    <option key={p.product_id} value={p.product_id}>
                      {p.is_active === 0 ? '[INACTIVO] ' : '[ACTIVO] '}{p.product_name} ({p.retail_price_catalogo})
                    </option>
                  ))}
                </select>
              </div>
              <div className="form-field">
                <label htmlFor="pos-pay">Método de pago</label>
                <select id="pos-pay" value={posPayMethod} onChange={(e) => setPosPayMethod(e.target.value)}>
                  <option value="Points">Points (Puntos)</option>
                  <option value="Credit Card">Credit Card</option>
                  <option value="Digital Wallet">Digital Wallet</option>
                  <option value="Cash">Cash</option>
                </select>
              </div>
              <div className="form-field">
                <label htmlFor="pos-qty">Cantidad</label>
                <input id="pos-qty" type="number" min={1} max={20} value={posQty} onChange={(e) => setPosQty(Math.max(1, Math.min(20, Number(e.target.value) || 1)))} />
              </div>
            </div>
            <div>
              <button type="submit" className="btn primary">Validar y Procesar Venta en POS</button>
            </div>
          </form>

          <div aria-live="polite">
            {posResult && (
              <div role="status" className={`alert-box ${posResult.ok ? 'success' : 'danger'}`}>
                <strong style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  {posResult.ok ? <CheckCircle2 size={18} aria-hidden="true" /> : <XCircle size={18} aria-hidden="true" />}
                  {posResult.ok
                    ? `Transacción APROBADA y registrada limpia (${posResult.monto.toLocaleString('es-ES', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} GBP)`
                    : `Transacción BLOQUEADA preventivamente (Impacto evitado: ${posResult.monto.toLocaleString('es-ES', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} GBP)`}
                </strong>
                {posResult.mensajes.map((m, idx) => (
                  <div key={idx}>• {m}</div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {/* PROTOTIPO 2: CONSOLA DE CRÉDITO Y REORDEN */}
      {activeProto === 'credito' && (
        <div role="tabpanel" className="grid-2">
          <div className="card">
            <h3 className="card-title"><BellRing size={18} aria-hidden="true" /> Recálculo de Límite de Crédito por Proveedor</h3>
            <div className="form-field">
              <label htmlFor="sel-sup">Seleccionar Proveedor con Descalce</label>
              <select id="sel-sup" value={selectedSupId} onChange={(e) => setSelectedSupId(Number(e.target.value))}>
                {data.proveedores.map((s) => (
                  <option key={s.supplier_id} value={s.supplier_id}>
                    {s.company_name} ({s.payment_terms} · Exceso {s.ratio_mensual_sobre_credito}x)
                  </option>
                ))}
              </select>
            </div>
            {selSup && (
              <div className="alert-box danger">
                <strong>Alerta Financiera Activa — {selSup.company_name}</strong>
                <span>Límite actual en sistema: <strong>{selSup.credit_limit.toLocaleString('es-ES')}</strong> vs. Compra mensual promedio: <strong>{selSup.costo_compras_mensual_prom.toLocaleString('es-ES')}</strong> ({selSup.ratio_mensual_sobre_credito}x).</span>
                <span>Condición actual: <strong>{selSup.payment_terms}</strong>.</span>
              </div>
            )}
            {selSup && (
              <div className="alert-box success">
                <strong>Propuesta Automática del Sistema (SOL-03):</strong>
                <span>Nuevo límite sugerido (+25% holgura): <strong>{suggestedLimit.toLocaleString('es-ES')}</strong> | Migrar términos a <strong>Net 30 / Net 60</strong>.</span>
              </div>
            )}
          </div>

          <div className="card">
            <h3 className="card-title">Simulador de Punto de Reorden Dinámico (Stock)</h3>
            <div className="form-field">
              <label htmlFor="target-days">Días objetivo de cobertura de inventario ({targetDays} días)</label>
              <input id="target-days" type="range" min={5} max={25} value={targetDays} onChange={(e) => setTargetDays(Number(e.target.value))} />
            </div>
            <div className="table-wrapper" tabIndex={0} role="region" aria-label="Reorden dinámico">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Producto</th>
                    <th>Demanda/Día</th>
                    <th>Reorden Actual</th>
                    <th>Reorden Sugerido</th>
                  </tr>
                </thead>
                <tbody>
                  {data.productos.filter((p) => p.is_active === 1).slice(0, 8).map((p) => {
                    const dem = p.demanda_diaria_prom || 14;
                    const nuevoReorder = Math.ceil(dem * targetDays);
                    return (
                      <tr key={p.product_id}>
                        <th data-label="Producto">{p.product_name}</th>
                        <td data-label="Demanda/Día">{dem.toFixed(1)} u/día</td>
                        <td data-label="Actual"><span className="pill critica">{p.reorder_level} u ({p.dias_cobertura_reorder}d)</span></td>
                        <td data-label="Sugerido"><span className="pill ok">{nuevoReorder} u ({targetDays}d)</span></td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* PROTOTIPO 3: PORTAL E-COMMERCE & INCENTIVOS WEB */}
      {activeProto === 'ecommerce' && (
        <div role="tabpanel" className="card">
          <h3 className="card-title"><Sparkles size={18} aria-hidden="true" /> Portal E-Commerce Omnicanal + Motor de Incentivos Web (SOL-06 + SOL-08)</h3>
          <div className="form-grid">
            <div className="form-field">
              <label htmlFor="web-cust">Simular sesión como cliente real (Segmento RFM + Nivel)</label>
              <select id="web-cust" value={webCustId} onChange={(e) => setWebCustId(Number(e.target.value))}>
                {data.clientes.map((c) => (
                  <option key={c.customer_id} value={c.customer_id}>
                    {c.full_name} — Tier: {c.loyalty_tier_name} | RFM: {c.segmento_rfm}
                  </option>
                ))}
              </select>
            </div>
            <div className="alert-box info">
              <strong>Beneficio Web Activo para {webCust?.loyalty_tier_name}:</strong>
              <span>
                Segmento RFM: <strong>{webCust?.segmento_rfm}</strong> · Descuento automático: <strong>{discPct}%</strong> ·
                {webCust?.loyalty_tier_name === 'Bronze'
                  ? ' Acumula puntos (canje disponible desde nivel Silver).'
                  : ' Billetera de puntos habilitada + Envío gratis desde Online Warehouse.'}
              </span>
            </div>
          </div>

          <div className="kpi-grid">
            {activeWebProds.map((p) => {
              const inCart = cartIds.includes(p.product_id);
              return (
                <div key={p.product_id} className="card" style={{ padding: '0.9rem' }}>
                  <div style={{ fontSize: '0.75rem', color: '#475569' }}>{p.category_name} · {p.brand}</div>
                  <strong style={{ fontSize: '0.95rem' }}>{p.product_name}</strong>
                  <div style={{ fontSize: '1.1rem', fontWeight: 700, color: '#1d4ed8' }}>
                    {p.retail_price_catalogo.toLocaleString('es-ES')} GBP
                  </div>
                  <button
                    type="button"
                    className={`btn ${inCart ? 'active' : 'primary'}`}
                    onClick={() =>
                      setCartIds((prev) =>
                        prev.includes(p.product_id) ? prev.filter((x) => x !== p.product_id) : [...prev, p.product_id]
                      )
                    }
                  >
                    {inCart ? 'Quitar del carrito' : 'Agregar (Catálogo Activo)'}
                  </button>
                </div>
              );
            })}
          </div>

          <div className="alert-box success">
            <strong>Resumen de Carrito Omnicanal ({cartIds.length} productos — Despacho Online Warehouse):</strong>
            <span>
              Subtotal: {cartSubtotal.toLocaleString('es-ES', { maximumFractionDigits: 2 })} | Descuento Lealtad ({discPct}%): -{(cartSubtotal - cartTotal).toLocaleString('es-ES', { maximumFractionDigits: 2 })} |{' '}
              <strong>Total a pagar: {cartTotal.toLocaleString('es-ES', { maximumFractionDigits: 2 })} GBP</strong>
            </span>
          </div>
        </div>
      )}

      {/* PROTOTIPO 4: ASIGNADOR AUTOMÁTICO POR SUCURSAL */}
      {activeProto === 'rrhh' && (
        <div role="tabpanel" className="card">
          <h3 className="card-title"><Users size={18} aria-hidden="true" /> Asignador Automático de Personal y Surtido por Sucursal (SOL-05 + SOL-07)</h3>
          <div className="form-field" style={{ maxWidth: 480 }}>
            <label htmlFor="ops-store">Seleccionar Sucursal para Reordenamiento</label>
            <select id="ops-store" value={opsStoreId} onChange={(e) => setOpsStoreId(Number(e.target.value))}>
              {data.tiendas.map((t) => (
                <option key={t.store_id} value={t.store_id}>
                  {t.store_name} ({t.store_type} · {t.square_footage.toLocaleString('es-ES')} ft²)
                </option>
              ))}
            </select>
          </div>

          {opsStore && (
            <div className="grid-2">
              <div className="alert-box danger">
                <strong>Diagnóstico Actual de la Sucursal:</strong>
                <span>• Formato: <strong>{opsStore.store_type}</strong> ({opsStore.square_footage.toLocaleString('es-ES')} ft²)</span>
                <span>• Productividad actual: <strong>{opsStore.ventas_por_pie2.toLocaleString('es-ES')} / ft²</strong></span>
                <span>• Ventas registradas por personal de OTRA tienda: <strong>{opsStore.txns_empleado_otra_tienda.toLocaleString('es-ES')}</strong></span>
                <span>• Estado del Gerente: <strong>{opsStore.flag_manager_huerfano ? 'Huérfano en OLTP (requiere vínculo real)' : 'Asignado'}</strong></span>
              </div>

              <div className="alert-box success">
                <strong>Plan Automatizado Sugerido para esta Sucursal:</strong>
                <span>• Dotación recomendada: <strong>{cajerosRecomendados} Cajeros</strong> en franja 10:00–21:00 + <strong>{pickersRecomendados} Pickers/Logística</strong>.</span>
                <span>• Bloqueo estricto de cobro a personal externo o rol <em>Inventory Clerk</em>.</span>
                <span>
                  • Estrategia de surtido:{' '}
                  {opsStore.store_type === 'Online Warehouse'
                    ? 'Centralizar SKUs pesados (>15 kg) de Furniture, Automotive y Home Appliances para despacho directo.'
                    : opsStore.store_type === 'Express'
                    ? 'Priorizar SKUs de alta rotación (<5 kg) como Groceries, Beauty y Electronics ligeros.'
                    : 'Reconvertir 30% del exceso de pies² en zona Click & Collect y exhibición de alto margen.'}
                </span>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
