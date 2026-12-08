export interface AuditRule {
  audit_id: number;
  fecha_ejecucion: string;
  regla_calidad: string;
  tabla_afectada: string;
  registros_afectados: number;
  porcentaje_sobre_total: number;
  impacto_monetario: number;
  severidad: 'CRÍTICA' | 'ALTA' | 'MEDIA' | 'INFO';
}

export interface SolucionGantt {
  id: string;
  nombre: string;
  horizonte: string;
  inicio_semana: number;
  fin_semana: number;
  inversion_estimada: number;
  beneficio_anual_proyectado: number;
  payback_meses: number;
  problemas_resueltos: string[];
  descripcion: string;
}

export interface ResumenEjecutivoData {
  kpis_global: {
    total_transacciones: number;
    total_unidades: number;
    ventas_totales: number;
    costo_total: number;
    margen_bruto: number;
    ticket_promedio: number;
    unidades_por_ticket: number;
    transacciones_limpias: number;
    clientes_activos: number;
  };
  audit: AuditRule[];
  estadistica: {
    anova_loyalty_tier: { F: number; p_value: number };
    anova_store_type: { F: number; p_value: number };
    corr_sqft_ventas: { r: number; p_value: number };
    corr_sqft_productividad: { r: number; p_value: number };
    chi2_tier_payment: { chi2: number; p_value: number };
  };
  soluciones_gantt: SolucionGantt[];
}

export interface DmComercialData {
  por_hora: Array<{ hora: number; franja_horaria: string; es_horario_comercial: number; transacciones: number; unidades: number; ventas: number; costos: number; margen: number }>;
  por_dia: Array<{ tiempo_key: number; fecha: string; mes: number; nombre_mes: string; trimestre: number; semestre: number; dia_semana: number; nombre_dia: string; es_fin_de_semana: number; transacciones: number; unidades: number; ventas: number; costos: number; margen: number }>;
  por_dia_semana: Array<{ dia_semana: number; nombre_dia: string; es_fin_de_semana: number; transacciones: number; ventas: number; margen: number }>;
  por_mes: Array<{ anio_mes: number; mes: number; nombre_mes: string; trimestre: number; semestre: number; transacciones: number; unidades: number; ventas: number; costos: number; margen: number; ventas_inactivos: number; txns_limpias: number }>;
  por_semestre: Array<{ semestre: number; etiqueta: string; transacciones: number; unidades: number; ventas: number; costos: number; margen: number }>;
  por_categoria: Array<{ category_id: number; category_name: string; department: string; category_manager: string; total_skus: number; skus_inactivos_en_ventas: number; transacciones: number; unidades: number; ventas: number; costos: number; margen: number; margen_pct: number; peso_promedio_kg: number }>;
  por_region_formato: Array<{ region: string; store_type: string; tiendas: number; transacciones: number; ventas: number; margen: number }>;
}

export interface DmMarketingData {
  rfm_segmentos: Array<{ segmento_rfm: string; clientes: number; recencia_prom: number; frecuencia_prom: number; valor_prom: number; valor_total: number }>;
  loyalty_tiers: Array<{ loyalty_tier_name: string; clientes: number; recencia_prom: number; frecuencia_prom: number; valor_prom: number; ticket_prom: number; compras_puntos: number }>;
  payment_vs_tier: Array<{ loyalty_tier_name: string; payment_method_name: string; txns: number; ventas: number }>;
  rango_etario: Array<{ rango_etario: string; clientes: number; frecuencia_prom: number; valor_prom: number; valor_total: number }>;
}

export interface DmFinanzasData {
  por_categoria: DmComercialData['por_categoria'];
  proveedores: Array<{ supplier_id: number; company_name: string; country: string; payment_terms: string; dias_credito_plazo: number; credit_limit: number; meses_activos: number; unidades_anuales: number; costo_compras_anual: number; costo_compras_mensual_prom: number; ratio_mensual_sobre_credito: number; ventas_generadas_anual: number }>;
  optimizacion: {
    success: boolean;
    presupuesto_mensual: number;
    margen_mensual_actual: number;
    margen_mensual_optimo: number;
    mejora_margen_pct: number;
    detalle_categorias: Array<{ category_name: string; department: string; unidades_mes_actual: number; unidades_mes_optimo: number; delta_unidades_pct: number; margen_mes_actual: number; margen_mes_optimo: number; margen_pct: number }>;
  };
}

export interface DmOperacionesData {
  tiendas: Array<{ store_id: number; store_name: string; store_type: string; region: string; opening_year: number; square_footage: number; tamano_segmento: string; flag_manager_huerfano: number; total_transacciones: number; ventas_totales: number; margen_bruto: number; ventas_por_pie2: number; txns_empleado_otra_tienda: number; txns_pre_contrato: number }>;
  cobertura_resumen: { total_skus: number; skus_criticos_menos_3d: number; skus_alerta_3_a_5d: number; skus_saludables_mas_5d: number; promedio_dias: number };
  top_skus_criticos: Array<{ product_id: number; product_name: string; sku_code: string; category_name: string; is_active: number; reorder_level: number; unidades_2025: number; demanda_diaria_prom: number; dias_cobertura_reorder: number }>;
  rrhh_roles: Array<{ job_title: string; is_full_time: number; empleados: number; transacciones: number; ventas: number; txns_otra_tienda: number; txns_pre_contrato: number }>;
}

export interface ProyeccionesData {
  resumen_horizontes: Array<{
    id: 'actual' | 'h1' | 'h2' | 'h3';
    nombre: string;
    plazo: string;
    ventas_totales: number;
    margen_bruto: number;
    margen_pct: number;
    txns_limpias_pct: number;
    ventas_inactivos: number;
    dias_cobertura_stock: number;
    ratio_credito_prom: number;
    brecha_productividad_ft2: number;
  }>;
  mensual: Array<{ mes: number; nombre_mes: string; semestre: number; ventas_actual: number; ventas_h1: number; ventas_h2: number; ventas_h3: number; margen_actual: number; margen_h1: number; margen_h2: number; margen_h3: number }>;
  semestral: Array<{ semestre: number; etiqueta: string; ventas_actual: number; ventas_h1: number; ventas_h2: number; ventas_h3: number; margen_actual: number; margen_h1: number; margen_h2: number; margen_h3: number }>;
  horaria: Array<{ hora: number; etiqueta: string; franja_horaria: string; ventas_actual: number; ventas_h1: number; ventas_h2: number; ventas_h3: number }>;
  diaria: Array<{ fecha: string; mes: number; nombre_dia: string; ventas_actual: number; ventas_h1: number; ventas_h2: number; ventas_h3: number }>;
}

export interface MuestraPrototiposData {
  productos: Array<{ product_id: number; product_name: string; sku_code: string; brand: string; category_name: string; weight_kg: number; reorder_level: number; is_active: number; unit_cost_catalogo: number; retail_price_catalogo: number; margen_catalogo_pct: number; unidades_2025: number; demanda_diaria_prom: number; dias_cobertura_reorder: number }>;
  clientes: Array<{ customer_id: number; full_name: string; loyalty_tier_name: string; rango_etario: string; city: string; es_email_duplicado: number; flag_registro_futuro: number; recencia_dias: number; frecuencia_compras: number; valor_monetario_total: number; segmento_rfm: string }>;
  tiendas: DmOperacionesData['tiendas'];
  empleados: Array<{ empleado_key: number; staff_id: number; staff_name: string; job_title: string; assigned_store_id: number; hire_date: string; is_full_time: number }>;
  proveedores: DmFinanzasData['proveedores'];
}
