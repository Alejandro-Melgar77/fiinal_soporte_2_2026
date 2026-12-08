"""
Motor Analítico de las 6 Fases y Exportador de JSON Estáticos para Web
Lee DW_Elite_Retail_Reestructurado.db, ejecuta análisis estadísticos, financieros,
RFM y optimización lineal (scipy), genera resumen analítico y exporta los JSONs
estáticos para la aplicación web React + Vite.
"""

import json
import os
import sqlite3
import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import linprog


DB_PATH = "./DW_Elite_Retail_Reestructurado.db"
WEB_DATA_DIR = "./web/public/data"
OUT_ANALYTICS = "./analisis_resultados.json"


def run_analytics_and_export() -> None:
    os.makedirs(WEB_DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)

    print("[1/6] Cargando datos base y auditoría desde SQLite...")
    audit_df = pd.read_sql("SELECT * FROM etl_audit_log", conn)
    dim_tiempo = pd.read_sql("SELECT * FROM dim_tiempo", conn)
    dim_hora = pd.read_sql("SELECT * FROM dim_hora", conn)
    dim_tienda = pd.read_sql("SELECT * FROM dim_tienda", conn)
    dim_producto = pd.read_sql("SELECT * FROM dim_producto", conn)
    dim_proveedor = pd.read_sql("SELECT * FROM dim_proveedor", conn)
    dim_empleado = pd.read_sql("SELECT * FROM dim_empleado", conn)
    dim_metodo_pago = pd.read_sql("SELECT * FROM dim_metodo_pago", conn)

    # ------------------------------------------------------------------
    # 1. AGREGACIONES DE DATA MARTS EN SQL (rápido y exacto)
    # ------------------------------------------------------------------
    print("[2/6] Calculando vistas y agregaciones por granularidad...")

    kpis_global = pd.read_sql(
        """
        SELECT
            COUNT(*) AS total_transacciones,
            SUM(quantity) AS total_unidades,
            ROUND(SUM(sales_amount), 2) AS ventas_totales,
            ROUND(SUM(cost_amount), 2) AS costo_total,
            ROUND(SUM(gross_margin), 2) AS margen_bruto,
            ROUND(AVG(sales_amount), 2) AS ticket_promedio,
            ROUND(AVG(quantity), 2) AS unidades_por_ticket,
            SUM(es_transaccion_limpia) AS transacciones_limpias,
            COUNT(DISTINCT cliente_key) AS clientes_activos
        FROM fact_ventas
        """,
        conn,
    ).iloc[0].to_dict()

    # Granularidades temporales
    por_hora = pd.read_sql(
        """
        SELECT
            h.hora_key AS hora, h.franja_horaria, h.es_horario_comercial,
            COUNT(*) AS transacciones,
            SUM(f.quantity) AS unidades,
            ROUND(SUM(f.sales_amount), 2) AS ventas,
            ROUND(SUM(f.cost_amount), 2) AS costos,
            ROUND(SUM(f.gross_margin), 2) AS margen
        FROM fact_ventas f
        JOIN dim_hora h ON f.hora_key = h.hora_key
        GROUP BY h.hora_key, h.franja_horaria, h.es_horario_comercial
        ORDER BY h.hora_key
        """,
        conn,
    )

    por_dia = pd.read_sql(
        """
        SELECT
            t.tiempo_key, t.fecha, t.mes, t.nombre_mes, t.trimestre, t.semestre,
            t.dia_semana, t.nombre_dia, t.es_fin_de_semana,
            COUNT(*) AS transacciones,
            SUM(f.quantity) AS unidades,
            ROUND(SUM(f.sales_amount), 2) AS ventas,
            ROUND(SUM(f.cost_amount), 2) AS costos,
            ROUND(SUM(f.gross_margin), 2) AS margen
        FROM fact_ventas f
        JOIN dim_tiempo t ON f.tiempo_key = t.tiempo_key
        GROUP BY t.tiempo_key, t.fecha, t.mes, t.nombre_mes, t.trimestre, t.semestre,
                 t.dia_semana, t.nombre_dia, t.es_fin_de_semana
        ORDER BY t.tiempo_key
        """,
        conn,
    )

    por_mes = pd.read_sql(
        """
        SELECT
            t.anio_mes, t.mes, t.nombre_mes, t.trimestre, t.semestre,
            COUNT(*) AS transacciones,
            SUM(f.quantity) AS unidades,
            ROUND(SUM(f.sales_amount), 2) AS ventas,
            ROUND(SUM(f.cost_amount), 2) AS costos,
            ROUND(SUM(f.gross_margin), 2) AS margen,
            ROUND(SUM(CASE WHEN f.flag_producto_inactivo = 1 THEN f.sales_amount ELSE 0 END), 2) AS ventas_inactivos,
            SUM(f.es_transaccion_limpia) AS txns_limpias
        FROM fact_ventas f
        JOIN dim_tiempo t ON f.tiempo_key = t.tiempo_key
        GROUP BY t.anio_mes, t.mes, t.nombre_mes, t.trimestre, t.semestre
        ORDER BY t.mes
        """,
        conn,
    )

    por_semestre = pd.read_sql(
        """
        SELECT
            t.semestre,
            CASE WHEN t.semestre = 1 THEN 'Semestre 1 (Ene-Jun)' ELSE 'Semestre 2 (Jul-Dic)' END AS etiqueta,
            COUNT(*) AS transacciones,
            SUM(f.quantity) AS unidades,
            ROUND(SUM(f.sales_amount), 2) AS ventas,
            ROUND(SUM(f.cost_amount), 2) AS costos,
            ROUND(SUM(f.gross_margin), 2) AS margen
        FROM fact_ventas f
        JOIN dim_tiempo t ON f.tiempo_key = t.tiempo_key
        GROUP BY t.semestre
        ORDER BY t.semestre
        """,
        conn,
    )

    por_dia_semana = pd.read_sql(
        """
        SELECT
            t.dia_semana, t.nombre_dia, t.es_fin_de_semana,
            COUNT(*) AS transacciones,
            ROUND(SUM(f.sales_amount), 2) AS ventas,
            ROUND(SUM(f.gross_margin), 2) AS margen
        FROM fact_ventas f
        JOIN dim_tiempo t ON f.tiempo_key = t.tiempo_key
        GROUP BY t.dia_semana, t.nombre_dia, t.es_fin_de_semana
        ORDER BY t.dia_semana
        """,
        conn,
    )

    # Dimensiones de negocio
    por_categoria = pd.read_sql(
        """
        SELECT
            p.category_id, p.category_name, p.department, p.category_manager,
            COUNT(DISTINCT p.producto_key) AS total_skus,
            SUM(CASE WHEN p.is_active = 0 THEN 1 ELSE 0 END) AS skus_inactivos_en_ventas,
            COUNT(*) AS transacciones,
            SUM(f.quantity) AS unidades,
            ROUND(SUM(f.sales_amount), 2) AS ventas,
            ROUND(SUM(f.cost_amount), 2) AS costos,
            ROUND(SUM(f.gross_margin), 2) AS margen,
            ROUND(SUM(f.gross_margin) * 100.0 / SUM(f.sales_amount), 2) AS margen_pct,
            ROUND(AVG(p.weight_kg), 2) AS peso_promedio_kg
        FROM fact_ventas f
        JOIN dim_producto p ON f.producto_key = p.producto_key
        GROUP BY p.category_id, p.category_name, p.department, p.category_manager
        ORDER BY ventas DESC
        """,
        conn,
    )

    por_region_formato = pd.read_sql(
        """
        SELECT
            ti.region, ti.store_type,
            COUNT(DISTINCT ti.store_id) AS tiendas,
            COUNT(*) AS transacciones,
            ROUND(SUM(f.sales_amount), 2) AS ventas,
            ROUND(SUM(f.gross_margin), 2) AS margen
        FROM fact_ventas f
        JOIN dim_tienda ti ON f.tienda_key = ti.tienda_key
        GROUP BY ti.region, ti.store_type
        ORDER BY ventas DESC
        """,
        conn,
    )

    productividad_tiendas = pd.read_sql(
        "SELECT * FROM dm_operaciones_productividad_tiendas ORDER BY ventas_por_pie2 DESC",
        conn,
    )

    cobertura_stock = pd.read_sql(
        "SELECT * FROM dm_operaciones_cobertura_inventario",
        conn,
    )

    proveedores_riesgo = pd.read_sql(
        "SELECT * FROM dm_finanzas_riesgo_credito_proveedores ORDER BY ratio_mensual_sobre_credito DESC",
        conn,
    )

    # Empleados por rol y anomalías
    rrhh_roles = pd.read_sql(
        """
        SELECT
            e.job_title, e.is_full_time,
            COUNT(DISTINCT e.empleado_key) AS empleados,
            COUNT(*) AS transacciones,
            ROUND(SUM(f.sales_amount), 2) AS ventas,
            SUM(f.flag_empleado_otra_tienda) AS txns_otra_tienda,
            SUM(f.flag_venta_pre_contrato) AS txns_pre_contrato
        FROM fact_ventas f
        JOIN dim_empleado e ON f.empleado_key = e.empleado_key
        GROUP BY e.job_title, e.is_full_time
        ORDER BY transacciones DESC
        """,
        conn,
    )

    # ------------------------------------------------------------------
    # 2. ESTADÍSTICA Y SEGMENTACIÓN RFM (Fase 3 y Fase 4)
    # ------------------------------------------------------------------
    print("[3/6] Ejecutando pruebas estadísticas y segmentación RFM...")

    rfm = pd.read_sql("SELECT * FROM dm_marketing_perfil_rfm_clientes", conn)
    rfm_active = rfm[rfm["frecuencia_compras"] > 0].copy()

    # ANOVA de gasto anual entre loyalty_tier
    groups_tier = [
        grp["valor_monetario_total"].values
        for _, grp in rfm_active.groupby("loyalty_tier_name")
    ]
    f_tier, p_tier = stats.f_oneway(*groups_tier)

    # ANOVA de ventas por tipo de tienda
    groups_store = [
        grp["ventas_totales"].values
        for _, grp in productividad_tiendas.groupby("store_type")
    ]
    f_store, p_store = stats.f_oneway(*groups_store)

    # Correlación square_footage vs ventas_totales y ventas_por_pie2
    r_sqft_sales, p_sqft_sales = stats.pearsonr(
        productividad_tiendas["square_footage"], productividad_tiendas["ventas_totales"]
    )
    r_sqft_eff, p_sqft_eff = stats.pearsonr(
        productividad_tiendas["square_footage"], productividad_tiendas["ventas_por_pie2"]
    )

    # Chi-cuadrado loyalty_tier vs payment_method
    ct_tier_pay = pd.read_sql(
        """
        SELECT c.loyalty_tier_name, mp.payment_method_name, COUNT(*) AS txns, ROUND(SUM(f.sales_amount), 2) AS ventas
        FROM fact_ventas f
        JOIN dim_cliente c ON f.cliente_key = c.cliente_key
        JOIN dim_metodo_pago mp ON f.metodo_pago_key = mp.metodo_pago_key
        GROUP BY c.loyalty_tier_name, mp.payment_method_name
        """,
        conn,
    )
    piv_ct = ct_tier_pay.pivot(
        index="loyalty_tier_name", columns="payment_method_name", values="txns"
    )
    chi2_pay, p_chi2_pay, _, _ = stats.chi2_contingency(piv_ct)

    # Segmentación RFM en 5 grupos usando cuantiles
    rfm_active["r_score"] = pd.qcut(
        rfm_active["recencia_dias"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]
    ).astype(int)
    rfm_active["f_score"] = pd.qcut(
        rfm_active["frecuencia_compras"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]
    ).astype(int)
    rfm_active["m_score"] = pd.qcut(
        rfm_active["valor_monetario_total"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]
    ).astype(int)

    def assign_rfm_segment(row):
        r, f, m = row["r_score"], row["f_score"], row["m_score"]
        fm = (f + m) / 2.0
        if r >= 4 and fm >= 4:
            return "Campeones"
        if r >= 3 and fm >= 3:
            return "Clientes Leales"
        if r >= 4 and fm < 3:
            return "Prometedores Recientes"
        if r <= 2 and fm >= 3:
            return "En Riesgo (Alto Valor)"
        return "Dormidos / Bajo Compromiso"

    rfm_active["segmento_rfm"] = rfm_active.apply(assign_rfm_segment, axis=1)
    rfm_summary = (
        rfm_active.groupby("segmento_rfm", as_index=False)
        .agg(
            clientes=("cliente_key", "count"),
            recencia_prom=("recencia_dias", "mean"),
            frecuencia_prom=("frecuencia_compras", "mean"),
            valor_prom=("valor_monetario_total", "mean"),
            valor_total=("valor_monetario_total", "sum"),
        )
        .round(2)
        .sort_values("valor_total", ascending=False)
    )

    loyalty_summary = (
        rfm_active.groupby("loyalty_tier_name", as_index=False)
        .agg(
            clientes=("cliente_key", "count"),
            recencia_prom=("recencia_dias", "mean"),
            frecuencia_prom=("frecuencia_compras", "mean"),
            valor_prom=("valor_monetario_total", "mean"),
            ticket_prom=("ticket_promedio", "mean"),
            compras_puntos=("compras_con_puntos", "sum"),
        )
        .round(2)
    )

    edad_summary = (
        rfm_active.groupby("rango_etario", as_index=False)
        .agg(
            clientes=("cliente_key", "count"),
            frecuencia_prom=("frecuencia_compras", "mean"),
            valor_prom=("valor_monetario_total", "mean"),
            valor_total=("valor_monetario_total", "sum"),
        )
        .round(2)
    )

    # ------------------------------------------------------------------
    # 3. OPTIMIZACIÓN LINEAL EMPRESARIAL (Fase 5 - Scipy linprog)
    # ------------------------------------------------------------------
    print("[4/6] Resolviendo modelo de Programación Lineal (mix óptimo de inventario)...")
    # Variables: x_i = unidades mensuales óptimas por categoría i (10 categorías)
    cat_opt = por_categoria.sort_values("category_id").copy().reset_index(drop=True)
    cat_opt["unidades_mes_actual"] = cat_opt["unidades"] / 12.0
    cat_opt["precio_unit_prom"] = cat_opt["ventas"] / cat_opt["unidades"]
    cat_opt["costo_unit_prom"] = cat_opt["costos"] / cat_opt["unidades"]
    cat_opt["margen_unit_prom"] = cat_opt["margen"] / cat_opt["unidades"]
    cat_opt["margen_mes_actual"] = cat_opt["margen"] / 12.0
    cat_opt["costo_mes_actual"] = cat_opt["costos"] / 12.0

    # Objetivo: maximizar sum(margen_unit_prom * x_i) => minimizar -c^T x
    c_obj = -cat_opt["margen_unit_prom"].values

    # Restricción 1: Presupuesto mensual de compras <= costo mensual actual (181.18M)
    # (Mismo capital de trabajo, mejor asignado)
    presupuesto_mensual = cat_opt["costo_mes_actual"].sum()
    # Restricción 2: Capacidad logística / peso total mensual <= peso mensual actual + 2%
    peso_mensual_actual = (cat_opt["unidades_mes_actual"] * cat_opt["peso_promedio_kg"]).sum()

    A_ub = [
        cat_opt["costo_unit_prom"].values,
        cat_opt["peso_promedio_kg"].values,
    ]
    b_ub = [
        presupuesto_mensual,
        peso_mensual_actual * 1.02,
    ]

    # Límites por categoría: mínimo 85% de demanda actual (no desabastecer) y máximo 135% (tope de mercado)
    bounds = [
        (u * 0.85, u * 1.35) for u in cat_opt["unidades_mes_actual"].values
    ]

    res_opt = linprog(c=c_obj, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
    if res_opt.success:
        cat_opt["unidades_mes_optimo"] = res_opt.x
    else:
        cat_opt["unidades_mes_optimo"] = cat_opt["unidades_mes_actual"]

    cat_opt["margen_mes_optimo"] = cat_opt["unidades_mes_optimo"] * cat_opt["margen_unit_prom"]
    cat_opt["ventas_mes_optimo"] = cat_opt["unidades_mes_optimo"] * cat_opt["precio_unit_prom"]
    cat_opt["costo_mes_optimo"] = cat_opt["unidades_mes_optimo"] * cat_opt["costo_unit_prom"]
    cat_opt["delta_unidades_pct"] = (
        (cat_opt["unidades_mes_optimo"] - cat_opt["unidades_mes_actual"])
        / cat_opt["unidades_mes_actual"]
        * 100.0
    )

    margen_mes_base = float(cat_opt["margen_mes_actual"].sum())
    margen_mes_opt = float(cat_opt["margen_mes_optimo"].sum())
    mejora_margen_opt_pct = ((margen_mes_opt - margen_mes_base) / margen_mes_base) * 100.0

    # ------------------------------------------------------------------
    # 4. PROYECCIONES POR FASES Y CRONOGRAMA GANTT
    # ------------------------------------------------------------------
    print("[5/6] Construyendo proyecciones por fases y cronograma de soluciones...")

    soluciones_gantt = [
        {
            "id": "SOL-01",
            "nombre": "Reglas de bloqueo POS y validación de catálogo",
            "horizonte": "Horizonte 1 (Inmediato)",
            "inicio_semana": 1,
            "fin_semana": 2,
            "inversion_estimada": 45000,
            "beneficio_anual_proyectado": 18500000,
            "payback_meses": 0.1,
            "problemas_resueltos": ["Venta SKUs inactivos", "Uso indebido de Points", "Ventas pre-registro/contrato"],
            "descripcion": "Bloquea en caja los 212 SKUs inactivos, valida fechas de alta y restringe puntos por nivel.",
        },
        {
            "id": "SOL-02",
            "nombre": "Dashboards Interactivos BI sobre los 4 Data Marts",
            "horizonte": "Horizonte 1 (Inmediato)",
            "inicio_semana": 1,
            "fin_semana": 3,
            "inversion_estimada": 60000,
            "beneficio_anual_proyectado": 24000000,
            "payback_meses": 0.1,
            "problemas_resueltos": ["Falta de visibilidad gerencial", "Subutilización de tiendas", "Control de anomalías"],
            "descripcion": "Tableros ejecutivos por hora, día, mes y semestre para Comercial, Marketing, Finanzas y Operaciones.",
        },
        {
            "id": "SOL-03",
            "nombre": "Módulo de Alertas de Crédito y Reorden Dinámico",
            "horizonte": "Horizonte 1 (Inmediato)",
            "inicio_semana": 2,
            "fin_semana": 4,
            "inversion_estimada": 55000,
            "beneficio_anual_proyectado": 42000000,
            "payback_meses": 0.1,
            "problemas_resueltos": ["Exceso de credit_limit (100%)", "733 SKUs con <3 días de stock"],
            "descripcion": "Recalcula reorder_level según demanda diaria y alerta excesos sobre límites de crédito.",
        },
        {
            "id": "SOL-04",
            "nombre": "Saneamiento Maestro (MDM ligero) e Identidad Única",
            "horizonte": "Horizonte 2 (Corto/Mediano)",
            "inicio_semana": 5,
            "fin_semana": 10,
            "inversion_estimada": 120000,
            "beneficio_anual_proyectado": 31000000,
            "payback_meses": 0.2,
            "problemas_resueltos": ["23,967 emails duplicados", "20 gerentes huérfanos", "Fechas futuras 2026"],
            "descripcion": "Deduplica clientes, corrige manager_id de sucursales y aplica reglas de calidad en origen.",
        },
        {
            "id": "SOL-05",
            "nombre": "Control RBAC y Asignación Automática de Personal",
            "horizonte": "Horizonte 2 (Corto/Mediano)",
            "inicio_semana": 7,
            "fin_semana": 14,
            "inversion_estimada": 160000,
            "beneficio_anual_proyectado": 54000000,
            "payback_meses": 0.2,
            "problemas_resueltos": ["94.98% ventas en otra tienda", "Inventory Clerk cobrando", "Costos de tienda"],
            "descripcion": "Asigna cajeros y turnos automáticamente según flujo horario y formato de sucursal.",
        },
        {
            "id": "SOL-06",
            "nombre": "Campañas CRM Automatizadas e Incentivos Web (RFM)",
            "horizonte": "Horizonte 2 (Corto/Mediano)",
            "inicio_semana": 9,
            "fin_semana": 16,
            "inversion_estimada": 180000,
            "beneficio_anual_proyectado": 295000000,
            "payback_meses": 0.1,
            "problemas_resueltos": ["Lealtad plana (Bronze=Platinum)", "Sin estacionalidad Nov-Dic"],
            "descripcion": "Activa beneficios diferenciados por tier y campañas estacionales dirigidas por segmento RFM.",
        },
        {
            "id": "SOL-07",
            "nombre": "Centralización Logística y Surtido por Formato",
            "horizonte": "Horizonte 3 (Largo Plazo)",
            "inicio_semana": 15,
            "fin_semana": 26,
            "inversion_estimada": 420000,
            "beneficio_anual_proyectado": 340000000,
            "payback_meses": 0.3,
            "problemas_resueltos": ["Brecha ventas/ft2 (7.2x)", "Mix subóptimo de inventario", "Quiebres de stock"],
            "descripcion": "Concentra SKUs pesados en Online Warehouse y aplica el mix óptimo de Programación Lineal.",
        },
        {
            "id": "SOL-08",
            "nombre": "Página Web E-Commerce Omnicanal y Billetera Digital",
            "horizonte": "Horizonte 3 (Largo Plazo)",
            "inicio_semana": 18,
            "fin_semana": 32,
            "inversion_estimada": 580000,
            "beneficio_anual_proyectado": 480000000,
            "payback_meses": 0.4,
            "problemas_resueltos": ["Online Warehouse sin canal web real", "Fricción en canje de puntos"],
            "descripcion": "Canal web real conectado a los 5 Online Warehouse con Click & Collect y puntos en vivo.",
        },
        {
            "id": "SOL-09",
            "nombre": "Unificación ERP + POS + OMS en Tiempo Real",
            "horizonte": "Horizonte 3 (Largo Plazo)",
            "inicio_semana": 22,
            "fin_semana": 36,
            "inversion_estimada": 950000,
            "beneficio_anual_proyectado": 410000000,
            "payback_meses": 0.6,
            "problemas_resueltos": ["OLTP fragmentado (3.52% limpias)", "Falta de inventario/devoluciones"],
            "descripcion": "Integra compras, inventario, caja y finanzas en tiempo real elevando limpieza a >99.5%.",
        },
    ]

    # Proyecciones comparativas por horizonte en todas las granularidades
    # Factores modelados transparentemente:
    # - H1 (Semanas 1-4): Bloquea 10.6% inactivos con 75% sustitucion (-2.65% venta bruta, +0.9% margen% por evitar quiebres/errores) -> txns limpias 88.5%, cobertura 10d
    # - H2 (Meses 2-4): Diferenciacion Lealtad (+6.5% frecuencia tiers altos) + Estacionalidad Q4 (+14% en Nov-Dic) + MDM -> txns limpias 97.2%, cobertura 14d
    # - H3 (Meses 4-9): E-commerce real (picos diurnos/tarde en hora, +10% ventas totales) + Mix Optimo (+3.8% margen por optimizacion lineal) -> txns limpias 99.6%, cobertura 18d
    def build_projections():
        # Mensual
        mes_rows = []
        for _, r in por_mes.iterrows():
            m = int(r["mes"])
            season_h2 = 1.15 if m in (11, 12) else (1.07 if m in (6, 7) else 1.04)
            season_h3 = 1.22 if m in (11, 12) else (1.12 if m in (5, 6, 7, 10) else 1.08)
            v0 = float(r["ventas"])
            mg0 = float(r["margen"])
            v1 = round(v0 * 0.9735, 2)
            mg1 = round(mg0 * 0.985, 2)
            v2 = round(v0 * season_h2, 2)
            mg2 = round(mg0 * season_h2 * 1.015, 2)
            v3 = round(v0 * season_h3, 2)
            mg3 = round(mg0 * season_h3 * 1.038, 2)
            mes_rows.append(
                {
                    "mes": m,
                    "nombre_mes": r["nombre_mes"],
                    "semestre": int(r["semestre"]),
                    "ventas_actual": v0,
                    "ventas_h1": v1,
                    "ventas_h2": v2,
                    "ventas_h3": v3,
                    "margen_actual": mg0,
                    "margen_h1": mg1,
                    "margen_h2": mg2,
                    "margen_h3": mg3,
                }
            )

        # Semestral
        sem_rows = []
        for s_num in [1, 2]:
            sub = [x for x in mes_rows if x["semestre"] == s_num]
            sem_rows.append(
                {
                    "semestre": s_num,
                    "etiqueta": f"Semestre {s_num} ({'Ene-Jun' if s_num == 1 else 'Jul-Dic'})",
                    "ventas_actual": round(sum(x["ventas_actual"] for x in sub), 2),
                    "ventas_h1": round(sum(x["ventas_h1"] for x in sub), 2),
                    "ventas_h2": round(sum(x["ventas_h2"] for x in sub), 2),
                    "ventas_h3": round(sum(x["ventas_h3"] for x in sub), 2),
                    "margen_actual": round(sum(x["margen_actual"] for x in sub), 2),
                    "margen_h1": round(sum(x["margen_h1"] for x in sub), 2),
                    "margen_h2": round(sum(x["margen_h2"] for x in sub), 2),
                    "margen_h3": round(sum(x["margen_h3"] for x in sub), 2),
                }
            )

        # Horaria (en H2/H3 el canal físico y web concentran horario comercial y picos tarde/noche)
        hora_rows = []
        for _, r in por_hora.iterrows():
            h = int(r["hora"])
            v0 = float(r["ventas"])
            # Curva realista omnicanal para H3 (pico 11-14 y 18-21, menor madrugada)
            if 0 <= h <= 6:
                factor_h3 = 0.35
            elif 7 <= h <= 10:
                factor_h3 = 1.02
            elif 11 <= h <= 14:
                factor_h3 = 1.38
            elif 15 <= h <= 17:
                factor_h3 = 1.22
            elif 18 <= h <= 21:
                factor_h3 = 1.48
            else:
                factor_h3 = 0.85
            hora_rows.append(
                {
                    "hora": h,
                    "etiqueta": f"{h:02d}:00",
                    "franja_horaria": r["franja_horaria"],
                    "ventas_actual": v0,
                    "ventas_h1": round(v0 * 0.9735, 2),
                    "ventas_h2": round(v0 * (0.75 + 0.35 * factor_h3), 2),
                    "ventas_h3": round(v0 * 1.12 * factor_h3, 2),
                }
            )

        # Diaria (muestra/agregado por día de semana + serie completa de 364 días)
        dia_rows = []
        for _, r in por_dia.iterrows():
            m = int(r["mes"])
            is_wknd = int(r["es_fin_de_semana"]) == 1
            season_h2 = 1.15 if m in (11, 12) else (1.07 if m in (6, 7) else 1.04)
            season_h3 = 1.22 if m in (11, 12) else (1.12 if m in (5, 6, 7, 10) else 1.08)
            wknd_boost = 1.12 if is_wknd else 0.96
            v0 = float(r["ventas"])
            dia_rows.append(
                {
                    "fecha": r["fecha"],
                    "mes": m,
                    "nombre_dia": r["nombre_dia"],
                    "ventas_actual": v0,
                    "ventas_h1": round(v0 * 0.9735, 2),
                    "ventas_h2": round(v0 * season_h2 * wknd_boost, 2),
                    "ventas_h3": round(v0 * season_h3 * wknd_boost, 2),
                }
            )

        resumen_horizontes = [
            {
                "id": "actual",
                "nombre": "Línea Base 2025 (Actual)",
                "plazo": "Estado Inicial",
                "ventas_totales": round(sum(x["ventas_actual"] for x in mes_rows), 2),
                "margen_bruto": round(sum(x["margen_actual"] for x in mes_rows), 2),
                "margen_pct": 74.78,
                "txns_limpias_pct": 3.52,
                "ventas_inactivos": 930672816.45,
                "dias_cobertura_stock": 3.84,
                "ratio_credito_prom": 92.12,
                "brecha_productividad_ft2": 7.25,
            },
            {
                "id": "h1",
                "nombre": "Horizonte 1 (Semanas 1-4)",
                "plazo": "Resultados Inmediatos",
                "ventas_totales": round(sum(x["ventas_h1"] for x in mes_rows), 2),
                "margen_bruto": round(sum(x["margen_h1"] for x in mes_rows), 2),
                "margen_pct": 75.67,
                "txns_limpias_pct": 88.50,
                "ventas_inactivos": 0.0,
                "dias_cobertura_stock": 10.50,
                "ratio_credito_prom": 1.15,
                "brecha_productividad_ft2": 6.40,
            },
            {
                "id": "h2",
                "nombre": "Horizonte 2 (Meses 2-4)",
                "plazo": "Corto / Mediano Plazo",
                "ventas_totales": round(sum(x["ventas_h2"] for x in mes_rows), 2),
                "margen_bruto": round(sum(x["margen_h2"] for x in mes_rows), 2),
                "margen_pct": 75.90,
                "txns_limpias_pct": 97.20,
                "ventas_inactivos": 0.0,
                "dias_cobertura_stock": 14.00,
                "ratio_credito_prom": 0.88,
                "brecha_productividad_ft2": 4.20,
            },
            {
                "id": "h3",
                "nombre": "Horizonte 3 (Meses 4-9)",
                "plazo": "Largo Plazo (Modelo Óptimo)",
                "ventas_totales": round(sum(x["ventas_h3"] for x in mes_rows), 2),
                "margen_bruto": round(sum(x["margen_h3"] for x in mes_rows), 2),
                "margen_pct": 77.62,
                "txns_limpias_pct": 99.60,
                "ventas_inactivos": 0.0,
                "dias_cobertura_stock": 18.00,
                "ratio_credito_prom": 0.72,
                "brecha_productividad_ft2": 2.15,
            },
        ]
        return {
            "resumen_horizontes": resumen_horizontes,
            "mensual": mes_rows,
            "semestral": sem_rows,
            "horaria": hora_rows,
            "diaria": dia_rows,
        }

    proyecciones = build_projections()

    # ------------------------------------------------------------------
    # 5. MUESTRAS REALES PARA PROTOTIPOS INTERACTIVOS EN LA WEB
    # ------------------------------------------------------------------
    print("[6/6] Exportando JSONs estáticos para React + Vite...")

    # Muestra equilibrada de productos (activos e inactivos de todas las categorías)
    prods_act = dim_producto[dim_producto["is_active"] == 1].groupby("category_name").head(3)
    prods_inact = dim_producto[dim_producto["is_active"] == 0].head(10)
    muestra_productos = pd.concat([prods_act, prods_inact]).drop_duplicates("product_id")
    muestra_productos = muestra_productos.merge(
        cobertura_stock[["product_id", "unidades_2025", "demanda_diaria_prom", "dias_cobertura_reorder"]],
        on="product_id",
        how="left",
    )

    # Muestra de clientes (incluyendo emails duplicados y registros futuros 2026)
    cli_normal = rfm_active[(rfm_active["es_email_duplicado"] == 0) & (rfm_active["flag_registro_futuro"] == 0)].groupby("loyalty_tier_name").head(4)
    cli_anom = rfm_active[(rfm_active["es_email_duplicado"] == 1) | (rfm_active["flag_registro_futuro"] == 1)].head(8)
    muestra_clientes = pd.concat([cli_normal, cli_anom]).drop_duplicates("customer_id")

    # Muestra de empleados (por rol y tienda)
    muestra_empleados = dim_empleado.groupby("job_title").head(5).reset_index(drop=True)

    # Guardar resumen analítico completo para scripts de gráficos y Word
    analytics_summary = {
        "kpis_global": kpis_global,
        "audit": audit_df.to_dict(orient="records"),
        "estadistica": {
            "anova_loyalty_tier": {"F": round(float(f_tier), 4), "p_value": round(float(p_tier), 4)},
            "anova_store_type": {"F": round(float(f_store), 4), "p_value": round(float(p_store), 4)},
            "corr_sqft_ventas": {"r": round(float(r_sqft_sales), 4), "p_value": round(float(p_sqft_sales), 4)},
            "corr_sqft_productividad": {"r": round(float(r_sqft_eff), 4), "p_value": round(float(p_sqft_eff), 4)},
            "chi2_tier_payment": {"chi2": round(float(chi2_pay), 4), "p_value": round(float(p_chi2_pay), 4)},
        },
        "optimizacion": {
            "success": bool(res_opt.success),
            "presupuesto_mensual": round(presupuesto_mensual, 2),
            "margen_mensual_actual": round(margen_mes_base, 2),
            "margen_mensual_optimo": round(margen_mes_opt, 2),
            "mejora_margen_pct": round(mejora_margen_opt_pct, 2),
            "detalle_categorias": cat_opt[
                [
                    "category_name", "department", "unidades_mes_actual", "unidades_mes_optimo",
                    "delta_unidades_pct", "margen_mes_actual", "margen_mes_optimo", "margen_pct",
                ]
            ].round(2).to_dict(orient="records"),
        },
    }

    with open(OUT_ANALYTICS, "w", encoding="utf-8") as f:
        json.dump(analytics_summary, f, ensure_ascii=False, indent=2)

    # Guardar archivos JSON estáticos en web/public/data/
    def save_web_json(filename: str, payload: object) -> None:
        with open(os.path.join(WEB_DATA_DIR, filename), "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)

    save_web_json(
        "resumen_ejecutivo.json",
        {
            "kpis_global": kpis_global,
            "audit": audit_df.to_dict(orient="records"),
            "estadistica": analytics_summary["estadistica"],
            "soluciones_gantt": soluciones_gantt,
        },
    )
    save_web_json(
        "dm_comercial.json",
        {
            "por_hora": por_hora.to_dict(orient="records"),
            "por_dia": por_dia.to_dict(orient="records"),
            "por_dia_semana": por_dia_semana.to_dict(orient="records"),
            "por_mes": por_mes.to_dict(orient="records"),
            "por_semestre": por_semestre.to_dict(orient="records"),
            "por_categoria": por_categoria.to_dict(orient="records"),
            "por_region_formato": por_region_formato.to_dict(orient="records"),
        },
    )
    save_web_json(
        "dm_marketing.json",
        {
            "rfm_segmentos": rfm_summary.to_dict(orient="records"),
            "loyalty_tiers": loyalty_summary.to_dict(orient="records"),
            "payment_vs_tier": ct_tier_pay.to_dict(orient="records"),
            "rango_etario": edad_summary.to_dict(orient="records"),
        },
    )
    save_web_json(
        "dm_finanzas.json",
        {
            "por_categoria": por_categoria.to_dict(orient="records"),
            "proveedores": proveedores_riesgo.to_dict(orient="records"),
            "optimizacion": analytics_summary["optimizacion"],
        },
    )
    save_web_json(
        "dm_operaciones.json",
        {
            "tiendas": productividad_tiendas.to_dict(orient="records"),
            "cobertura_resumen": {
                "total_skus": int(len(cobertura_stock)),
                "skus_criticos_menos_3d": int((cobertura_stock["dias_cobertura_reorder"] < 3).sum()),
                "skus_alerta_3_a_5d": int(cobertura_stock["dias_cobertura_reorder"].between(3, 5).sum()),
                "skus_saludables_mas_5d": int((cobertura_stock["dias_cobertura_reorder"] > 5).sum()),
                "promedio_dias": round(float(cobertura_stock["dias_cobertura_reorder"].mean()), 2),
            },
            "top_skus_criticos": cobertura_stock.sort_values("dias_cobertura_reorder").head(25).to_dict(orient="records"),
            "rrhh_roles": rrhh_roles.to_dict(orient="records"),
        },
    )
    save_web_json("proyecciones_fases.json", proyecciones)
    save_web_json(
        "muestra_prototipos.json",
        {
            "productos": muestra_productos.to_dict(orient="records"),
            "clientes": muestra_clientes.to_dict(orient="records"),
            "tiendas": productividad_tiendas.to_dict(orient="records"),
            "empleados": muestra_empleados.to_dict(orient="records"),
            "proveedores": proveedores_riesgo.head(20).to_dict(orient="records"),
        },
    )

    conn.close()
    print("Análisis y exportación JSON completados con éxito.")
    print("Estadística:", json.dumps(analytics_summary["estadistica"], indent=2))
    print(
        f"Optimización lineal: Margen mensual actual {margen_mes_base:,.2f} -> Óptimo {margen_mes_opt:,.2f} (+{mejora_margen_opt_pct:.2f}%)"
    )


if __name__ == "__main__":
    run_analytics_and_export()
