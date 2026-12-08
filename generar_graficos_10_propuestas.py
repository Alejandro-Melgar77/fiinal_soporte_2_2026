"""
Genera los 10 gráficos individuales significativos para cada una de las 10 propuestas
(P-01 a P-10) y actualiza el Diagrama de Gantt y el gráfico de Inversión vs Beneficio
para mantener 100% de consistencia numérica en Proyecto_Integrador_Elite_Retail_UK_Completo.docx.
"""

import json
import os
import sqlite3
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd


DB_PATH = "./DW_Elite_Retail_Reestructurado.db"
WEB_DATA = "./web/public/data"
PROP_DIR = "./assets_doc/propuestas"
ASSETS_DIR = "./assets_doc"


PROPUESTAS_10 = [
    {
        "id": "P-01",
        "propuesta": "Bloqueo de productos inactivos y control de reglas en caja",
        "como": "Configurar reglas en el punto de venta para impedir la facturación de los 212 productos inactivos, validar fechas de registro y restringir el pago con puntos al nivel Plata o superior.",
        "costo": "45,000 GBP",
        "costo_num": 45000,
        "tiempo": "2 semanas",
        "cambios": "Inmediatos (desde la semana 2)",
        "horizonte": "Corto Plazo (Sem 1–4)",
        "inicio_sem": 1,
        "fin_sem": 2,
        "beneficio_anual": 18500000,
    },
    {
        "id": "P-02",
        "propuesta": "Tableros ejecutivos de seguimiento diario por área",
        "como": "Conectar paneles visuales gerenciales a los cuatro módulos de datos para monitorear ventas, márgenes, alertas de crédito y anomalías por hora, día, mes y semestre.",
        "costo": "60,000 GBP",
        "costo_num": 60000,
        "tiempo": "3 semanas",
        "cambios": "Inmediatos (desde la semana 3)",
        "horizonte": "Corto Plazo (Sem 1–4)",
        "inicio_sem": 1,
        "fin_sem": 3,
        "beneficio_anual": 24000000,
    },
    {
        "id": "P-03",
        "propuesta": "Reposición automática para productos con inventario crítico",
        "como": "Implementar un módulo semanal que recalcule el punto mínimo de pedido según la venta diaria real de cada artículo, priorizando los 733 productos con menos de 3 días de respaldo.",
        "costo": "55,000 GBP",
        "costo_num": 55000,
        "tiempo": "3 semanas",
        "cambios": "Corto plazo (en 3 a 4 semanas)",
        "horizonte": "Corto Plazo (Sem 1–4)",
        "inicio_sem": 2,
        "fin_sem": 4,
        "beneficio_anual": 42000000,
    },
    {
        "id": "P-04",
        "propuesta": "Actualización de límites de crédito y plazos con proveedores",
        "como": "Alinear los topes de crédito en el sistema con el volumen real de compras mensuales y renegociar con los 35 proveedores de pago inmediato la migración hacia plazos de 30 y 60 días.",
        "costo": "35,000 GBP",
        "costo_num": 35000,
        "tiempo": "4 semanas",
        "cambios": "Corto plazo (en 1 mes)",
        "horizonte": "Corto Plazo (Sem 1–4)",
        "inicio_sem": 2,
        "fin_sem": 5,
        "beneficio_anual": 36000000,
    },
    {
        "id": "P-05",
        "propuesta": "Depuración y registro único de clientes y gerentes de tienda",
        "como": "Unificar los 23,967 perfiles con correo duplicado, corregir las 4,459 fechas futuras de registro y vincular un gerente responsable vigente a cada una de las 20 sucursales.",
        "costo": "120,000 GBP",
        "costo_num": 120000,
        "tiempo": "6 semanas",
        "cambios": "Corto/mediano plazo (en 2 meses)",
        "horizonte": "Mediano Plazo (Sem 5–16)",
        "inicio_sem": 5,
        "fin_sem": 10,
        "beneficio_anual": 31000000,
    },
    {
        "id": "P-06",
        "propuesta": "Control de permisos de cobro y asignación de turnos por sucursal",
        "como": "Restringir el acceso de cobro exclusivamente a cajeros y supervisores asignados a cada tienda y redistribuir horarios de personal hacia la franja comercial de mayor afluencia.",
        "costo": "160,000 GBP",
        "costo_num": 160000,
        "tiempo": "8 semanas",
        "cambios": "Mediano plazo (en 2 a 3 meses)",
        "horizonte": "Mediano Plazo (Sem 5–16)",
        "inicio_sem": 7,
        "fin_sem": 14,
        "beneficio_anual": 54000000,
    },
    {
        "id": "P-07",
        "propuesta": "Rediseño del programa de lealtad y campañas segmentadas",
        "como": "Establecer beneficios exclusivos por nivel (Plata, Oro y Platino), activar campañas automáticas para recuperar a los 17,641 clientes en riesgo y lanzar promociones estacionales de fin de año.",
        "costo": "180,000 GBP",
        "costo_num": 180000,
        "tiempo": "8 semanas",
        "cambios": "Mediano plazo (en 3 a 4 meses)",
        "horizonte": "Mediano Plazo (Sem 5–16)",
        "inicio_sem": 9,
        "fin_sem": 16,
        "beneficio_anual": 295000000,
    },
    {
        "id": "P-08",
        "propuesta": "Reequilibrio del surtido y precios diferenciados por categoría",
        "como": "Aplicar la mezcla óptima obtenida por programación lineal, ampliando un 35% la oferta en Electrónica, Electrodomésticos y Juguetes sin incrementar el presupuesto mensual de compras.",
        "costo": "95,000 GBP",
        "costo_num": 95000,
        "tiempo": "10 semanas",
        "cambios": "Mediano plazo (en 3 a 5 meses)",
        "horizonte": "Mediano Plazo (Sem 5–16)",
        "inicio_sem": 11,
        "fin_sem": 20,
        "beneficio_anual": 85490000,
    },
    {
        "id": "P-09",
        "propuesta": "Especialización logística por formato y centralización en almacenes",
        "como": "Concentrar los artículos pesados o de menor rotación en los cinco centros de despacho digital y ajustar el catálogo de tiendas pequeñas y supermercados según su espacio disponible.",
        "costo": "420,000 GBP",
        "costo_num": 420000,
        "tiempo": "12 semanas",
        "cambios": "Mediano/largo plazo (en 5 a 6 meses)",
        "horizonte": "Largo Plazo (Sem 15–36)",
        "inicio_sem": 15,
        "fin_sem": 26,
        "beneficio_anual": 255000000,
    },
    {
        "id": "P-10",
        "propuesta": "Canal de comercio electrónico omnicanal integrado al sistema central",
        "como": "Desplegar una tienda virtual conectada en tiempo real a los cinco centros de despacho con retiro en sucursal y unificar compras, inventario y ventas en una sola plataforma.",
        "costo": "1,450,000 GBP",
        "costo_num": 1450000,
        "tiempo": "22 semanas",
        "cambios": "Largo plazo (en 6 a 9 meses)",
        "horizonte": "Largo Plazo (Sem 15–36)",
        "inicio_sem": 15,
        "fin_sem": 36,
        "beneficio_anual": 850000000,
    },
]


def setup_style():
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8
    plt.rcParams["figure.facecolor"] = "white"
    plt.rcParams["axes.facecolor"] = "white"


def main():
    os.makedirs(PROP_DIR, exist_ok=True)
    setup_style()

    conn = sqlite3.connect(DB_PATH)
    inact_cat = pd.read_sql(
        """
        SELECT p.category_name,
               ROUND(SUM(CASE WHEN f.flag_producto_inactivo=1 THEN f.sales_amount ELSE 0 END)/1e6, 2) AS inact_M
        FROM fact_ventas f
        JOIN dim_producto p ON f.producto_key = p.producto_key
        GROUP BY p.category_name
        ORDER BY inact_M ASC
        """,
        conn,
    )
    pay_terms = pd.read_sql(
        """
        SELECT payment_terms,
               COUNT(DISTINCT supplier_id) AS provs,
               ROUND(SUM(costo_compras_anual)/1e6, 2) AS costo_M,
               ROUND(AVG(ratio_mensual_sobre_credito), 2) AS ratio_prom
        FROM dm_finanzas_riesgo_credito_proveedores
        GROUP BY payment_terms
        """,
        conn,
    )
    cob = pd.read_sql("SELECT dias_cobertura_reorder FROM dm_operaciones_cobertura_inventario", conn)
    conn.close()

    with open(os.path.join(WEB_DATA, "resumen_ejecutivo.json"), encoding="utf-8") as f:
        res_exec = json.load(f)
    with open(os.path.join(WEB_DATA, "dm_comercial.json"), encoding="utf-8") as f:
        dm_com = json.load(f)
    with open(os.path.join(WEB_DATA, "dm_marketing.json"), encoding="utf-8") as f:
        dm_mkt = json.load(f)
    with open(os.path.join(WEB_DATA, "dm_finanzas.json"), encoding="utf-8") as f:
        dm_fin = json.load(f)
    with open(os.path.join(WEB_DATA, "dm_operaciones.json"), encoding="utf-8") as f:
        dm_oper = json.load(f)
    with open(os.path.join(WEB_DATA, "proyecciones_fases.json"), encoding="utf-8") as f:
        proy = json.load(f)

    # Guardar metadata de las 10 propuestas para el generador Word
    with open("./propuestas_10.json", "w", encoding="utf-8") as f:
        json.dump(PROPUESTAS_10, f, ensure_ascii=False, indent=2)

    # ------------------------------------------------------------------
    # P-01: Ventas indebidas de productos inactivos por categoría
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=180)
    bars = ax.barh(inact_cat["category_name"], inact_cat["inact_M"], color="#BE123C", height=0.6)
    ax.set_xlim(0, 132)
    ax.set_title("P-01: Fuga Eliminada por Bloqueo de Productos Inactivos (Total: 930.67 M GBP)", fontsize=11, fontweight="bold")
    ax.set_xlabel("Ventas anuales en artículos marcados inactivos (Millones GBP)")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    for b, v in zip(bars, inact_cat["inact_M"]):
        ax.text(v + 1.5, b.get_y() + b.get_height() / 2, f"{v:.1f} M → 0 M", va="center", fontsize=8.5, fontweight="bold", color="#881337")
    plt.tight_layout()
    plt.savefig(os.path.join(PROP_DIR, "P01_bloqueo_inactivos.png"), dpi=180)
    plt.close()

    # ------------------------------------------------------------------
    # P-02: Tableros ejecutivos - Visibilidad de transacciones limpias vs anomalias
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=180)
    etapas = ["Sin Tableros BI\n(Actual 2025)", "Con Tableros + Reglas\n(Semana 4)", "Control Intermedio\n(Mes 4)", "Meta Integral\n(Mes 9)"]
    limpias = [3.52, 88.5, 97.2, 99.6]
    con_anom = [100 - v for v in limpias]
    x = np.arange(len(etapas))
    ax.bar(x, limpias, width=0.5, color="#047857", label="Operaciones 100% válidas y auditadas (%)")
    ax.bar(x, con_anom, bottom=limpias, width=0.5, color="#E11D48", alpha=0.85, label="Operaciones con anomalía sin control (%)")
    ax.set_xticks(x)
    ax.set_xticklabels(etapas, fontsize=9)
    ax.set_ylim(0, 112)
    ax.set_ylabel("Porcentaje sobre 1,000,000 de ventas")
    ax.set_title("P-02: Visibilidad Gerencial y Recuperación de Integridad Operativa", fontsize=11, fontweight="bold")
    ax.legend(loc="upper right", fontsize=8.3)
    for i, v in enumerate(limpias):
        ax.text(i, max(v / 2, 6), f"{v:.1f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=9.5)
    plt.tight_layout()
    plt.savefig(os.path.join(PROP_DIR, "P02_tableros_visibilidad.png"), dpi=180)
    plt.close()

    # ------------------------------------------------------------------
    # P-03: Reposición automática - Cobertura de inventario
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=180)
    crit = int((cob["dias_cobertura_reorder"] < 3).sum())
    alerta = int(cob["dias_cobertura_reorder"].between(3, 5).sum())
    sanos = int((cob["dias_cobertura_reorder"] > 5).sum())
    cats_cob = ["Crítico (< 3 días)", "Alerta (3 a 5 días)", "Aceptable (> 5 días)", "Meta P-03 (14–18 días)"]
    vals_cob = [crit, alerta, sanos, 2000]
    cols_cob = ["#BE123C", "#D97706", "#0284C7", "#047857"]
    bars = ax.bar(cats_cob, vals_cob, color=cols_cob, width=0.52)
    ax.set_ylim(0, 2350)
    ax.set_ylabel("Cantidad de productos (sobre 2,000)")
    ax.set_title("P-03: Situación Actual de Riesgo de Desabasto vs. Cobertura Objetivo", fontsize=11, fontweight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    for b, v in zip(bars, vals_cob):
        ax.text(b.get_x() + b.get_width() / 2, v + 45, f"{v:,} prod.\n({v/20:.1f}%)", ha="center", fontsize=8.8, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(PROP_DIR, "P03_reorden_stock.png"), dpi=180)
    plt.close()

    # ------------------------------------------------------------------
    # P-04: Actualización de límites de crédito y plazos
    # ------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 4.0), dpi=180)
    ax1.bar(pay_terms["payment_terms"], pay_terms["costo_M"], color=["#BE123C", "#2563EB", "#047857"], width=0.5)
    ax1.set_ylim(0, 880)
    ax1.set_title("Compras Anuales por Plazo de Pago", fontsize=10, fontweight="bold")
    ax1.set_ylabel("Millones GBP")
    for i, r in pay_terms.iterrows():
        ax1.text(i, r["costo_M"] + 20, f"{r['costo_M']:.1f} M\n({r['provs']} prov.)", ha="center", fontsize=8.2, fontweight="bold")

    et = ["Exceso actual\n(Promedio 2025)", "Meta tras ajuste\n(Mes 1)", "Meta consolidada\n(Mes 9)"]
    rats = [92.12, 1.15, 0.72]
    b2 = ax2.bar(et, rats, color=["#BE123C", "#D97706", "#047857"], width=0.48)
    ax2.axhline(1.0, color="#0F172A", linestyle="--", lw=1.2, label="Límite óptimo (1.0x)")
    ax2.set_title("Ratio Compra Mensual / Límite Crédito", fontsize=10, fontweight="bold")
    ax2.legend(fontsize=8)
    for b, v in zip(b2, rats):
        ax2.text(b.get_x() + b.get_width() / 2, v + 2.5, f"{v:.2f}x", ha="center", fontsize=8.8, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(PROP_DIR, "P04_credito_proveedores.png"), dpi=180)
    plt.close()

    # ------------------------------------------------------------------
    # P-05: Depuración de clientes y gerentes huérfanos
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=180)
    anom_m = ["Correos duplicados\n(sobre 100k clientes)", "Altas futuras en 2026\n(sobre 100k clientes)", "Sucursales sin gerente\n(sobre 20 tiendas)"]
    antes = [23.97, 4.46, 100.0]
    despues = [0.0, 0.0, 0.0]
    x = np.arange(len(anom_m))
    ax.bar(x - 0.18, antes, width=0.34, color="#BE123C", label="Antes del saneamiento (%)")
    ax.bar(x + 0.18, despues + np.array([0.8, 0.8, 0.8]), width=0.34, color="#047857", label="Después de P-05 (0% errores)")
    ax.set_xticks(x)
    ax.set_xticklabels(anom_m, fontsize=9)
    ax.set_ylim(0, 118)
    ax.set_ylabel("% con inconsistencia")
    ax.set_title("P-05: Eliminación de Duplicidades de Clientes y Gerentes Sin Asignar", fontsize=11, fontweight="bold")
    ax.legend(fontsize=8.5)
    for i, v in enumerate(antes):
        ax.text(i - 0.18, v + 2.5, f"{v:.1f}%", ha="center", fontweight="bold", color="#881337")
        ax.text(i + 0.18, 3.0, "0%", ha="center", fontweight="bold", color="#065F46")
    plt.tight_layout()
    plt.savefig(os.path.join(PROP_DIR, "P05_saneamiento_maestro.png"), dpi=180)
    plt.close()

    # ------------------------------------------------------------------
    # P-06: Control de permisos de cobro y turnos por sucursal
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=180)
    roles_df = pd.DataFrame(dm_oper["rrhh_roles"]).groupby("job_title", as_index=False)[["transacciones", "txns_otra_tienda"]].sum()
    roles_df = roles_df.sort_values("transacciones", ascending=True)
    y = np.arange(len(roles_df))
    ax.barh(y, roles_df["transacciones"] / 1e3, color="#64748B", height=0.55, label="Total ventas registradas (miles)")
    ax.barh(y, roles_df["txns_otra_tienda"] / 1e3, color="#BE123C", height=0.55, label="Ventas fuera de su sucursal (94.98%)")
    ax.set_yticks(y)
    ax.set_yticklabels(roles_df["job_title"], fontsize=9.2)
    ax.set_xlim(0, 355)
    ax.set_xlabel("Miles de transacciones en 2025")
    ax.set_title("P-06: Ventas por Cargo y Descontrol de Sucursal Asignada", fontsize=11, fontweight="bold", pad=24)
    ax.legend(fontsize=8.3, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2, frameon=False)
    for i, r in enumerate(roles_df.itertuples()):
        ax.text(r.transacciones / 1e3 + 3, i, f"{r.transacciones:,} ({r.txns_otra_tienda/r.transacciones*100:.1f}% otra tienda)", va="center", fontsize=8.3, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(PROP_DIR, "P06_permisos_y_turnos.png"), dpi=180)
    plt.close()

    # ------------------------------------------------------------------
    # P-07: Rediseño de lealtad y estacionalidad Q4
    # ------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 4.0), dpi=180)
    rfm = pd.DataFrame(dm_mkt["rfm_segmentos"]).sort_values("valor_prom", ascending=True)
    ax1.barh(rfm["segmento_rfm"], rfm["valor_prom"] / 1000, color=["#64748B", "#0284C7", "#2563EB", "#D97706", "#047857"], height=0.55)
    ax1.set_xlim(0, 148)
    ax1.set_title("Gasto Promedio por Segmento Real", fontsize=10, fontweight="bold")
    ax1.set_xlabel("Miles GBP/año")
    for i, v in enumerate(rfm["valor_prom"] / 1000):
        ax1.text(v + 2, i, f"{v:.1f}k", va="center", fontsize=8.3, fontweight="bold")

    mes = pd.DataFrame(proy["mensual"])
    ax2.plot(mes["mes"], mes["ventas_actual"] / 1e6, "o-", color="#64748B", label="Actual 2025 (Plano)")
    ax2.plot(mes["mes"], mes["ventas_h2"] / 1e6, "s-", color="#1D4ED8", label="Con P-07 (Campañas Q4)")
    ax2.set_xticks([1, 3, 5, 7, 9, 11, 12])
    ax2.set_xticklabels(["Ene", "Mar", "May", "Jul", "Sep", "Nov", "Dic"], fontsize=8.2)
    ax2.set_title("Activación Estacional Nov–Dic", fontsize=10, fontweight="bold")
    ax2.set_ylabel("Millones GBP/mes")
    ax2.legend(fontsize=8)
    ax2.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(os.path.join(PROP_DIR, "P07_lealtad_y_campanas.png"), dpi=180)
    plt.close()

    # ------------------------------------------------------------------
    # P-08: Reequilibrio del surtido (Programación Lineal)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=180)
    opt = pd.DataFrame(dm_fin["optimizacion"]["detalle_categorias"]).sort_values("delta_unidades_pct")
    cols = ["#BE123C" if v < 0 else "#047857" for v in opt["delta_unidades_pct"]]
    bars = ax.barh(opt["category_name"], opt["delta_unidades_pct"], color=cols, height=0.58)
    ax.axvline(0, color="#0F172A", lw=1)
    ax.set_xlim(-22, 46)
    ax.set_xlabel("Ajuste recomendado de volumen mensual (%)")
    ax.set_title("P-08: Mezcla Óptima por Categoría (+85.49 M GBP/año sin presupuesto extra)", fontsize=11, fontweight="bold")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    for b, v in zip(bars, opt["delta_unidades_pct"]):
        ax.text(v + (1.2 if v >= 0 else -1.2), b.get_y() + b.get_height() / 2, f"{v:+.1f}%", va="center", ha="left" if v >= 0 else "right", fontsize=8.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(PROP_DIR, "P08_optimizacion_surtido.png"), dpi=180)
    plt.close()

    # ------------------------------------------------------------------
    # P-09: Especialización logística y productividad por pie²
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=180)
    tiendas = pd.DataFrame(dm_oper["tiendas"]).sort_values("ventas_por_pie2", ascending=True)
    extremos = pd.concat([tiendas.head(4), tiendas.tail(4)])
    cols_t = ["#BE123C"] * 4 + ["#047857"] * 4
    bars = ax.barh(extremos["store_name"].str.replace("Elite Retail - ", "") + " (" + extremos["store_type"].str[:3] + ")",
                   extremos["ventas_por_pie2"] / 1000, color=cols_t, height=0.58)
    ax.set_xlim(0, 250)
    ax.set_xlabel("Ventas anuales por pie cuadrado (Miles GBP / ft²)")
    ax.set_title("P-09: Brecha Espacial 7.25x (Tiendas Grandes Subutilizadas vs. Tiendas Ágiles)", fontsize=11, fontweight="bold")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    for b, v in zip(bars, extremos["ventas_por_pie2"] / 1000):
        ax.text(v + 3, b.get_y() + b.get_height() / 2, f"{v:.1f}k/ft²", va="center", fontsize=8.4, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(PROP_DIR, "P09_especializacion_formatos.png"), dpi=180)
    plt.close()

    # ------------------------------------------------------------------
    # P-10: Canal e-commerce e integración total (Trayectoria integral)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=180)
    hrs = pd.DataFrame(proy["horaria"])
    ax.plot(hrs["hora"], hrs["ventas_actual"] / 1e6, "o--", color="#64748B", lw=1.8, label="Canal plano actual 24h (Online = Físico)")
    ax.plot(hrs["hora"], hrs["ventas_h3"] / 1e6, "^-", color="#6D28D9", lw=2.3, label="E-Commerce + Omnicanal integrado (P-10)")
    ax.set_xticks(range(0, 24, 2))
    ax.set_xticklabels([f"{h:02d}h" for h in range(0, 24, 2)])
    ax.set_ylabel("Ventas anuales por hora (Millones GBP)")
    ax.set_title("P-10: Transformación hacia un Canal Digital Real (+1,004.7 M en ventas y 77.62% margen)", fontsize=10.8, fontweight="bold")
    ax.legend(fontsize=8.5)
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(os.path.join(PROP_DIR, "P10_ecommerce_omnicanal.png"), dpi=180)
    plt.close()

    # ------------------------------------------------------------------
    # Actualizar 12_planificacion_gantt_detallado.png con P-01..P-10
    # ------------------------------------------------------------------
    sols = PROPUESTAS_10[::-1]
    fig, ax = plt.subplots(figsize=(13.5, 6.4), dpi=200)
    color_map = {
        "Corto Plazo (Sem 1–4)": "#047857",
        "Mediano Plazo (Sem 5–16)": "#1D4ED8",
        "Largo Plazo (Sem 15–36)": "#6D28D9",
    }
    y_pos = np.arange(len(sols))
    for i, s in enumerate(sols):
        start = s["inicio_sem"]
        dur = s["fin_sem"] - s["inicio_sem"] + 1
        c = color_map[s["horizonte"]]
        ax.barh(i, dur, left=start - 0.5, height=0.58, color=c, alpha=0.92, edgecolor="white")
        ax.text(start + dur - 0.1, i,
                f"Sem {s['inicio_sem']}–{s['fin_sem']} | Inv: {s['costo']} | Impacto: +{s['beneficio_anual']/1e6:.1f}M/año",
                va="center", ha="left", fontsize=8.1, fontweight="bold", color="#1E293B")

    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"{s['id']}: {s['propuesta']}" for s in sols], fontsize=8.8)
    ax.set_xlim(0, 56)
    ax.set_xticks([1, 4, 8, 12, 16, 20, 24, 28, 32, 36])
    ax.set_xticklabels([f"Sem {w}" for w in [1, 4, 8, 12, 16, 20, 24, 28, 32, 36]], fontsize=8.8)
    ax.axvline(4.5, color="#047857", linestyle=":", lw=1.3)
    ax.axvline(16.5, color="#1D4ED8", linestyle=":", lw=1.3)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.set_title("Planificación Temporal (Diagrama de Gantt) — 10 Propuestas Ordenadas por Tiempo de Ejecución",
                 fontsize=12, fontweight="bold", pad=12)
    handles = [patches.Patch(color=v, label=k) for k, v in color_map.items()]
    ax.legend(handles=handles, loc="upper right", frameon=True, fontsize=8.8)
    plt.tight_layout()
    plt.savefig(os.path.join(ASSETS_DIR, "12_planificacion_gantt_detallado.png"), dpi=200)
    plt.close()

    # ------------------------------------------------------------------
    # Actualizar 13_planificacion_inversion_vs_beneficio.png con P-01..P-10
    # ------------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=200)
    hs = ["Corto Plazo (Sem 1–4)", "Mediano Plazo (Sem 5–16)", "Largo Plazo (Sem 15–36)"]
    inv_h = [sum(s["costo_num"] for s in PROPUESTAS_10 if s["horizonte"] == h) / 1e6 for h in hs]
    ben_h = [sum(s["beneficio_anual"] for s in PROPUESTAS_10 if s["horizonte"] == h) / 1e6 for h in hs]
    x = np.arange(len(hs))
    w = 0.35
    b1 = ax1.bar(x - w / 2, inv_h, width=w, color="#64748B", label="Costo de implementación (Millones GBP)")
    b2 = ax1.bar(x + w / 2, ben_h, width=w, color="#047857", label="Beneficio anual proyectado (Millones GBP)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(["Corto Plazo\n(P-01 a P-04)", "Mediano Plazo\n(P-05 a P-08)", "Largo Plazo\n(P-09 y P-10)"], fontsize=9)
    ax1.set_title("Evaluación Financiera de las 10 Propuestas por Horizonte\n(El corto plazo autofinancia la transformación estructural)", fontsize=10.8, fontweight="bold")
    ax1.set_ylabel("Millones GBP")
    ax1.set_yscale("log")
    ax1.legend(fontsize=8.2)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for bar, v in zip(b1, inv_h):
        ax1.text(bar.get_x() + bar.get_width() / 2, v * 1.15, f"{v:.3f}M", ha="center", fontsize=8.2, fontweight="bold")
    for bar, v in zip(b2, ben_h):
        ax1.text(bar.get_x() + bar.get_width() / 2, v * 1.15, f"{v:.1f}M", ha="center", fontsize=8.2, fontweight="bold", color="#065F46")

    etapas = ["Actual 2025", "Corto Plazo\n(Mes 1)", "Mediano Plazo\n(Mes 4)", "Largo Plazo\n(Mes 9)"]
    limpias = [3.52, 88.5, 97.2, 99.6]
    margen_pct = [74.78, 75.67, 75.90, 77.62]
    ax2_t = ax2.twinx()
    l1 = ax2.plot(etapas, limpias, "o-", color="#1D4ED8", lw=2.5, markersize=8, label="% Transacciones Limpias")
    l2 = ax2_t.plot(etapas, margen_pct, "s--", color="#047857", lw=2.2, markersize=8, label="Margen Bruto (%)")
    ax2.set_ylim(0, 110)
    ax2_t.set_ylim(72, 80)
    ax2.set_title("Evolución Acumulada de Calidad y Margen Bruto\n(Impacto combinado tras implementar P-01 a P-10)", fontsize=10.8, fontweight="bold")
    ax2.set_ylabel("% Transacciones Limpias", color="#1D4ED8")
    ax2_t.set_ylabel("Margen Bruto (%)", color="#047857")
    ax2.grid(True, linestyle="--", alpha=0.4)
    for i, v in enumerate(limpias):
        ax2.text(i, v + 3.5, f"{v}%", ha="center", fontsize=8.5, fontweight="bold", color="#1D4ED8")
    for i, v in enumerate(margen_pct):
        ax2_t.text(i, v + 0.3, f"{v}%", ha="center", fontsize=8.5, fontweight="bold", color="#047857")
    lines = l1 + l2
    ax2.legend(lines, [l.get_label() for l in lines], loc="lower right", fontsize=8.3)
    plt.tight_layout()
    plt.savefig(os.path.join(ASSETS_DIR, "13_planificacion_inversion_vs_beneficio.png"), dpi=200)
    plt.close()

    print("10 gráficos individuales de propuestas + Gantt + ROI generados correctamente.")


if __name__ == "__main__":
    main()
