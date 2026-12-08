"""
Generador de diagramas de modelos de datos, gráficos estadísticos y diagrama de Gantt
para el documento del Proyecto Integrador - Elite Retail UK.
"""

import json
import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd


OUT_DIR = "./assets_doc"
WEB_DATA = "./web/public/data"


def setup_style():
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8
    plt.rcParams["figure.facecolor"] = "white"
    plt.rcParams["axes.facecolor"] = "white"


def draw_box(ax, x, y, w, h, title, lines, header_color="#1E3A8A", body_color="#F8FAFC", border_color="#3B82F6", title_size=9.5, body_size=7.8):
    # Sombra suave
    shadow = FancyBboxPatch((x + 0.004, y - 0.005), w, h, boxstyle="round,pad=0.008,rounding_size=0.015",
                            facecolor="#E2E8F0", edgecolor="none", zorder=1)
    ax.add_patch(shadow)
    # Cuerpo
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.015",
                         facecolor=body_color, edgecolor=border_color, linewidth=1.4, zorder=2)
    ax.add_patch(box)
    # Cabecera
    hh = min(0.055, h * 0.28)
    hdr = FancyBboxPatch((x, y + h - hh), w, hh, boxstyle="round,pad=0.008,rounding_size=0.012",
                         facecolor=header_color, edgecolor=border_color, linewidth=1.2, zorder=3)
    ax.add_patch(hdr)
    ax.text(x + w / 2, y + h - hh / 2, title, ha="center", va="center",
            color="white", fontweight="bold", fontsize=title_size, zorder=4)
    # Contenido
    body_text = "\n".join(lines)
    ax.text(x + 0.012, y + h - hh - 0.018, body_text, ha="left", va="top",
            color="#1E293B", fontsize=body_size, linespacing=1.32, zorder=4)


def draw_arrow(ax, x1, y1, x2, y2, color="#64748B", style="-|>", lw=1.4, label="", label_color="#DC2626"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=style, color=color, lw=lw, shrinkA=2, shrinkB=2), zorder=2)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my + 0.012, label, ha="center", va="center", fontsize=7.5,
                fontweight="bold", color=label_color,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=label_color, lw=0.8), zorder=5)


def make_01_oltp_diagram():
    fig, ax = plt.subplots(figsize=(13, 7.5), dpi=200)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.96, "Modelo Entidad-Relación: Base Transaccional Original (OLTP)",
            ha="center", va="center", fontsize=14, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.925, "7 tablas operacionales de Elite Retail UK con las fallas de integridad detectadas en rojo",
            ha="center", va="center", fontsize=10, color="#475569")

    # Centro: sales_raw_oltp
    draw_box(ax, 0.36, 0.38, 0.28, 0.28, "sales_raw_oltp (1,000,000 filas)",
             ["PK  txn_id", "FK  customer_id", "FK  product_id", "FK  store_id", "FK  staff_id",
              "     quantity (1..20)", "     payment_method", "     event_time (2025)"],
             header_color="#0F172A", body_color="#F1F5F9", border_color="#0F172A")

    # Clientes (Arriba izq)
    draw_box(ax, 0.04, 0.65, 0.25, 0.22, "customers_master (100,000)",
             ["PK  customer_id", "     first_name, last_name", "     email (23,967 dup.)",
              "     loyalty_tier (4 niveles)", "     registration_date (hasta 2026)"],
             header_color="#1D4ED8", border_color="#3B82F6")

    # Tiendas (Abajo izq)
    draw_box(ax, 0.04, 0.14, 0.25, 0.22, "store_locations (20)",
             ["PK  store_id", "     store_name, store_type", "     region, opening_year",
              "     square_footage", "FK? manager_id (101-120 huérfano)"],
             header_color="#047857", border_color="#10B981")

    # Empleados (Abajo centro)
    draw_box(ax, 0.37, 0.04, 0.26, 0.21, "staff_records (500)",
             ["PK  staff_id (201-700)", "     staff_name, job_title", "FK  store_id (otra tienda)",
              "     hire_date, is_full_time"],
             header_color="#B45309", border_color="#F59E0B")

    # Productos (Arriba der)
    draw_box(ax, 0.70, 0.62, 0.26, 0.25, "products_catalog (2,000)",
             ["PK  product_id", "FK  category_id, supplier_id", "     unit_cost, retail_price",
              "     reorder_level (733 <3 días)", "     is_active (212 inactivos)"],
             header_color="#6D28D9", border_color="#8B5CF6")

    # Categorias (Centro der)
    draw_box(ax, 0.72, 0.36, 0.24, 0.17, "product_categories (10)",
             ["PK  category_id", "     category_name", "     department", "     manager_name"],
             header_color="#7C3AED", border_color="#A78BFA")

    # Proveedores (Abajo der)
    draw_box(ax, 0.70, 0.07, 0.26, 0.22, "supplier_directory (100)",
             ["PK  supplier_id", "     company_name, country", "     credit_limit (excedido 100%)",
              "     payment_terms (35 inmediato)"],
             header_color="#BE123C", border_color="#F43F5E")

    # Conexiones y alertas rojas
    draw_arrow(ax, 0.29, 0.74, 0.36, 0.60, color="#DC2626", label="14.38% pre-registro", label_color="#DC2626")
    draw_arrow(ax, 0.29, 0.26, 0.36, 0.44, color="#047857")
    draw_arrow(ax, 0.50, 0.25, 0.50, 0.38, color="#DC2626", label="94.98% otra tienda\n8.20% pre-contrato", label_color="#DC2626")
    draw_arrow(ax, 0.29, 0.16, 0.37, 0.12, color="#DC2626", style="<->", label="manager_id roto", label_color="#DC2626")
    draw_arrow(ax, 0.70, 0.72, 0.64, 0.58, color="#DC2626", label="10.60% inactivos", label_color="#DC2626")
    draw_arrow(ax, 0.84, 0.53, 0.84, 0.62, color="#7C3AED")
    draw_arrow(ax, 0.78, 0.29, 0.68, 0.62, color="#BE123C")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "01_diagrama_oltp_original.png"), dpi=200)
    plt.close()


def make_02_dw_constellation():
    fig, ax = plt.subplots(figsize=(13, 8), dpi=200)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.96, "Data Warehouse Corporativo: Modelo Constelación (DW_Elite_Retail_Reestructurado)",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.925, "Dos tablas de hechos de distinta granularidad compartiendo dimensiones conformadas + Auditoría ETL",
            ha="center", va="center", fontsize=10, color="#475569")

    # Hecho 1: fact_ventas
    draw_box(ax, 0.32, 0.43, 0.32, 0.29, "HECHO: dw.fact_ventas (1,000,000)",
             ["PK  venta_key | UQ txn_id", "FK  tiempo_key, hora_key, cliente_key",
              "FK  producto_key, proveedor_key, tienda_key", "FK  empleado_key, metodo_pago_key",
              "Métricas: quantity, sales_amount, cost_amount, gross_margin",
              "Calidad: 4 banderas + es_transaccion_limpia"],
             header_color="#0F172A", body_color="#EFF6FF", border_color="#1D4ED8")

    # Hecho 2: fact_abastecimiento_mensual
    draw_box(ax, 0.68, 0.36, 0.28, 0.21, "HECHO: dw.fact_abastecimiento_mensual",
             ["Grano: Mes x Proveedor (1,200 filas)", "FK  proveedor_key | anio_mes",
              "Métricas: unidades_demandadas,", "costo_compras_mes, credit_limit_snapshot,",
              "ratio_costo_sobre_credito"],
             header_color="#9F1239", body_color="#FFF1F2", border_color="#E11D48")

    # Auditoria ETL
    draw_box(ax, 0.68, 0.08, 0.28, 0.16, "AUDITORÍA: dw.etl_audit_log",
             ["Control automático de calidad (8 reglas)", "registros_afectados, % e impacto monetario",
              "Severidad: CRÍTICA / ALTA / MEDIA"],
             header_color="#334155", body_color="#F8FAFC", border_color="#64748B")

    # Dimensiones alrededor
    draw_box(ax, 0.03, 0.72, 0.24, 0.16, "dw.dim_tiempo (364 días)",
             ["tiempo_key (AAAAMMDD)", "fecha, mes, trimestre, semestre", "dia_semana, es_fin_de_semana"],
             header_color="#0369A1", border_color="#0EA5E9")
    draw_box(ax, 0.36, 0.76, 0.24, 0.12, "dw.dim_hora (24 h)",
             ["hora_key (0..23)", "franja_horaria, es_horario_comercial"],
             header_color="#0369A1", border_color="#0EA5E9")
    draw_box(ax, 0.68, 0.72, 0.28, 0.16, "dw.dim_producto (2,000)",
             ["producto_key, SKU, marca, is_active", "category_name, department", "reorder_level, margen_catalogo_pct"],
             header_color="#6D28D9", border_color="#8B5CF6")

    draw_box(ax, 0.03, 0.45, 0.24, 0.18, "dw.dim_cliente (100,000)",
             ["cliente_key, full_name, rango_etario", "loyalty_tier_name, city", "es_email_duplicado, flag_reg_futuro"],
             header_color="#1D4ED8", border_color="#3B82F6")
    draw_box(ax, 0.03, 0.16, 0.24, 0.18, "dw.dim_tienda (20)",
             ["tienda_key, store_name, store_type", "region, square_footage, tamano_seg", "flag_manager_huerfano"],
             header_color="#047857", border_color="#10B981")

    draw_box(ax, 0.32, 0.14, 0.16, 0.17, "dw.dim_empleado",
             ["empleado_key (500)", "job_title, hire_date", "assigned_store_id", "is_full_time"],
             header_color="#B45309", border_color="#F59E0B")
    draw_box(ax, 0.50, 0.14, 0.15, 0.17, "dw.dim_metodo_pago",
             ["metodo_pago_key (4)", "Cash, Credit Card,", "Digital Wallet, Points", "es_digital"],
             header_color="#0F766E", border_color="#14B8A6")

    draw_box(ax, 0.70, 0.59, 0.24, 0.11, "dw.dim_proveedor (100)",
             ["proveedor_key, credit_limit,", "payment_terms, dias_credito_plazo"],
             header_color="#BE123C", border_color="#F43F5E")

    # Flechas
    draw_arrow(ax, 0.27, 0.78, 0.32, 0.66, "#0369A1")
    draw_arrow(ax, 0.48, 0.76, 0.48, 0.72, "#0369A1")
    draw_arrow(ax, 0.68, 0.78, 0.64, 0.66, "#6D28D9")
    draw_arrow(ax, 0.27, 0.54, 0.32, 0.54, "#1D4ED8")
    draw_arrow(ax, 0.27, 0.25, 0.32, 0.45, "#047857")
    draw_arrow(ax, 0.40, 0.31, 0.42, 0.43, "#B45309")
    draw_arrow(ax, 0.57, 0.31, 0.55, 0.43, "#0F766E")
    draw_arrow(ax, 0.70, 0.64, 0.64, 0.58, "#BE123C")
    draw_arrow(ax, 0.82, 0.61, 0.82, 0.57, "#BE123C")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "02_diagrama_dw_constelacion.png"), dpi=200)
    plt.close()


def make_03_datamarts_models():
    fig, ax = plt.subplots(figsize=(13, 8), dpi=200)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.96, "Arquitectura de los 4 Data Marts Departamentales (Estrella y Copo de Nieve)",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.925, "Cada área gerencial consume vistas limpias y especializadas sin consultar tablas crudas",
            ha="center", va="center", fontsize=10, color="#475569")

    # Cuadrante 1: DM1 Comercial (Estrella)
    draw_box(ax, 0.03, 0.50, 0.44, 0.39, "DM1: Comercial y Ventas (Modelo Estrella)",
             ["Centro: Ventas diarias/horarias (fact_ventas)",
              "Dimensiones: Tiempo (Día/Mes/Semestre), Tienda, Producto",
              "KPIs clave:",
              "  • Ventas totales, Costo, Margen Bruto (%)",
              "  • Control de fuga por SKUs inactivos (930.67 M)",
              "  • Comparativa Express vs Supermarket vs Online"],
             header_color="#1D4ED8", body_color="#EFF6FF", border_color="#3B82F6")

    # Cuadrante 2: DM2 Marketing (Estrella)
    draw_box(ax, 0.53, 0.50, 0.44, 0.39, "DM2: Marketing, Clientes y RFM (Modelo Estrella)",
             ["Centro: Comportamiento por cliente (fact_ventas + tiempo)",
              "Dimensiones: Cliente (Tier, Edad, Email dup.), Método de Pago",
              "KPIs clave:",
              "  • Recencia (días), Frecuencia y Valor Monetario (RFM)",
              "  • Uso real de Points por nivel de lealtad",
              "  • Segmentos: Campeones, Leales, En Riesgo, Dormidos"],
             header_color="#7C3AED", body_color="#F5F3FF", border_color="#8B5CF6")

    # Cuadrante 3: DM3 Finanzas (Copo de Nieve)
    draw_box(ax, 0.03, 0.05, 0.44, 0.39, "DM3: Finanzas y Proveedores (Modelo Copo de Nieve)",
             ["Centro: Abastecimiento mensual + Ventas",
              "Jerarquía Copo de Nieve: Producto -> Categoría -> Depto.",
              "                           Proveedor -> Plazo de Crédito",
              "KPIs clave:",
              "  • Ratio costo mensual / credit_limit (exposición 100%)",
              "  • Margen por categoría y evaluación ROI / Payback"],
             header_color="#BE123C", body_color="#FFF1F2", border_color="#F43F5E")

    # Cuadrante 4: DM4 Operaciones (Estrella)
    draw_box(ax, 0.53, 0.05, 0.44, 0.39, "DM4: Operaciones, Stock y RR.HH. (Modelo Estrella)",
             ["Centro: Desempeño operativo y cobertura de inventario",
              "Dimensiones: Tienda (ft2), Empleado (Rol/Turno), Producto",
              "KPIs clave:",
              "  • Productividad por pie2 (brecha 209k vs 28.9k)",
              "  • Días de cobertura de reorder_level (733 SKUs < 3 días)",
              "  • Auditoría de empleados fuera de tienda / pre-contrato"],
             header_color="#047857", body_color="#ECFDF5", border_color="#10B981")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "03_diagrama_datamarts_modelos.png"), dpi=200)
    plt.close()


def make_04_etl_and_audit(res_exec):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.8), dpi=200, gridspec_kw={"width_ratios": [1.0, 1.35]})

    # Izquierda: Flujo ETL
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1)
    ax1.axis("off")
    ax1.set_title("Flujo del Proceso ETL y Gobernanza", fontsize=12, fontweight="bold", color="#0F172A", pad=10)

    draw_box(ax1, 0.08, 0.76, 0.84, 0.16, "1. EXTRACCIÓN (Staging)",
             ["7 CSVs OLTP (1M ventas, 100k clientes, 2k SKUs, 20 tiendas)"],
             header_color="#334155", border_color="#64748B", body_size=8.2)
    draw_box(ax1, 0.08, 0.51, 0.84, 0.18, "2. TRANSFORMACIÓN Y REGLAS DE CALIDAD",
             ["• Granularidad diaria + hora  • Deduplicación email",
              "• Banderas: SKUs inactivos, pre-registro, otra tienda"],
             header_color="#1D4ED8", border_color="#3B82F6", body_size=8.2)
    draw_box(ax1, 0.08, 0.27, 0.84, 0.16, "3. CARGA AL DATA WAREHOUSE (Constelación)",
             ["8 Dimensiones + fact_ventas + fact_abastecimiento + audit_log"],
             header_color="#047857", border_color="#10B981", body_size=8.2)
    draw_box(ax1, 0.08, 0.04, 0.84, 0.16, "4. EXPLOTACIÓN EN 4 DATA MARTS Y WEB",
             ["Comercial, Marketing RFM, Finanzas, Operaciones + JSONs"],
             header_color="#7C3AED", border_color="#8B5CF6", body_size=8.2)

    draw_arrow(ax1, 0.5, 0.76, 0.5, 0.69, "#334155")
    draw_arrow(ax1, 0.5, 0.51, 0.5, 0.43, "#1D4ED8")
    draw_arrow(ax1, 0.5, 0.27, 0.5, 0.20, "#047857")

    # Derecha: Barras horizontales de auditoria
    audit = [a for a in res_exec["audit"] if a["severidad"] != "INFO"]
    labels_short = [
        "Venta SKU inactivo (is_active=0)",
        "Compra antes de registro cliente",
        "Empleado vende en otra tienda",
        "Empleado vende antes de contrato",
        "Cliente con email duplicado",
        "Tienda con gerente huérfano",
        "Mes-Proveedor > límite crédito",
    ]
    pcts = [a["porcentaje_sobre_total"] for a in audit]
    colors = ["#DC2626" if a["severidad"] == "CRÍTICA" else ("#EA580C" if a["severidad"] == "ALTA" else "#D97706") for a in audit]

    y_pos = np.arange(len(labels_short))
    bars = ax2.barh(y_pos, pcts, color=colors, height=0.6)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels_short, fontsize=9, color="#1E293B")
    ax2.invert_yaxis()
    ax2.set_xlabel("% de registros afectados en su tabla", fontsize=9.5, color="#334155")
    ax2.set_title("Anomalías Detectadas por la Auditoría ETL\n(Solo el 3.52% de las ventas son 100% limpias)", fontsize=11.5, fontweight="bold", color="#0F172A")
    ax2.set_xlim(0, 118)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)

    for bar, pct in zip(bars, pcts):
        ax2.text(bar.get_width() + 1.5, bar.get_y() + bar.get_height() / 2,
                 f"{pct:.2f}%", va="center", fontsize=8.8, fontweight="bold", color="#0F172A")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "04_flujo_etl_calidad.png"), dpi=200)
    plt.close()


def make_05_stats_stores_loyalty(dm_oper, dm_mkt):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.3), dpi=200)

    # Izquierda: square_footage vs ventas_por_pie2
    tiendas = pd.DataFrame(dm_oper["tiendas"])
    palette = {"Express": "#2563EB", "Supermarket": "#059669", "Online Warehouse": "#7C3AED"}
    for stype, grp in tiendas.groupby("store_type"):
        ax1.scatter(grp["square_footage"], grp["ventas_por_pie2"] / 1000.0,
                    label=stype, color=palette.get(stype, "#334155"), s=85, alpha=0.88, edgecolors="white", linewidth=1)

    z = np.polyfit(tiendas["square_footage"], tiendas["ventas_por_pie2"] / 1000.0, 1)
    xs = np.linspace(tiendas["square_footage"].min(), tiendas["square_footage"].max(), 50)
    ax1.plot(xs, np.polyval(z, xs), "--", color="#DC2626", lw=1.6, label="Tendencia (r = -0.88)")
    ax1.set_title("Productividad por Espacio vs. Tamaño de Tienda\n(Tiendas grandes subutilizadas: brecha 7.2x)", fontsize=11, fontweight="bold", color="#0F172A")
    ax1.set_xlabel("Superficie de tienda (pies²)", fontsize=9.5)
    ax1.set_ylabel("Ventas anuales por pie² (miles)", fontsize=9.5)
    ax1.legend(frameon=True, fontsize=8.5)
    ax1.grid(True, linestyle="--", alpha=0.4)

    # Derecha: Gasto promedio anual por Loyalty Tier
    tiers = pd.DataFrame(dm_mkt["loyalty_tiers"])
    order = ["Bronze", "Silver", "Gold", "Platinum"]
    tiers["loyalty_tier_name"] = pd.Categorical(tiers["loyalty_tier_name"], categories=order, ordered=True)
    tiers = tiers.sort_values("loyalty_tier_name")
    bar_colors = ["#B45309", "#64748B", "#EAB308", "#1E293B"]
    bars = ax2.bar(tiers["loyalty_tier_name"], tiers["valor_prom"] / 1000.0, color=bar_colors, width=0.52)
    ax2.set_ylim(0, 105)
    ax2.set_title("Gasto Promedio Anual por Nivel de Lealtad\n(ANOVA p = 0.6989: el programa no diferencia clientes)", fontsize=11, fontweight="bold", color="#0F172A")
    ax2.set_xlabel("Nivel de Lealtad (loyalty_tier)", fontsize=9.5)
    ax2.set_ylabel("Gasto anual promedio por cliente (miles)", fontsize=9.5)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for bar, val in zip(bars, tiers["valor_prom"]):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2.0,
                 f"{val/1000:.2f}k", ha="center", fontsize=9.5, fontweight="bold", color="#0F172A")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "05_estadistica_tiendas_y_lealtad.png"), dpi=200)
    plt.close()


def make_06_rfm_and_credit(dm_mkt, dm_fin):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.4), dpi=200)

    # Izquierda: Segmentos RFM
    rfm = pd.DataFrame(dm_mkt["rfm_segmentos"]).sort_values("clientes", ascending=True)
    colors_rfm = ["#94A3B8", "#F59E0B", "#EF4444", "#3B82F6", "#10B981"]
    bars1 = ax1.barh(rfm["segmento_rfm"], rfm["clientes"] / 1000.0, color=colors_rfm[-len(rfm):], height=0.55)
    ax1.set_xlim(0, rfm["clientes"].max() / 1000.0 * 1.25)
    ax1.set_title("Segmentación RFM de los 100,000 Clientes\n(Base para campañas CRM e incentivos)", fontsize=11, fontweight="bold", color="#0F172A")
    ax1.set_xlabel("Cantidad de clientes (miles)", fontsize=9.5)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    for bar, cnt in zip(bars1, rfm["clientes"]):
        ax1.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                 f"{cnt:,} ({cnt/1000:.1f}%)", va="center", fontsize=8.8, fontweight="bold", color="#0F172A")

    # Derecha: Top 10 proveedores con mayor exceso de credito
    prov = pd.DataFrame(dm_fin["proveedores"]).head(10).sort_values("ratio_mensual_sobre_credito", ascending=True)
    bars2 = ax2.barh(prov["company_name"], prov["ratio_mensual_sobre_credito"], color="#E11D48", height=0.58)
    ax2.set_xlim(0, prov["ratio_mensual_sobre_credito"].max() * 1.22)
    ax2.set_title("Top 10 Proveedores por Descalce de Crédito\n(Veces que el gasto mensual supera al credit_limit)", fontsize=11, fontweight="bold", color="#0F172A")
    ax2.set_xlabel("Ratio: Costo mensual promedio / Límite de crédito (veces)", fontsize=9.5)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    for bar, ratio in zip(bars2, prov["ratio_mensual_sobre_credito"]):
        ax2.text(bar.get_width() + 4, bar.get_y() + bar.get_height() / 2,
                 f"{ratio:.1f}x", va="center", fontsize=8.8, fontweight="bold", color="#881337")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "06_marketing_rfm_y_finanzas.png"), dpi=200)
    plt.close()


def make_07_optimization_and_projections(dm_fin, proy):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=200)

    # Izquierda: Optimizacion Lineal delta unidades %
    opt = pd.DataFrame(dm_fin["optimizacion"]["detalle_categorias"]).sort_values("delta_unidades_pct")
    bar_c = ["#DC2626" if v < 0 else "#059669" for v in opt["delta_unidades_pct"]]
    bars = ax1.barh(opt["category_name"], opt["delta_unidades_pct"], color=bar_c, height=0.6)
    ax1.axvline(0, color="#0F172A", lw=1)
    ax1.set_xlim(-22, 44)
    ax1.set_title("Optimización Lineal: Ajuste Óptimo de Inventario\n(+85.5 M anuales de margen con el mismo presupuesto)", fontsize=11, fontweight="bold", color="#0F172A")
    ax1.set_xlabel("Variación recomendada en volumen mensual (%)", fontsize=9.5)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    for bar, val in zip(bars, opt["delta_unidades_pct"]):
        offset = 1.2 if val >= 0 else -1.2
        ha = "left" if val >= 0 else "right"
        ax1.text(val + offset, bar.get_y() + bar.get_height() / 2,
                 f"{val:+.1f}%", va="center", ha=ha, fontsize=8.5, fontweight="bold", color="#0F172A")

    # Derecha: Proyeccion mensual ventas Actual vs H1, H2, H3
    mes = pd.DataFrame(proy["mensual"])
    x = mes["mes"]
    ax2.plot(x, mes["ventas_actual"] / 1e6, "o-", color="#64748B", lw=2, label="Actual 2025 (Línea Base)")
    ax2.plot(x, mes["ventas_h1"] / 1e6, "--", color="#F59E0B", lw=1.8, label="Horizonte 1 (Bloqueo Inactivos)")
    ax2.plot(x, mes["ventas_h2"] / 1e6, "s-", color="#2563EB", lw=2, label="Horizonte 2 (CRM + Estacionalidad)")
    ax2.plot(x, mes["ventas_h3"] / 1e6, "^-", color="#059669", lw=2.3, label="Horizonte 3 (Omnicanal + Óptimo)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"], fontsize=8.5)
    ax2.set_title("Proyección Mensual de Ventas por Horizonte de Ejecución\n(Recuperación estacional en Nov–Dic y expansión omnicanal)", fontsize=11, fontweight="bold", color="#0F172A")
    ax2.set_ylabel("Ventas mensuales (Millones)", fontsize=9.5)
    ax2.legend(fontsize=8.2, frameon=True)
    ax2.grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "07_optimizacion_y_proyeccion.png"), dpi=200)
    plt.close()


def make_08_gantt(res_exec):
    sols = res_exec["soluciones_gantt"][::-1]  # Invertir para que SOL-01 quede arriba
    fig, ax = plt.subplots(figsize=(13.5, 6.2), dpi=200)

    color_map = {
        "Horizonte 1 (Inmediato)": "#059669",
        "Horizonte 2 (Corto/Mediano)": "#2563EB",
        "Horizonte 3 (Largo Plazo)": "#7C3AED",
    }

    y_pos = np.arange(len(sols))
    for i, s in enumerate(sols):
        start = s["inicio_semana"]
        dur = s["fin_semana"] - s["inicio_semana"] + 1
        c = color_map[s["horizonte"]]
        ax.barh(i, dur, left=start - 0.5, height=0.58, color=c, alpha=0.92, edgecolor="white")
        ax.text(start + dur - 0.2, i,
                f"Sem {s['inicio_semana']}–{s['fin_semana']} | Beneficio est.: +{s['beneficio_anual_proyectado']/1e6:.0f}M/año",
                va="center", ha="left", fontsize=8.2, fontweight="bold", color="#1E293B")

    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"{s['id']}: {s['nombre']}" for s in sols], fontsize=9.2, color="#0F172A")
    ax.set_xlim(0, 54)
    ax.set_xticks([1, 4, 8, 12, 16, 20, 24, 28, 32, 36])
    ax.set_xticklabels([f"Sem {w}" for w in [1, 4, 8, 12, 16, 20, 24, 28, 32, 36]], fontsize=8.8)
    ax.axvline(4.5, color="#059669", linestyle=":", lw=1.2)
    ax.axvline(16.5, color="#2563EB", linestyle=":", lw=1.2)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.set_title("Planificación Temporal (Diagrama de Gantt) — Implementación de Soluciones Tecnológicas\n(Ordenadas desde resultados inmediatos hasta transformación estructural a 9 meses)",
                 fontsize=12, fontweight="bold", color="#0F172A", pad=12)

    handles = [patches.Patch(color=v, label=k) for k, v in color_map.items()]
    ax.legend(handles=handles, loc="upper right", frameon=True, fontsize=9)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "08_diagrama_gantt_soluciones.png"), dpi=200)
    plt.close()


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    setup_style()

    with open(os.path.join(WEB_DATA, "resumen_ejecutivo.json"), encoding="utf-8") as f:
        res_exec = json.load(f)
    with open(os.path.join(WEB_DATA, "dm_marketing.json"), encoding="utf-8") as f:
        dm_mkt = json.load(f)
    with open(os.path.join(WEB_DATA, "dm_finanzas.json"), encoding="utf-8") as f:
        dm_fin = json.load(f)
    with open(os.path.join(WEB_DATA, "dm_operaciones.json"), encoding="utf-8") as f:
        dm_oper = json.load(f)
    with open(os.path.join(WEB_DATA, "proyecciones_fases.json"), encoding="utf-8") as f:
        proy = json.load(f)

    make_01_oltp_diagram()
    make_02_dw_constellation()
    make_03_datamarts_models()
    make_04_etl_and_audit(res_exec)
    make_05_stats_stores_loyalty(dm_oper, dm_mkt)
    make_06_rfm_and_credit(dm_mkt, dm_fin)
    make_07_optimization_and_projections(dm_fin, proy)
    make_08_gantt(res_exec)
    print("8 diagramas y gráficos generados correctamente en", OUT_DIR)


if __name__ == "__main__":
    main()
