"""
ETL completo para DW_Elite_Retail_Reestructurado (Elite Retail UK)
Extrae los 7 CSVs de ./data/, aplica limpieza, enriquecimiento y reglas de calidad,
carga el Data Warehouse dimensional (8 dimensiones + 3 tablas de hechos/auditoría)
y construye los 4 Data Marts en DW_Elite_Retail_Reestructurado.db (SQLite).
"""

import os
import sqlite3
from datetime import datetime
import numpy as np
import pandas as pd


DATA_DIR = "./data"
DB_PATH = "./DW_Elite_Retail_Reestructurado.db"

MESES_ES = {
    1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
    5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
    9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre",
}
DIAS_ES = {
    1: "Lunes", 2: "Martes", 3: "Miércoles", 4: "Jueves",
    5: "Viernes", 6: "Sábado", 7: "Domingo",
}


def extract_staging(data_dir: str) -> dict[str, pd.DataFrame]:
    print("[1/4] EXTRACT: Leyendo archivos CSV desde", data_dir)
    files = {
        "customers": "customers_master.csv",
        "categories": "product_categories.csv",
        "products": "products_catalog.csv",
        "stores": "store_locations.csv",
        "staff": "staff_records.csv",
        "suppliers": "supplier_directory.csv",
        "sales": "sales_raw_oltp.csv",
    }
    stg = {}
    for key, fname in files.items():
        path = os.path.join(data_dir, fname)
        df = pd.read_csv(path)
        stg[key] = df
        print(f"  - stg.{key}: {len(df):,} filas")
    return stg


def transform_dimensions(stg: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    print("[2/4] TRANSFORM: Construyendo dimensiones conformadas...")
    dims = {}

    # 1. dim_tiempo (granularidad diaria)
    sales_dt = pd.to_datetime(stg["sales"]["event_time"])
    fechas = pd.Series(sales_dt.dt.normalize().unique()).sort_values()
    dim_tiempo = pd.DataFrame({"fecha_dt": fechas})
    dim_tiempo["tiempo_key"] = dim_tiempo["fecha_dt"].dt.strftime("%Y%m%d").astype(int)
    dim_tiempo["fecha"] = dim_tiempo["fecha_dt"].dt.strftime("%Y-%m-%d")
    dim_tiempo["anio"] = dim_tiempo["fecha_dt"].dt.year
    dim_tiempo["mes"] = dim_tiempo["fecha_dt"].dt.month
    dim_tiempo["semestre"] = np.where(dim_tiempo["mes"] <= 6, 1, 2)
    dim_tiempo["trimestre"] = ((dim_tiempo["mes"] - 1) // 3) + 1
    dim_tiempo["nombre_mes"] = dim_tiempo["mes"].map(MESES_ES)
    dim_tiempo["anio_mes"] = dim_tiempo["anio"] * 100 + dim_tiempo["mes"]
    dim_tiempo["dia_mes"] = dim_tiempo["fecha_dt"].dt.day
    dim_tiempo["dia_semana"] = dim_tiempo["fecha_dt"].dt.day_of_week + 1
    dim_tiempo["nombre_dia"] = dim_tiempo["dia_semana"].map(DIAS_ES)
    dim_tiempo["es_fin_de_semana"] = dim_tiempo["dia_semana"].isin([6, 7]).astype(int)
    dims["dim_tiempo"] = dim_tiempo.drop(columns=["fecha_dt"]).reset_index(drop=True)

    # 2. dim_hora
    horas = pd.DataFrame({"hora_key": range(24)})
    horas["franja_horaria"] = pd.cut(
        horas["hora_key"],
        bins=[-1, 5, 11, 17, 23],
        labels=["Madrugada", "Mañana", "Tarde", "Noche"],
    ).astype(str)
    horas["es_horario_comercial"] = horas["hora_key"].between(8, 21).astype(int)
    dims["dim_hora"] = horas

    # 3. dim_cliente
    c = stg["customers"].copy()
    c["full_name"] = (c["first_name"].fillna("") + " " + c["last_name"].fillna("")).str.strip()
    email_counts = c["email"].value_counts()
    c["es_email_duplicado"] = (c["email"].map(email_counts) > 1).astype(int)
    dob = pd.to_datetime(c["date_of_birth"], errors="coerce")
    c["edad_2025"] = 2025 - dob.dt.year
    c["rango_etario"] = pd.cut(
        c["edad_2025"],
        bins=[0, 24, 39, 59, 120],
        labels=["<25", "25-39", "40-59", "60+"],
    ).astype(str)
    reg_dt = pd.to_datetime(c["registration_date"], errors="coerce")
    c["flag_registro_futuro"] = (reg_dt >= pd.Timestamp("2026-01-01")).astype(int)
    c = c.sort_values("customer_id").reset_index(drop=True)
    c.insert(0, "cliente_key", range(1, len(c) + 1))
    dim_cliente = c[
        [
            "cliente_key", "customer_id", "full_name", "email", "es_email_duplicado",
            "phone", "date_of_birth", "edad_2025", "rango_etario", "gender",
            "street_address", "city", "postcode", "country",
            "loyalty_tier", "registration_date", "flag_registro_futuro",
        ]
    ].rename(columns={"loyalty_tier": "loyalty_tier_name"})
    dims["dim_cliente"] = dim_cliente

    # 4. dim_producto (enriquecido con categorias)
    p = stg["products"].merge(stg["categories"], on="category_id", how="left")
    p = p.sort_values("product_id").reset_index(drop=True)
    p.insert(0, "producto_key", range(1, len(p) + 1))
    p["margen_catalogo_pct"] = np.where(
        p["retail_price"] > 0,
        ((p["retail_price"] - p["unit_cost"]) / p["retail_price"]) * 100.0,
        0.0,
    ).round(2)
    dim_producto = p[
        [
            "producto_key", "product_id", "product_name", "sku_code", "brand",
            "color", "material", "weight_kg", "reorder_level", "is_active",
            "category_id", "category_name", "department", "manager_name",
            "unit_cost", "retail_price", "margen_catalogo_pct",
        ]
    ].rename(
        columns={
            "manager_name": "category_manager",
            "unit_cost": "unit_cost_catalogo",
            "retail_price": "retail_price_catalogo",
        }
    )
    dims["dim_producto"] = dim_producto

    # 5. dim_proveedor
    sup = stg["suppliers"].copy().sort_values("supplier_id").reset_index(drop=True)
    sup.insert(0, "proveedor_key", range(1, len(sup) + 1))
    plazo_map = {"Due on Receipt": 0, "Net 30": 30, "Net 60": 60}
    sup["dias_credito_plazo"] = sup["payment_terms"].map(plazo_map).fillna(0).astype(int)
    dims["dim_proveedor"] = sup[
        [
            "proveedor_key", "supplier_id", "company_name", "contact_person",
            "contact_email", "phone_number", "address", "city", "country",
            "credit_limit", "payment_terms", "dias_credito_plazo",
        ]
    ]

    # 6. dim_tienda (valida manager_id contra staff_records)
    st = stg["stores"].merge(
        stg["staff"][["staff_id", "staff_name"]],
        left_on="manager_id",
        right_on="staff_id",
        how="left",
    )
    st["flag_manager_huerfano"] = st["staff_name"].isna().astype(int)
    st["manager_name"] = st["staff_name"].fillna("No asignado / Huérfano en OLTP")
    st["antiguedad_anios"] = 2025 - st["opening_year"]
    st["tamano_segmento"] = pd.cut(
        st["square_footage"],
        bins=[0, 4999, 10000, 100000],
        labels=["Pequeña (<5k ft2)", "Mediana (5k-10k ft2)", "Grande (>10k ft2)"],
    ).astype(str)
    st = st.sort_values("store_id").reset_index(drop=True)
    st.insert(0, "tienda_key", range(1, len(st) + 1))
    dims["dim_tienda"] = st[
        [
            "tienda_key", "store_id", "store_name", "store_type", "region",
            "manager_id", "manager_name", "flag_manager_huerfano",
            "opening_year", "antiguedad_anios", "square_footage", "tamano_segmento",
        ]
    ]

    # 7. dim_empleado
    sf = stg["staff"].copy().sort_values("staff_id").reset_index(drop=True)
    sf.insert(0, "empleado_key", range(1, len(sf) + 1))
    sf["is_full_time"] = sf["is_full_time"].astype(int)
    dims["dim_empleado"] = sf[
        [
            "empleado_key", "staff_id", "staff_name", "job_title",
            "store_id", "hire_date", "is_full_time",
        ]
    ].rename(columns={"store_id": "assigned_store_id"})

    # 8. dim_metodo_pago
    metodos = sorted(stg["sales"]["payment_method"].dropna().unique())
    dim_metodo_pago = pd.DataFrame(
        {
            "metodo_pago_key": range(1, len(metodos) + 1),
            "payment_method_id": range(1, len(metodos) + 1),
            "payment_method_name": metodos,
        }
    )
    dim_metodo_pago["es_digital"] = (dim_metodo_pago["payment_method_name"] != "Cash").astype(int)
    dims["dim_metodo_pago"] = dim_metodo_pago

    for name, df in dims.items():
        print(f"  - dw.{name}: {len(df):,} registros")
    return dims


def transform_facts(
    stg: dict[str, pd.DataFrame], dims: dict[str, pd.DataFrame]
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    print("[3/4] TRANSFORM: Construyendo fact_ventas, fact_abastecimiento_mensual y auditoría...")
    s = stg["sales"].copy()
    event_dt = pd.to_datetime(s["event_time"])
    s["tiempo_key"] = event_dt.dt.strftime("%Y%m%d").astype(int)
    s["anio_mes"] = (event_dt.dt.year * 100 + event_dt.dt.month).astype(int)
    s["hora_key"] = event_dt.dt.hour.astype(int)

    # Mapeo de claves sustitutas
    cli_map = dims["dim_cliente"].set_index("customer_id")["cliente_key"]
    cli_reg_map = pd.to_datetime(dims["dim_cliente"].set_index("customer_id")["registration_date"])
    prod_df = stg["products"].merge(
        dims["dim_producto"][["product_id", "producto_key"]], on="product_id"
    )
    prod_key_map = prod_df.set_index("product_id")["producto_key"]
    prod_sup_map = prod_df.set_index("product_id")["supplier_id"]
    prod_price_map = prod_df.set_index("product_id")["retail_price"]
    prod_cost_map = prod_df.set_index("product_id")["unit_cost"]
    prod_active_map = prod_df.set_index("product_id")["is_active"]

    sup_key_map = dims["dim_proveedor"].set_index("supplier_id")["proveedor_key"]
    sup_limit_map = dims["dim_proveedor"].set_index("proveedor_key")["credit_limit"]
    store_key_map = dims["dim_tienda"].set_index("store_id")["tienda_key"]
    staff_key_map = dims["dim_empleado"].set_index("staff_id")["empleado_key"]
    staff_store_map = dims["dim_empleado"].set_index("staff_id")["assigned_store_id"]
    staff_hire_map = pd.to_datetime(dims["dim_empleado"].set_index("staff_id")["hire_date"])
    mp_key_map = dims["dim_metodo_pago"].set_index("payment_method_name")["metodo_pago_key"]

    fact = pd.DataFrame()
    fact["venta_key"] = range(1, len(s) + 1)
    fact["txn_id"] = s["txn_id"].astype("int64")
    fact["tiempo_key"] = s["tiempo_key"]
    fact["hora_key"] = s["hora_key"]
    fact["cliente_key"] = s["customer_id"].map(cli_map).astype(int)
    fact["producto_key"] = s["product_id"].map(prod_key_map).astype(int)
    supplier_ids = s["product_id"].map(prod_sup_map)
    fact["proveedor_key"] = supplier_ids.map(sup_key_map).astype(int)
    fact["tienda_key"] = s["store_id"].map(store_key_map).astype(int)
    fact["empleado_key"] = s["staff_id"].map(staff_key_map).astype(int)
    fact["metodo_pago_key"] = s["payment_method"].map(mp_key_map).astype(int)

    fact["quantity"] = s["quantity"].astype(int)
    fact["unit_price"] = s["product_id"].map(prod_price_map).astype(float)
    fact["unit_cost"] = s["product_id"].map(prod_cost_map).astype(float)
    fact["sales_amount"] = (fact["quantity"] * fact["unit_price"]).round(4)
    fact["cost_amount"] = (fact["quantity"] * fact["unit_cost"]).round(4)
    fact["gross_margin"] = (fact["sales_amount"] - fact["cost_amount"]).round(4)

    # Banderas de calidad de datos
    fact["flag_producto_inactivo"] = (s["product_id"].map(prod_active_map) == 0).astype(int)
    fact["flag_venta_pre_registro"] = (event_dt < s["customer_id"].map(cli_reg_map)).astype(int)
    fact["flag_empleado_otra_tienda"] = (s["store_id"] != s["staff_id"].map(staff_store_map)).astype(int)
    fact["flag_venta_pre_contrato"] = (event_dt < s["staff_id"].map(staff_hire_map)).astype(int)
    fact["es_transaccion_limpia"] = (
        (fact["flag_producto_inactivo"] == 0)
        & (fact["flag_venta_pre_registro"] == 0)
        & (fact["flag_empleado_otra_tienda"] == 0)
        & (fact["flag_venta_pre_contrato"] == 0)
    ).astype(int)

    # fact_abastecimiento_mensual (granularidad anio_mes x proveedor_key)
    fact_tmp = fact[["proveedor_key", "producto_key", "quantity", "cost_amount", "sales_amount"]].copy()
    fact_tmp["anio_mes"] = s["anio_mes"]
    fact_abast = (
        fact_tmp.groupby(["anio_mes", "proveedor_key"], as_index=False)
        .agg(
            skus_activos_vendidos=("producto_key", "nunique"),
            unidades_demandadas=("quantity", "sum"),
            costo_compras_mes=("cost_amount", "sum"),
            venta_asociada_mes=("sales_amount", "sum"),
        )
    )
    fact_abast.insert(0, "abastecimiento_key", range(1, len(fact_abast) + 1))
    fact_abast["credit_limit_snapshot"] = fact_abast["proveedor_key"].map(sup_limit_map).astype(float)
    fact_abast["ratio_costo_sobre_credito"] = (
        fact_abast["costo_compras_mes"] / fact_abast["credit_limit_snapshot"]
    ).round(2)

    # etl_audit_log
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_txns = len(fact)
    audit_rows = [
        {
            "regla_calidad": "Venta de productos marcados como inactivos (is_active=0)",
            "tabla_afectada": "dw.fact_ventas",
            "registros_afectados": int(fact["flag_producto_inactivo"].sum()),
            "porcentaje_sobre_total": round(fact["flag_producto_inactivo"].mean() * 100, 4),
            "impacto_monetario": round(fact.loc[fact["flag_producto_inactivo"] == 1, "sales_amount"].sum(), 2),
            "severidad": "ALTA",
        },
        {
            "regla_calidad": "Compras registradas antes de registration_date del cliente",
            "tabla_afectada": "dw.fact_ventas",
            "registros_afectados": int(fact["flag_venta_pre_registro"].sum()),
            "porcentaje_sobre_total": round(fact["flag_venta_pre_registro"].mean() * 100, 4),
            "impacto_monetario": round(fact.loc[fact["flag_venta_pre_registro"] == 1, "sales_amount"].sum(), 2),
            "severidad": "ALTA",
        },
        {
            "regla_calidad": "Empleado registra venta en tienda distinta a la asignada",
            "tabla_afectada": "dw.fact_ventas",
            "registros_afectados": int(fact["flag_empleado_otra_tienda"].sum()),
            "porcentaje_sobre_total": round(fact["flag_empleado_otra_tienda"].mean() * 100, 4),
            "impacto_monetario": round(fact.loc[fact["flag_empleado_otra_tienda"] == 1, "sales_amount"].sum(), 2),
            "severidad": "CRÍTICA",
        },
        {
            "regla_calidad": "Empleado registra venta antes de su hire_date",
            "tabla_afectada": "dw.fact_ventas",
            "registros_afectados": int(fact["flag_venta_pre_contrato"].sum()),
            "porcentaje_sobre_total": round(fact["flag_venta_pre_contrato"].mean() * 100, 4),
            "impacto_monetario": round(fact.loc[fact["flag_venta_pre_contrato"] == 1, "sales_amount"].sum(), 2),
            "severidad": "ALTA",
        },
        {
            "regla_calidad": "Clientes con email duplicado en maestro",
            "tabla_afectada": "dw.dim_cliente",
            "registros_afectados": int(dims["dim_cliente"]["es_email_duplicado"].sum()),
            "porcentaje_sobre_total": round(dims["dim_cliente"]["es_email_duplicado"].mean() * 100, 4),
            "impacto_monetario": 0.0,
            "severidad": "MEDIA",
        },
        {
            "regla_calidad": "Tiendas con manager_id huérfano (no existe en staff_records)",
            "tabla_afectada": "dw.dim_tienda",
            "registros_afectados": int(dims["dim_tienda"]["flag_manager_huerfano"].sum()),
            "porcentaje_sobre_total": round(dims["dim_tienda"]["flag_manager_huerfano"].mean() * 100, 4),
            "impacto_monetario": 0.0,
            "severidad": "ALTA",
        },
        {
            "regla_calidad": "Mes-Proveedor con compras superiores al credit_limit",
            "tabla_afectada": "dw.fact_abastecimiento_mensual",
            "registros_afectados": int((fact_abast["ratio_costo_sobre_credito"] > 1).sum()),
            "porcentaje_sobre_total": round((fact_abast["ratio_costo_sobre_credito"] > 1).mean() * 100, 4),
            "impacto_monetario": round(
                (fact_abast["costo_compras_mes"] - fact_abast["credit_limit_snapshot"]).clip(lower=0).sum(), 2
            ),
            "severidad": "CRÍTICA",
        },
        {
            "regla_calidad": "Transacciones 100% limpias (sin ninguna anomalía)",
            "tabla_afectada": "dw.fact_ventas",
            "registros_afectados": int(fact["es_transaccion_limpia"].sum()),
            "porcentaje_sobre_total": round((fact["es_transaccion_limpia"].sum() / total_txns) * 100, 4),
            "impacto_monetario": round(fact.loc[fact["es_transaccion_limpia"] == 1, "sales_amount"].sum(), 2),
            "severidad": "INFO",
        },
    ]
    audit_df = pd.DataFrame(audit_rows)
    audit_df.insert(0, "audit_id", range(1, len(audit_df) + 1))
    audit_df.insert(1, "fecha_ejecucion", now_str)

    print(f"  - dw.fact_ventas: {len(fact):,} registros")
    print(f"  - dw.fact_abastecimiento_mensual: {len(fact_abast):,} registros")
    print(f"  - dw.etl_audit_log: {len(audit_df):,} reglas evaluadas")
    return fact, fact_abast, audit_df


def load_to_sqlite_and_build_datamarts(
    dims: dict[str, pd.DataFrame],
    fact: pd.DataFrame,
    fact_abast: pd.DataFrame,
    audit_df: pd.DataFrame,
    db_path: str,
) -> None:
    print("[4/4] LOAD: Cargando DW y creando vistas de los 4 Data Marts en", db_path)
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    try:
        for name, df in dims.items():
            df.to_sql(name, conn, if_exists="replace", index=False)

        fact.to_sql("fact_ventas", conn, if_exists="replace", index=False, chunksize=50000)
        fact_abast.to_sql("fact_abastecimiento_mensual", conn, if_exists="replace", index=False)
        audit_df.to_sql("etl_audit_log", conn, if_exists="replace", index=False)

        cur = conn.cursor()
        # Índices para acelerar los Data Marts
        cur.executescript(
            """
            CREATE INDEX idx_fv_tiempo ON fact_ventas(tiempo_key);
            CREATE INDEX idx_fv_cliente ON fact_ventas(cliente_key);
            CREATE INDEX idx_fv_producto ON fact_ventas(producto_key);
            CREATE INDEX idx_fv_tienda ON fact_ventas(tienda_key);
            CREATE INDEX idx_fv_proveedor ON fact_ventas(proveedor_key);

            -- DM1: Comercial y Ventas
            CREATE VIEW dm_comercial_desempeno_ventas AS
            SELECT
                t.anio, t.trimestre, t.mes, t.nombre_mes, t.anio_mes, t.es_fin_de_semana,
                ti.store_id, ti.store_name, ti.store_type, ti.region,
                pr.category_name, pr.department, pr.brand, pr.is_active,
                COUNT(f.venta_key) AS total_transacciones,
                SUM(f.quantity) AS unidades_vendidas,
                ROUND(SUM(f.sales_amount), 2) AS ventas_totales,
                ROUND(SUM(f.cost_amount), 2) AS costo_total,
                ROUND(SUM(f.gross_margin), 2) AS margen_bruto,
                ROUND(CASE WHEN SUM(f.sales_amount) > 0 THEN SUM(f.gross_margin) * 100.0 / SUM(f.sales_amount) ELSE 0 END, 2) AS margen_pct,
                ROUND(SUM(CASE WHEN f.flag_producto_inactivo = 1 THEN f.sales_amount ELSE 0 END), 2) AS ventas_productos_inactivos
            FROM fact_ventas f
            JOIN dim_tiempo t ON f.tiempo_key = t.tiempo_key
            JOIN dim_tienda ti ON f.tienda_key = ti.tienda_key
            JOIN dim_producto pr ON f.producto_key = pr.producto_key
            GROUP BY t.anio, t.trimestre, t.mes, t.nombre_mes, t.anio_mes, t.es_fin_de_semana,
                     ti.store_id, ti.store_name, ti.store_type, ti.region,
                     pr.category_name, pr.department, pr.brand, pr.is_active;

            -- DM2: Marketing y Clientes (RFM y Lealtad)
            CREATE VIEW dm_marketing_perfil_rfm_clientes AS
            SELECT
                c.cliente_key, c.customer_id, c.full_name, c.loyalty_tier_name,
                c.rango_etario, c.gender, c.city, c.es_email_duplicado, c.flag_registro_futuro,
                CAST(julianday('2025-12-30') - julianday(MAX(t.fecha)) AS INT) AS recencia_dias,
                COUNT(f.venta_key) AS frecuencia_compras,
                COALESCE(SUM(f.quantity), 0) AS unidades_compradas,
                ROUND(COALESCE(SUM(f.sales_amount), 0), 2) AS valor_monetario_total,
                ROUND(COALESCE(AVG(f.sales_amount), 0), 2) AS ticket_promedio,
                SUM(CASE WHEN mp.payment_method_name = 'Points' THEN 1 ELSE 0 END) AS compras_con_puntos
            FROM dim_cliente c
            LEFT JOIN fact_ventas f ON c.cliente_key = f.cliente_key
            LEFT JOIN dim_tiempo t ON f.tiempo_key = t.tiempo_key
            LEFT JOIN dim_metodo_pago mp ON f.metodo_pago_key = mp.metodo_pago_key
            GROUP BY c.cliente_key, c.customer_id, c.full_name, c.loyalty_tier_name,
                     c.rango_etario, c.gender, c.city, c.es_email_duplicado, c.flag_registro_futuro;

            -- DM3: Financiero y Proveedores
            CREATE VIEW dm_finanzas_riesgo_credito_proveedores AS
            SELECT
                pv.supplier_id, pv.company_name, pv.country, pv.payment_terms, pv.dias_credito_plazo, pv.credit_limit,
                COUNT(DISTINCT a.anio_mes) AS meses_activos,
                SUM(a.unidades_demandadas) AS unidades_anuales,
                ROUND(SUM(a.costo_compras_mes), 2) AS costo_compras_anual,
                ROUND(AVG(a.costo_compras_mes), 2) AS costo_compras_mensual_prom,
                ROUND(AVG(a.ratio_costo_sobre_credito), 2) AS ratio_mensual_sobre_credito,
                ROUND(SUM(a.venta_asociada_mes), 2) AS ventas_generadas_anual
            FROM fact_abastecimiento_mensual a
            JOIN dim_proveedor pv ON a.proveedor_key = pv.proveedor_key
            GROUP BY pv.supplier_id, pv.company_name, pv.country, pv.payment_terms, pv.dias_credito_plazo, pv.credit_limit;

            -- DM4: Operaciones, Tiendas, Inventario y RR.HH.
            CREATE VIEW dm_operaciones_productividad_tiendas AS
            SELECT
                ti.store_id, ti.store_name, ti.store_type, ti.region, ti.opening_year, ti.square_footage, ti.tamano_segmento,
                ti.flag_manager_huerfano,
                COUNT(f.venta_key) AS total_transacciones,
                ROUND(SUM(f.sales_amount), 2) AS ventas_totales,
                ROUND(SUM(f.gross_margin), 2) AS margen_bruto,
                ROUND(SUM(f.sales_amount) / NULLIF(ti.square_footage, 0), 2) AS ventas_por_pie2,
                SUM(CASE WHEN f.flag_empleado_otra_tienda = 1 THEN 1 ELSE 0 END) AS txns_empleado_otra_tienda,
                SUM(CASE WHEN f.flag_venta_pre_contrato = 1 THEN 1 ELSE 0 END) AS txns_pre_contrato
            FROM dim_tienda ti
            LEFT JOIN fact_ventas f ON ti.tienda_key = f.tienda_key
            GROUP BY ti.store_id, ti.store_name, ti.store_type, ti.region, ti.opening_year, ti.square_footage, ti.tamano_segmento, ti.flag_manager_huerfano;

            -- DM4b: Cobertura de inventario (reorder_level vs demanda diaria)
            CREATE VIEW dm_operaciones_cobertura_inventario AS
            SELECT
                pr.product_id, pr.product_name, pr.sku_code, pr.category_name, pr.is_active,
                pr.reorder_level,
                COALESCE(SUM(f.quantity), 0) AS unidades_2025,
                ROUND(COALESCE(SUM(f.quantity), 0) / 364.0, 2) AS demanda_diaria_prom,
                ROUND(pr.reorder_level / NULLIF(COALESCE(SUM(f.quantity), 0) / 364.0, 0), 2) AS dias_cobertura_reorder
            FROM dim_producto pr
            LEFT JOIN fact_ventas f ON pr.producto_key = f.producto_key
            GROUP BY pr.product_id, pr.product_name, pr.sku_code, pr.category_name, pr.is_active, pr.reorder_level;
            """
        )
        conn.commit()
    finally:
        conn.close()
    print("ETL completado con éxito.")


if __name__ == "__main__":
    stg_data = extract_staging(DATA_DIR)
    dim_data = transform_dimensions(stg_data)
    fact_v, fact_a, audit = transform_facts(stg_data, dim_data)
    load_to_sqlite_and_build_datamarts(dim_data, fact_v, fact_a, audit, DB_PATH)
