"""
Generador de diagramas en formato UML estricto (Clases/Entidades, Actividades,
Constelación, Estrella/Copo de Nieve, Componentes) y gráficos estadísticos y de
planificación financiera/Gantt para Proyecto_Integrador_Elite_Retail_UK.docx.
"""

import json
import os
import sqlite3
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Rectangle, FancyBboxPatch
import numpy as np
import pandas as pd


OUT_DIR = "./assets_doc"
WEB_DATA = "./web/public/data"
DB_PATH = "./DW_Elite_Retail_Reestructurado.db"


def setup_style():
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8
    plt.rcParams["figure.facecolor"] = "white"
    plt.rcParams["axes.facecolor"] = "white"


def draw_uml_class(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    stereotype: str,
    name: str,
    attributes: list[str],
    operations: list[str] | None = None,
    header_bg: str = "#1E3A8A",
    border_color: str = "#1E3A8A",
    body_bg: str = "#FFFFFF",
    font_attr: float = 7.4,
):
    """Dibuja una clase/tabla en notación UML estricta (3 compartimentos rectos)."""
    # Rectángulo base
    rect = Rectangle((x, y), w, h, facecolor=body_bg, edgecolor=border_color, linewidth=1.4, zorder=2)
    ax.add_patch(rect)

    # Compartimento superior (Estereotipo + Nombre)
    hdr_h = min(0.085, h * 0.34)
    hdr = Rectangle((x, y + h - hdr_h), w, hdr_h, facecolor=header_bg, edgecolor=border_color, linewidth=1.4, zorder=3)
    ax.add_patch(hdr)

    ax.text(x + w / 2, y + h - hdr_h * 0.30, f"«{stereotype}»",
            ha="center", va="center", color="#E2E8F0", fontsize=7.2, style="italic", zorder=4)
    ax.text(x + w / 2, y + h - hdr_h * 0.72, name,
            ha="center", va="center", color="white", fontsize=8.8, fontweight="bold", zorder=4)

    # División de atributos y métodos
    if operations:
        ops_h = min(0.065, (h - hdr_h) * 0.34)
        attr_top = y + h - hdr_h
        ops_top = y + ops_h
        ax.plot([x, x + w], [ops_top, ops_top], color=border_color, linewidth=1.0, zorder=3)
        ax.text(x + 0.008, attr_top - 0.01, "\n".join(attributes),
                ha="left", va="top", color="#0F172A", fontsize=font_attr, linespacing=1.25, zorder=4)
        ax.text(x + 0.008, ops_top - 0.008, "\n".join(operations),
                ha="left", va="top", color="#334155", fontsize=font_attr - 0.3, linespacing=1.2, zorder=4)
    else:
        ax.text(x + 0.008, y + h - hdr_h - 0.01, "\n".join(attributes),
                ha="left", va="top", color="#0F172A", fontsize=font_attr, linespacing=1.25, zorder=4)


def draw_uml_assoc(ax, x1, y1, x2, y2, m1="", m2="", label="", color="#334155", dashed=False, label_color="#0F172A"):
    """Dibuja asociación UML ortogonal/directa con multiplicidades."""
    ls = "--" if dashed else "-"
    ax.plot([x1, x2], [y1, y2], color=color, linewidth=1.3, linestyle=ls, zorder=1)
    if m1:
        dx = 0.015 if x2 >= x1 else -0.015
        dy = 0.015 if y2 >= y1 else -0.015
        ax.text(x1 + dx, y1 + dy, m1, fontsize=7.5, fontweight="bold", color=color, ha="center", va="center", zorder=5)
    if m2:
        dx = -0.015 if x2 >= x1 else 0.015
        dy = -0.015 if y2 >= y1 else 0.015
        ax.text(x2 + dx, y2 + dy, m2, fontsize=7.5, fontweight="bold", color=color, ha="center", va="center", zorder=5)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my, label, fontsize=7.1, fontweight="bold", color=label_color, ha="center", va="center",
                bbox=dict(boxstyle="square,pad=0.18", fc="white", ec=label_color, lw=0.8), zorder=5)


def make_01_uml_oltp():
    fig, ax = plt.subplots(figsize=(14, 8.2), dpi=200)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.965, "Diagrama UML de Clases / Entidades — Base Transaccional Original (OLTP)",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.935, "Notación UML con multiplicidades (1 ↔ 0..*) y puntos críticos de falla de integridad",
            ha="center", va="center", fontsize=9.8, color="#475569")

    draw_uml_class(
        ax, 0.35, 0.37, 0.29, 0.30,
        "OLTP Fact Table", "sales_raw_oltp (1,000,000)",
        ["+ «PK» txn_id : BIGINT", "+ «FK» customer_id : INT", "+ «FK» product_id : INT",
         "+ «FK» store_id : INT", "+ «FK» staff_id : INT", "+ quantity : INT (1..20)",
         "+ payment_method : VARCHAR", "+ event_time : DATETIME2"],
        ["+ registrarVenta() : sin validación cruzada"],
        header_bg="#0F172A", border_color="#0F172A", body_bg="#F8FAFC"
    )

    draw_uml_class(
        ax, 0.03, 0.62, 0.26, 0.27,
        "OLTP Master", "customers_master (100,000)",
        ["+ «PK» customer_id : INT", "+ first_name, last_name : VARCHAR",
         "+ email : VARCHAR (23,967 dup.)", "+ loyalty_tier : VARCHAR(20)",
         "+ registration_date : DATE"],
        ["! 4,459 altas en 2026 (> fecha venta)"],
        header_bg="#1D4ED8", border_color="#1D4ED8"
    )

    draw_uml_class(
        ax, 0.03, 0.10, 0.26, 0.26,
        "OLTP Master", "store_locations (20)",
        ["+ «PK» store_id : INT", "+ store_name, store_type : VARCHAR",
         "+ region : VARCHAR", "+ opening_year : SMALLINT",
         "+ square_footage : DECIMAL", "+ «FK?» manager_id : INT (101..120)"],
        ["! 100% manager_id huérfano"],
        header_bg="#047857", border_color="#047857"
    )

    draw_uml_class(
        ax, 0.36, 0.04, 0.27, 0.24,
        "OLTP Master", "staff_records (500)",
        ["+ «PK» staff_id : INT (201..700)", "+ staff_name, job_title : VARCHAR",
         "+ «FK» store_id : INT", "+ hire_date : DATE", "+ is_full_time : BIT"],
        ["! 94.98% ventas en otra tienda"],
        header_bg="#B45309", border_color="#B45309"
    )

    draw_uml_class(
        ax, 0.70, 0.61, 0.27, 0.28,
        "OLTP Catalog", "products_catalog (2,000)",
        ["+ «PK» product_id : INT", "+ «FK» category_id, supplier_id : INT",
         "+ sku_code, brand : VARCHAR", "+ unit_cost, retail_price : DECIMAL",
         "+ reorder_level : INT (733 <3d)", "+ is_active : BIT (212 = 0)"],
        ["! 10.60% ventas con is_active=0"],
        header_bg="#6D28D9", border_color="#6D28D9"
    )

    draw_uml_class(
        ax, 0.71, 0.35, 0.26, 0.19,
        "OLTP Lookup", "product_categories (10)",
        ["+ «PK» category_id : INT", "+ category_name : VARCHAR",
         "+ department : VARCHAR", "+ manager_name : VARCHAR"],
        None,
        header_bg="#7C3AED", border_color="#7C3AED"
    )

    draw_uml_class(
        ax, 0.70, 0.05, 0.27, 0.24,
        "OLTP Master", "supplier_directory (100)",
        ["+ «PK» supplier_id : INT", "+ company_name, country : VARCHAR",
         "+ credit_limit : DECIMAL", "+ payment_terms : VARCHAR"],
        ["! 100% excede credit_limit"],
        header_bg="#BE123C", border_color="#BE123C"
    )

    # Asociaciones UML con multiplicidades
    draw_uml_assoc(ax, 0.29, 0.72, 0.35, 0.58, "1", "0..*", "14.38% pre-registro", "#DC2626", label_color="#DC2626")
    draw_uml_assoc(ax, 0.29, 0.26, 0.35, 0.44, "1", "0..*", "", "#047857")
    draw_uml_assoc(ax, 0.495, 0.28, 0.495, 0.37, "1", "0..*", "94.98% otra tienda\n8.20% pre-contrato", "#DC2626", label_color="#DC2626")
    draw_uml_assoc(ax, 0.29, 0.16, 0.36, 0.16, "1", "0..1", "FK rota (101≠201)", "#DC2626", dashed=True, label_color="#DC2626")
    draw_uml_assoc(ax, 0.70, 0.72, 0.64, 0.57, "1", "0..*", "10.60% inactivos", "#DC2626", label_color="#DC2626")
    draw_uml_assoc(ax, 0.84, 0.54, 0.84, 0.61, "1", "1..*", "", "#7C3AED")
    draw_uml_assoc(ax, 0.70, 0.16, 0.67, 0.65, "1", "1..*", "", "#BE123C")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "01_uml_oltp_transaccional.png"), dpi=200)
    plt.close()


def make_02_uml_etl_actividades():
    fig, ax = plt.subplots(figsize=(14, 7.2), dpi=200)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.96, "Diagrama UML de Actividades (Carriles) — Proceso ETL y Gobernanza",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.925, "Flujo automatizado desde las fuentes OLTP hacia el Data Warehouse, los 4 Data Marts y la Web Estática",
            ha="center", va="center", fontsize=9.8, color="#475569")

    lanes = [
        (0.02, 0.22, "Carril 1: Fuentes OLTP (CSV)", "#F8FAFC", "#475569"),
        (0.24, 0.26, "Carril 2: Staging & Transformación", "#EFF6FF", "#1D4ED8"),
        (0.50, 0.24, "Carril 3: Calidad & Auditoría ETL", "#FFF1F2", "#BE123C"),
        (0.74, 0.24, "Carril 4: DW, Data Marts & Web", "#ECFDF5", "#047857"),
    ]
    for lx, lw, title, bg, col in lanes:
        ax.add_patch(Rectangle((lx, 0.06), lw, 0.82, facecolor=bg, edgecolor=col, linewidth=1.3, zorder=1))
        ax.add_patch(Rectangle((lx, 0.82), lw, 0.06, facecolor=col, edgecolor=col, linewidth=1.3, zorder=2))
        ax.text(lx + lw / 2, 0.85, title, ha="center", va="center", color="white", fontsize=9, fontweight="bold", zorder=3)

    def act_node(x, y, w, h, txt, bg="white", ec="#0F172A"):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.02",
                           facecolor=bg, edgecolor=ec, linewidth=1.3, zorder=3)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=8.2, color="#0F172A", fontweight="600", zorder=4)

    # Nodo inicial UML
    ax.add_patch(plt.Circle((0.13, 0.76), 0.018, color="#0F172A", zorder=4))
    act_node(0.04, 0.56, 0.18, 0.13, "Extraer 7 CSVs\n(1M ventas, 100k clientes,\n2k SKUs, 100 prov.)", ec="#475569")
    act_node(0.04, 0.30, 0.18, 0.13, "Validar esquema y\ntipos de datos base", ec="#475569")

    # Carril 2
    act_node(0.26, 0.62, 0.22, 0.14, "Crear dim_tiempo diaria\n(364d) + dim_hora (24h)", ec="#1D4ED8")
    act_node(0.26, 0.41, 0.22, 0.15, "Unir Catálogo + Categorías\nUnificar nombre + Rango etario\nPlazo crédito (0/30/60d)", ec="#1D4ED8")
    act_node(0.26, 0.19, 0.22, 0.15, "Generar Claves Sustitutas\nCalcular sales_amount,\ncost_amount, gross_margin", ec="#1D4ED8")

    # Carril 3 (Decisión UML rombo)
    act_node(0.52, 0.60, 0.20, 0.14, "Evaluar 8 Reglas Calidad:\nSKU inactivo, Pre-registro,\nOtra tienda, Crédito, Email", ec="#BE123C")
    diamond = patches.Polygon([[0.62, 0.52], [0.67, 0.45], [0.62, 0.38], [0.57, 0.45]],
                              closed=True, facecolor="#FFFBEB", edgecolor="#B45309", linewidth=1.4, zorder=3)
    ax.add_patch(diamond)
    ax.text(0.62, 0.45, "¿Limpia?", ha="center", va="center", fontsize=7.8, fontweight="bold", zorder=4)
    act_node(0.52, 0.18, 0.20, 0.13, "Marcar banderas (flag_*)\ny registrar impacto en\ndw.etl_audit_log", ec="#BE123C")

    # Carril 4
    act_node(0.76, 0.58, 0.20, 0.15, "Cargar DW Constelación\nfact_ventas (1M) +\nfact_abastecimiento (1,200)", ec="#047857")
    act_node(0.76, 0.35, 0.20, 0.15, "Materializar 4 Data Marts\n(Comercial, Marketing RFM,\nFinanzas, Operaciones)", ec="#047857")
    act_node(0.76, 0.15, 0.20, 0.12, "Exportar JSON Estáticos\n(web/public/data/*.json)", ec="#047857")

    # Nodo final UML (doble círculo)
    ax.add_patch(plt.Circle((0.86, 0.09), 0.018, fill=False, edgecolor="#0F172A", linewidth=1.6, zorder=4))
    ax.add_patch(plt.Circle((0.86, 0.09), 0.011, color="#0F172A", zorder=4))

    # Flechas flujo
    def arr(x1, y1, x2, y2, txt=""):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color="#334155", lw=1.3), zorder=2)
        if txt:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.015, txt, fontsize=7.2, fontweight="bold", ha="center", color="#0F172A")

    arr(0.13, 0.74, 0.13, 0.69)
    arr(0.13, 0.56, 0.13, 0.43)
    arr(0.22, 0.37, 0.26, 0.67)
    arr(0.37, 0.62, 0.37, 0.56)
    arr(0.37, 0.41, 0.37, 0.34)
    arr(0.48, 0.27, 0.52, 0.67)
    arr(0.62, 0.60, 0.62, 0.52)
    arr(0.62, 0.38, 0.62, 0.31, "No (96.5%)")
    arr(0.67, 0.45, 0.76, 0.65, "Sí (3.5%)")
    arr(0.72, 0.24, 0.76, 0.61)
    arr(0.86, 0.58, 0.86, 0.50)
    arr(0.86, 0.35, 0.86, 0.27)
    arr(0.86, 0.15, 0.86, 0.108)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "02_uml_etl_actividades.png"), dpi=200)
    plt.close()


def make_03_uml_dw_constelacion():
    fig, ax = plt.subplots(figsize=(14, 8.4), dpi=200)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.965, "Diagrama UML del Data Warehouse Corporativo (Esquema Constelación)",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.935, "DW_Elite_Retail_Reestructurado: 2 tablas de hechos + 8 dimensiones conformadas + Auditoría",
            ha="center", va="center", fontsize=9.8, color="#475569")

    draw_uml_class(
        ax, 0.32, 0.40, 0.33, 0.32,
        "Fact Table", "dw.fact_ventas (1,000,000)",
        ["+ «PK» venta_key : BIGINT | «UQ» txn_id",
         "+ «FK» tiempo_key, hora_key, cliente_key",
         "+ «FK» producto_key, proveedor_key, tienda_key",
         "+ «FK» empleado_key, metodo_pago_key",
         "+ quantity, unit_price, unit_cost",
         "+ sales_amount, cost_amount, gross_margin"],
        ["+ 4 Banderas calidad + es_transaccion_limpia"],
        header_bg="#0F172A", border_color="#1D4ED8", body_bg="#EFF6FF"
    )

    draw_uml_class(
        ax, 0.69, 0.35, 0.28, 0.23,
        "Fact Table", "dw.fact_abastecimiento_mensual",
        ["+ «PK» abastecimiento_key : BIGINT", "+ «FK» proveedor_key : INT",
         "+ anio_mes : INT (1,200 filas)", "+ unidades_demandadas : INT",
         "+ costo_compras_mes, credit_limit"],
        ["+ ratio_costo_sobre_credito"],
        header_bg="#9F1239", border_color="#BE123C", body_bg="#FFF1F2"
    )

    draw_uml_class(
        ax, 0.69, 0.07, 0.28, 0.19,
        "Audit Log", "dw.etl_audit_log (8 reglas)",
        ["+ «PK» audit_id : INT", "+ regla_calidad, severidad",
         "+ registros_afectados, porcentaje", "+ impacto_monetario : DECIMAL"],
        None,
        header_bg="#334155", border_color="#475569", body_bg="#F8FAFC"
    )

    # Dimensiones
    draw_uml_class(ax, 0.02, 0.72, 0.25, 0.18, "Dimension", "dw.dim_tiempo (364)",
                   ["+ «PK» tiempo_key (AAAAMMDD)", "+ fecha, anio, semestre, trimestre", "+ mes, dia_semana, es_fin_semana"], None, "#0369A1", "#0369A1")
    draw_uml_class(ax, 0.36, 0.77, 0.24, 0.14, "Dimension", "dw.dim_hora (24)",
                   ["+ «PK» hora_key (0..23)", "+ franja_horaria, es_horario_comercial"], None, "#0369A1", "#0369A1")
    draw_uml_class(ax, 0.69, 0.74, 0.28, 0.16, "Dimension", "dw.dim_producto (2,000)",
                   ["+ «PK» producto_key | product_id", "+ category_name, department", "+ is_active, reorder_level, margen_%"], None, "#6D28D9", "#6D28D9")
    draw_uml_class(ax, 0.02, 0.44, 0.25, 0.20, "Dimension", "dw.dim_cliente (100,000)",
                   ["+ «PK» cliente_key | customer_id", "+ full_name, rango_etario, city", "+ loyalty_tier_name, es_email_dup", "+ flag_registro_futuro"], None, "#1D4ED8", "#1D4ED8")
    draw_uml_class(ax, 0.02, 0.14, 0.25, 0.20, "Dimension", "dw.dim_tienda (20)",
                   ["+ «PK» tienda_key | store_id", "+ store_name, store_type, region", "+ square_footage, tamano_seg", "+ flag_manager_huerfano"], None, "#047857", "#047857")
    draw_uml_class(ax, 0.31, 0.08, 0.17, 0.19, "Dimension", "dw.dim_empleado",
                   ["+ «PK» empleado_key", "+ staff_id (500)", "+ job_title, hire_date", "+ assigned_store_id"], None, "#B45309", "#B45309")
    draw_uml_class(ax, 0.50, 0.08, 0.16, 0.19, "Dimension", "dw.dim_metodo_pago",
                   ["+ «PK» metodo_pago_key", "+ payment_method", "+ es_digital (4)"], None, "#0F766E", "#0F766E")
    draw_uml_class(ax, 0.69, 0.61, 0.28, 0.11, "Dimension", "dw.dim_proveedor (100)",
                   ["+ «PK» proveedor_key | supplier_id", "+ credit_limit, dias_credito_plazo"], None, "#BE123C", "#BE123C")

    # Asociaciones UML
    draw_uml_assoc(ax, 0.27, 0.78, 0.32, 0.66, "1", "0..*", color="#0369A1")
    draw_uml_assoc(ax, 0.48, 0.77, 0.48, 0.72, "1", "0..*", color="#0369A1")
    draw_uml_assoc(ax, 0.69, 0.80, 0.65, 0.66, "1", "0..*", color="#6D28D9")
    draw_uml_assoc(ax, 0.27, 0.54, 0.32, 0.54, "1", "0..*", color="#1D4ED8")
    draw_uml_assoc(ax, 0.27, 0.24, 0.32, 0.44, "1", "0..*", color="#047857")
    draw_uml_assoc(ax, 0.39, 0.27, 0.42, 0.40, "1", "0..*", color="#B45309")
    draw_uml_assoc(ax, 0.58, 0.27, 0.56, 0.40, "1", "0..*", color="#0F766E")
    draw_uml_assoc(ax, 0.69, 0.64, 0.65, 0.58, "1", "0..*", color="#BE123C")
    draw_uml_assoc(ax, 0.83, 0.61, 0.83, 0.58, "1", "1..*", color="#BE123C")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "03_uml_dw_constelacion.png"), dpi=200)
    plt.close()


def make_04_uml_datamarts():
    fig, ax = plt.subplots(figsize=(14, 8.6), dpi=200)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.965, "Diagramas UML de los 4 Data Marts (Modelos Estrella y Copo de Nieve)",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.935, "DM1, DM2 y DM4 siguen esquema Estrella; DM3 Finanzas implementa esquema Copo de Nieve jerárquico",
            ha="center", va="center", fontsize=9.8, color="#475569")

    # Marco de 4 paquetes UML
    pkgs = [
        (0.02, 0.49, 0.47, 0.41, "Package DM1: Comercial y Ventas [Modelo Estrella]", "#1D4ED8", "#EFF6FF"),
        (0.51, 0.49, 0.47, 0.41, "Package DM2: Marketing y Clientes RFM [Modelo Estrella]", "#6D28D9", "#F5F3FF"),
        (0.02, 0.04, 0.47, 0.41, "Package DM3: Finanzas y Proveedores [Modelo Copo de Nieve]", "#BE123C", "#FFF1F2"),
        (0.51, 0.04, 0.47, 0.41, "Package DM4: Operaciones, Stock y RR.HH. [Modelo Estrella]", "#047857", "#ECFDF5"),
    ]
    for px, py, pw, ph, ptitle, pcol, pbg in pkgs:
        ax.add_patch(Rectangle((px, py + ph - 0.045), 0.42, 0.045, facecolor=pcol, edgecolor=pcol, lw=1.2, zorder=2))
        ax.add_patch(Rectangle((px, py), pw, ph - 0.045, facecolor=pbg, edgecolor=pcol, lw=1.4, zorder=1))
        ax.text(px + 0.01, py + ph - 0.022, ptitle, ha="left", va="center", color="white", fontsize=8.3, fontweight="bold", zorder=3)

    # DM1 Estrella
    draw_uml_class(ax, 0.16, 0.60, 0.18, 0.15, "Fact", "fact_ventas", ["+ sales_amount", "+ gross_margin", "+ flag_inactivo"], None, "#1D4ED8", "#1D4ED8", font_attr=7.0)
    draw_uml_class(ax, 0.035, 0.72, 0.11, 0.11, "Dim", "dim_tiempo", ["+ día/mes/sem"], None, "#0369A1", "#0369A1", font_attr=6.8)
    draw_uml_class(ax, 0.36, 0.72, 0.115, 0.11, "Dim", "dim_hora", ["+ franja_24h"], None, "#0369A1", "#0369A1", font_attr=6.8)
    draw_uml_class(ax, 0.035, 0.51, 0.11, 0.11, "Dim", "dim_tienda", ["+ formato/reg"], None, "#047857", "#047857", font_attr=6.8)
    draw_uml_class(ax, 0.36, 0.51, 0.115, 0.11, "Dim", "dim_producto", ["+ is_active"], None, "#6D28D9", "#6D28D9", font_attr=6.8)
    draw_uml_assoc(ax, 0.145, 0.75, 0.16, 0.70, "1", "*")
    draw_uml_assoc(ax, 0.36, 0.75, 0.34, 0.70, "1", "*")
    draw_uml_assoc(ax, 0.145, 0.57, 0.16, 0.63, "1", "*")
    draw_uml_assoc(ax, 0.36, 0.57, 0.34, 0.63, "1", "*")

    # DM2 Estrella
    draw_uml_class(ax, 0.65, 0.62, 0.19, 0.15, "View / Fact", "v_perfil_rfm", ["+ recencia_dias", "+ frecuencia", "+ valor_monetario"], None, "#6D28D9", "#6D28D9", font_attr=7.0)
    draw_uml_class(ax, 0.525, 0.71, 0.11, 0.12, "Dim", "dim_cliente", ["+ loyalty_tier", "+ rango_etario"], None, "#1D4ED8", "#1D4ED8", font_attr=6.8)
    draw_uml_class(ax, 0.855, 0.71, 0.11, 0.12, "Dim", "dim_pago", ["+ Points/Card", "+ es_digital"], None, "#0F766E", "#0F766E", font_attr=6.8)
    draw_uml_class(ax, 0.67, 0.50, 0.15, 0.08, "Dim", "dim_tiempo", ["+ ultima_compra"], None, "#0369A1", "#0369A1", font_attr=6.8)
    draw_uml_assoc(ax, 0.635, 0.75, 0.65, 0.71, "1", "*")
    draw_uml_assoc(ax, 0.855, 0.75, 0.84, 0.71, "1", "*")
    draw_uml_assoc(ax, 0.745, 0.58, 0.745, 0.62, "1", "*")

    # DM3 Copo de Nieve (jerarquías normalizadas)
    draw_uml_class(ax, 0.04, 0.19, 0.15, 0.14, "Fact", "fact_abastec.", ["+ costo_mes", "+ ratio_credito"], None, "#BE123C", "#BE123C", font_attr=6.8)
    draw_uml_class(ax, 0.04, 0.06, 0.14, 0.10, "Dim", "dim_proveedor", ["+ credit_limit"], None, "#9F1239", "#9F1239", font_attr=6.8)
    draw_uml_class(ax, 0.21, 0.24, 0.13, 0.11, "Dim Nivel 1", "dim_producto", ["+ unit_cost"], None, "#6D28D9", "#6D28D9", font_attr=6.8)
    draw_uml_class(ax, 0.355, 0.24, 0.12, 0.11, "Dim Nivel 2", "categoria", ["+ category"], None, "#7C3AED", "#7C3AED", font_attr=6.8)
    draw_uml_class(ax, 0.355, 0.07, 0.12, 0.11, "Dim Nivel 3", "departamento", ["+ dept_mgr"], None, "#5B21B6", "#5B21B6", font_attr=6.8)
    draw_uml_assoc(ax, 0.11, 0.16, 0.11, 0.19, "1", "*")
    draw_uml_assoc(ax, 0.19, 0.28, 0.21, 0.28, "*", "1")
    draw_uml_assoc(ax, 0.34, 0.29, 0.355, 0.29, "*", "1", color="#7C3AED")
    draw_uml_assoc(ax, 0.415, 0.18, 0.415, 0.24, "1", "*", color="#5B21B6")

    # DM4 Estrella
    draw_uml_class(ax, 0.65, 0.18, 0.19, 0.14, "Fact", "v_operaciones", ["+ ventas_pie2", "+ dias_cobertura"], None, "#047857", "#047857", font_attr=7.0)
    draw_uml_class(ax, 0.525, 0.26, 0.11, 0.11, "Dim", "dim_tienda", ["+ sqft, region"], None, "#047857", "#047857", font_attr=6.8)
    draw_uml_class(ax, 0.855, 0.26, 0.11, 0.11, "Dim", "dim_empleado", ["+ rol, tienda"], None, "#B45309", "#B45309", font_attr=6.8)
    draw_uml_class(ax, 0.67, 0.055, 0.15, 0.085, "Dim", "dim_producto", ["+ reorder_level"], None, "#6D28D9", "#6D28D9", font_attr=6.8)
    draw_uml_assoc(ax, 0.635, 0.29, 0.65, 0.26, "1", "*")
    draw_uml_assoc(ax, 0.855, 0.29, 0.84, 0.26, "1", "*")
    draw_uml_assoc(ax, 0.745, 0.14, 0.745, 0.18, "1", "*")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "04_uml_datamarts_estrella_copo.png"), dpi=200)
    plt.close()


def make_05_uml_componentes_sistema():
    fig, ax = plt.subplots(figsize=(13.5, 6.5), dpi=200)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.95, "Diagrama UML de Componentes — Arquitectura Tecnológica de la Solución",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.91, "Desacoplamiento estático: el ETL procesa el Data Warehouse y alimenta directamente la suite web gerencial",
            ha="center", va="center", fontsize=9.8, color="#475569")

    draw_uml_class(ax, 0.03, 0.55, 0.22, 0.25, "Component", "Capa de Datos & ETL\n(Python + SQLite)",
                   ["+ etl_dw_elite_retail.py", "+ DW_Elite_Retail_Reestructurado", "+ analisis_y_exportacion.py", "+ scipy.optimize.linprog"], None, "#334155", "#334155")

    draw_uml_class(ax, 0.30, 0.55, 0.22, 0.25, "Artifact", "Repositorio Estático JSON\n(web/public/data/)",
                   ["+ resumen_ejecutivo.json", "+ dm_comercial / marketing.json", "+ dm_finanzas / operaciones.json", "+ proyecciones_fases.json"], None, "#0369A1", "#0369A1")

    draw_uml_class(ax, 0.58, 0.53, 0.39, 0.29, "Frontend SPA", "Suite Gerencial BI\n(React + TypeScript + Vite)",
                   ["+ Resumen Ejecutivo y Gantt (36 sem)", "+ Explorador de 4 Data Marts (Hora..Semestre)",
                    "+ Simulador Proyecciones (Actual vs H1/H2/H3)", "+ Visor de Modelos UML"], None, "#1D4ED8", "#1D4ED8", body_bg="#EFF6FF")

    # 4 Prototipos como subcomponentes abajo
    protos = [
        (0.04, "Prototype", "P1: POS Gate\n(SOL-01 / SOL-05)", ["Bloqueo SKUs inactivos", "Validación RBAC/Tier"], "#BE123C"),
        (0.28, "Prototype", "P2: Alertas Crédito\n& Stock (SOL-03)", ["Recálculo límites", "Reorden dinámico"], "#B45309"),
        (0.52, "Prototype", "P3: Portal Web\n& CRM RFM (SOL-06/08)", ["Catálogo activo online", "Incentivos por tier"], "#6D28D9"),
        (0.76, "Prototype", "P4: Asignador\nSucursal (SOL-05/07)", ["Turnos por formato", "Centralización SKUs"], "#047857"),
    ]
    for px, pst, pname, pattr, pcol in protos:
        draw_uml_class(ax, px, 0.10, 0.21, 0.25, pst, pname, pattr, None, pcol, pcol)
        draw_uml_assoc(ax, px + 0.105, 0.35, 0.77, 0.53, "", "", "«use»", color=pcol, dashed=True, label_color=pcol)

    draw_uml_assoc(ax, 0.25, 0.68, 0.30, 0.68, "", "", "Exporta JSON", "#0369A1")
    draw_uml_assoc(ax, 0.52, 0.68, 0.58, 0.68, "", "", "Fetch estático", "#1D4ED8")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "05_uml_arquitectura_sistema.png"), dpi=200)
    plt.close()


def make_06_auditoria_impacto(res_exec):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=200)
    audit = [a for a in res_exec["audit"] if a["severidad"] != "INFO"]
    labels = [
        "SKU inactivo vendido",
        "Compra pre-registro",
        "Empleado otra tienda",
        "Venta pre-contrato",
        "Email duplicado",
        "Gerente huérfano",
        "Exceso límite crédito",
    ]
    pcts = [a["porcentaje_sobre_total"] for a in audit]
    imp_m = [a["impacto_monetario"] / 1e6 for a in audit]
    cols = ["#BE123C" if a["severidad"] == "CRÍTICA" else ("#D97706" if a["severidad"] == "ALTA" else "#2563EB") for a in audit]

    y = np.arange(len(labels))
    b1 = ax1.barh(y, pcts, color=cols, height=0.58)
    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, fontsize=9)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 118)
    ax1.set_title("Frecuencia de Anomalías Detectadas (%)\n(Solo el 3.52% de transacciones son limpias)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("% registros afectados")
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    for bar, v in zip(b1, pcts):
        ax1.text(v + 1.5, bar.get_y() + bar.get_height() / 2, f"{v:.1f}%", va="center", fontsize=8.5, fontweight="bold")

    # Panel B: Impacto monetario donde aplica (>0)
    mask = [m > 0 for m in imp_m]
    lab_m = [l for l, k in zip(labels, mask) if k]
    val_m = [m for m, k in zip(imp_m, mask) if k]
    col_m = [c for c, k in zip(cols, mask) if k]
    y2 = np.arange(len(lab_m))
    b2 = ax2.barh(y2, val_m, color=col_m, height=0.55)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(lab_m, fontsize=9)
    ax2.invert_yaxis()
    ax2.set_xlim(0, max(val_m) * 1.22)
    ax2.set_title("Exposición Monetaria por Anomalía (Millones)\n(Volumen de negocio con falla de control)", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Millones (GBP)")
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    for bar, v in zip(b2, val_m):
        ax2.text(v + 120, bar.get_y() + bar.get_height() / 2, f"{v:,.1f} M", va="center", fontsize=8.5, fontweight="bold")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "06_auditoria_y_impacto_problemas.png"), dpi=200)
    plt.close()


def make_07_exploratorio_comercial(dm_com):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=200)

    cat = pd.DataFrame(dm_com["por_categoria"]).sort_values("ventas", ascending=True)
    y = np.arange(len(cat))
    ax1.barh(y, cat["ventas"] / 1e6, color="#1D4ED8", height=0.6, label="Ventas (M)")
    ax1.barh(y, cat["margen"] / 1e6, color="#047857", height=0.6, label="Margen Bruto (M)")
    ax1.set_yticks(y)
    ax1.set_yticklabels(cat["category_name"], fontsize=9)
    ax1.set_xlim(0, 1120)
    ax1.set_title("Ventas y Margen Bruto por Categoría (2025)\n(Márgenes uniformes entre 73.1% y 76.6%)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Millones (GBP)")
    ax1.legend(fontsize=8.5)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    for i, (_, r) in enumerate(cat.iterrows()):
        ax1.text(r["ventas"] / 1e6 + 10, i, f"{r['margen_pct']}% mg", va="center", fontsize=8, fontweight="bold")

    hora = pd.DataFrame(dm_com["por_hora"])
    ax2.plot(hora["hora"], hora["ventas"] / 1e6, "o-", color="#6D28D9", lw=2, label="Ventas por hora (M)")
    ax2.axhline(hora["ventas"].mean() / 1e6, color="#DC2626", linestyle="--", lw=1.3, label="Promedio plano 24h")
    ax2.set_ylim(30, 42)
    ax2.set_xticks(range(0, 24, 2))
    ax2.set_title("Distribución Horaria de Ventas (00h–23h)\n(Operación plana 24/7 sin picos ni control de turno)", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Hora del día")
    ax2.set_ylabel("Ventas anuales por hora (Millones)")
    ax2.legend(fontsize=8.5)
    ax2.grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "07_exploratorio_comercial_tiempo.png"), dpi=200)
    plt.close()


def make_08_estadistica(dm_oper, dm_mkt):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=200)
    tiendas = pd.DataFrame(dm_oper["tiendas"])
    palette = {"Express": "#2563EB", "Supermarket": "#059669", "Online Warehouse": "#7C3AED"}
    for stype, grp in tiendas.groupby("store_type"):
        ax1.scatter(grp["square_footage"], grp["ventas_por_pie2"] / 1000.0,
                    label=stype, color=palette.get(stype, "#334155"), s=90, alpha=0.88, edgecolors="white")
    z = np.polyfit(tiendas["square_footage"], tiendas["ventas_por_pie2"] / 1000.0, 1)
    xs = np.linspace(tiendas["square_footage"].min(), tiendas["square_footage"].max(), 50)
    ax1.plot(xs, np.polyval(z, xs), "--", color="#DC2626", lw=1.6, label="Correlación r = -0.8783")
    ax1.set_title("Correlación Tamaño vs. Productividad por pie²\n(Las tiendas grandes pierden eficiencia hasta 7.2x)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Superficie (pies²)")
    ax1.set_ylabel("Ventas por pie² (Miles)")
    ax1.legend(fontsize=8.3)
    ax1.grid(True, linestyle="--", alpha=0.4)

    tiers = pd.DataFrame(dm_mkt["loyalty_tiers"])
    order = ["Bronze", "Silver", "Gold", "Platinum"]
    tiers["loyalty_tier_name"] = pd.Categorical(tiers["loyalty_tier_name"], categories=order, ordered=True)
    tiers = tiers.sort_values("loyalty_tier_name")
    cols = ["#B45309", "#64748B", "#EAB308", "#1E293B"]
    bars = ax2.bar(tiers["loyalty_tier_name"], tiers["valor_prom"] / 1000.0, color=cols, width=0.5)
    ax2.set_ylim(0, 105)
    ax2.set_title("Gasto Anual Promedio por Nivel de Lealtad\n(ANOVA F = 0.476, p = 0.6989: sin diferenciación)", fontsize=11, fontweight="bold")
    ax2.set_ylabel("Gasto anual promedio (Miles)")
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for bar, v in zip(bars, tiers["valor_prom"]):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2, f"{v/1000:.2f}k", ha="center", fontweight="bold")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "08_estadistica_tiendas_y_lealtad.png"), dpi=200)
    plt.close()


def make_09_marketing_rfm_demografia(dm_mkt):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=200)
    rfm = pd.DataFrame(dm_mkt["rfm_segmentos"]).sort_values("clientes", ascending=True)
    cols = ["#94A3B8", "#F59E0B", "#EF4444", "#3B82F6", "#10B981"]
    b1 = ax1.barh(rfm["segmento_rfm"], rfm["clientes"] / 1000.0, color=cols[-len(rfm):], height=0.55)
    ax1.set_xlim(0, rfm["clientes"].max() / 1000.0 * 1.28)
    ax1.set_title("Segmentación RFM Real (99,996 Clientes Activos)\n(Base para campañas personalizadas e incentivos web)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Clientes (Miles)")
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    for bar, v in zip(b1, rfm["clientes"]):
        ax1.text(bar.get_width() + 0.6, bar.get_y() + bar.get_height() / 2, f"{v:,} ({v/1000:.1f}%)", va="center", fontsize=8.5, fontweight="bold")

    edad = pd.DataFrame(dm_mkt["rango_etario"])
    b2 = ax2.bar(edad["rango_etario"], edad["valor_total"] / 1e9, color="#7C3AED", width=0.5)
    ax2.set_ylim(0, edad["valor_total"].max() / 1e9 * 1.2)
    ax2.set_title("Participación de Ventas por Rango Etario\n(Oportunidad de campañas digitales por generación)", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Rango Etario")
    ax2.set_ylabel("Ventas Totales (Miles de Millones)")
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for bar, r in zip(b2, edad.itertuples()):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.08,
                 f"{r.valor_total/1e9:.2f}B\n({r.clientes:,} cli)", ha="center", fontsize=8.2, fontweight="bold")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "09_marketing_rfm_demografia.png"), dpi=200)
    plt.close()


def make_10_finanzas_y_stock(dm_fin):
    conn = sqlite3.connect(DB_PATH)
    cob = pd.read_sql("SELECT dias_cobertura_reorder FROM dm_operaciones_cobertura_inventario", conn)
    conn.close()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=200)
    prov = pd.DataFrame(dm_fin["proveedores"]).head(10).sort_values("ratio_mensual_sobre_credito", ascending=True)
    b1 = ax1.barh(prov["company_name"], prov["ratio_mensual_sobre_credito"], color="#BE123C", height=0.58)
    ax1.set_xlim(0, prov["ratio_mensual_sobre_credito"].max() * 1.22)
    ax1.set_title("Top 10 Proveedores con Exceso de Crédito\n(Compra mensual promedio / Límite registrado)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Veces sobre el límite de crédito (x)")
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    for bar, r in zip(b1, prov["ratio_mensual_sobre_credito"]):
        ax1.text(r + 5, bar.get_y() + bar.get_height() / 2, f"{r:.1f}x", va="center", fontsize=8.5, fontweight="bold", color="#881337")

    ax2.hist(cob["dias_cobertura_reorder"], bins=20, color="#0284C7", edgecolor="white", alpha=0.9)
    ax2.axvline(3.0, color="#DC2626", linestyle="--", lw=2, label="Umbral crítico (< 3 días: 733 SKUs)")
    ax2.axvline(cob["dias_cobertura_reorder"].mean(), color="#047857", linestyle="-", lw=2, label=f"Promedio actual ({cob['dias_cobertura_reorder'].mean():.2f} días)")
    ax2.set_title("Distribución de Cobertura de Stock (2,000 SKUs)\n(El 36.65% del catálogo cubre menos de 3 días de venta)", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Días de cobertura del punto de reorden actual")
    ax2.set_ylabel("Cantidad de SKUs")
    ax2.legend(fontsize=8.5)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "10_finanzas_proveedores_y_stock.png"), dpi=200)
    plt.close()


def make_11_optimizacion_y_proyeccion(dm_fin, proy):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=200)
    opt = pd.DataFrame(dm_fin["optimizacion"]["detalle_categorias"]).sort_values("delta_unidades_pct")
    bar_c = ["#DC2626" if v < 0 else "#047857" for v in opt["delta_unidades_pct"]]
    bars = ax1.barh(opt["category_name"], opt["delta_unidades_pct"], color=bar_c, height=0.58)
    ax1.axvline(0, color="#0F172A", lw=1)
    ax1.set_xlim(-22, 45)
    ax1.set_title("Modelo de Optimización Lineal (Fase 5)\n(+85.49 M/año de margen con igual presupuesto)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Variación óptima de volumen mensual (%)")
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    for bar, val in zip(bars, opt["delta_unidades_pct"]):
        off = 1.2 if val >= 0 else -1.2
        ha = "left" if val >= 0 else "right"
        ax1.text(val + off, bar.get_y() + bar.get_height() / 2, f"{val:+.1f}%", va="center", ha=ha, fontsize=8.5, fontweight="bold")

    mes = pd.DataFrame(proy["mensual"])
    x = mes["mes"]
    ax2.plot(x, mes["ventas_actual"] / 1e6, "o-", color="#64748B", lw=2, label="Actual 2025")
    ax2.plot(x, mes["ventas_h1"] / 1e6, "--", color="#D97706", lw=1.8, label="Horizonte 1 (Sem 1–4)")
    ax2.plot(x, mes["ventas_h2"] / 1e6, "s-", color="#1D4ED8", lw=2, label="Horizonte 2 (Mes 2–4)")
    ax2.plot(x, mes["ventas_h3"] / 1e6, "^-", color="#047857", lw=2.3, label="Horizonte 3 (Mes 4–9)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"], fontsize=8.5)
    ax2.set_title("Proyección Mensual de Ventas por Horizonte\n(Impacto de campañas estacionales y canal web)", fontsize=11, fontweight="bold")
    ax2.set_ylabel("Ventas mensuales (Millones)")
    ax2.legend(fontsize=8.2)
    ax2.grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "11_optimizacion_y_proyecciones_horizontes.png"), dpi=200)
    plt.close()


def make_12_gantt(res_exec):
    sols = res_exec["soluciones_gantt"][::-1]
    fig, ax = plt.subplots(figsize=(13.5, 6.2), dpi=200)
    color_map = {
        "Horizonte 1 (Inmediato)": "#047857",
        "Horizonte 2 (Corto/Mediano)": "#1D4ED8",
        "Horizonte 3 (Largo Plazo)": "#6D28D9",
    }
    y_pos = np.arange(len(sols))
    for i, s in enumerate(sols):
        start = s["inicio_semana"]
        dur = s["fin_semana"] - s["inicio_semana"] + 1
        c = color_map[s["horizonte"]]
        ax.barh(i, dur, left=start - 0.5, height=0.58, color=c, alpha=0.92, edgecolor="white")
        ax.text(start + dur - 0.1, i,
                f"Sem {s['inicio_semana']}–{s['fin_semana']} | Beneficio: +{s['beneficio_anual_proyectado']/1e6:.0f}M/año",
                va="center", ha="left", fontsize=8.3, fontweight="bold", color="#1E293B")

    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"{s['id']}: {s['nombre']}" for s in sols], fontsize=9.2)
    ax.set_xlim(0, 54)
    ax.set_xticks([1, 4, 8, 12, 16, 20, 24, 28, 32, 36])
    ax.set_xticklabels([f"Sem {w}" for w in [1, 4, 8, 12, 16, 20, 24, 28, 32, 36]], fontsize=8.8)
    ax.axvline(4.5, color="#047857", linestyle=":", lw=1.3)
    ax.axvline(16.5, color="#1D4ED8", linestyle=":", lw=1.3)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.set_title("Diagrama de Gantt — Planificación de Ejecución de Soluciones Tecnológicas (36 Semanas)",
                 fontsize=12, fontweight="bold", pad=12)
    handles = [patches.Patch(color=v, label=k) for k, v in color_map.items()]
    ax.legend(handles=handles, loc="upper right", frameon=True, fontsize=9)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "12_planificacion_gantt_detallado.png"), dpi=200)
    plt.close()


def make_13_planificacion_financiera_roi(res_exec):
    sols = res_exec["soluciones_gantt"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=200)

    # Panel A: Inversion vs Beneficio por Horizonte
    horizontes = ["Horizonte 1 (Inmediato)", "Horizonte 2 (Corto/Mediano)", "Horizonte 3 (Largo Plazo)"]
    inv_h = [sum(s["inversion_estimada"] for s in sols if s["horizonte"] == h) / 1e6 for h in horizontes]
    ben_h = [sum(s["beneficio_anual_proyectado"] for s in sols if s["horizonte"] == h) / 1e6 for h in horizontes]
    x = np.arange(len(horizontes))
    w = 0.35
    b1 = ax1.bar(x - w / 2, inv_h, width=w, color="#64748B", label="Inversión (Millones)")
    b2 = ax1.bar(x + w / 2, ben_h, width=w, color="#047857", label="Beneficio Anual Estimado (Millones)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(["Horizonte 1\n(Sem 1–4)", "Horizonte 2\n(Sem 5–16)", "Horizonte 3\n(Sem 15–36)"], fontsize=9)
    ax1.set_title("Planificación Financiera: Inversión vs. Beneficio por Horizonte\n(H1 y H2 autofinancian el despliegue estructural de H3)", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Millones (GBP)")
    ax1.set_yscale("log")
    ax1.legend(fontsize=8.5)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for bar, v in zip(b1, inv_h):
        ax1.text(bar.get_x() + bar.get_width() / 2, v * 1.15, f"{v:.2f}M", ha="center", fontsize=8.2, fontweight="bold")
    for bar, v in zip(b2, ben_h):
        ax1.text(bar.get_x() + bar.get_width() / 2, v * 1.15, f"{v:.0f}M", ha="center", fontsize=8.2, fontweight="bold", color="#065F46")

    # Panel B: Curva de mejora acumulada de transacciones limpias y margen %
    etapas = ["Actual 2025", "Horizonte 1\n(Sem 4)", "Horizonte 2\n(Mes 4)", "Horizonte 3\n(Mes 9)"]
    limpias = [3.52, 88.5, 97.2, 99.6]
    margen_pct = [74.78, 75.67, 75.90, 77.62]
    ax2_t = ax2.twinx()
    l1 = ax2.plot(etapas, limpias, "o-", color="#1D4ED8", lw=2.5, markersize=8, label="% Transacciones Limpias")
    l2 = ax2_t.plot(etapas, margen_pct, "s--", color="#047857", lw=2.2, markersize=8, label="Margen Bruto (%)")
    ax2.set_ylim(0, 110)
    ax2_t.set_ylim(72, 80)
    ax2.set_title("Evolución Proyectada de Calidad y Rentabilidad\n(Impacto acumulado de la hoja de ruta)", fontsize=11, fontweight="bold")
    ax2.set_ylabel("% Transacciones Limpias", color="#1D4ED8")
    ax2_t.set_ylabel("Margen Bruto (%)", color="#047857")
    ax2.grid(True, linestyle="--", alpha=0.4)
    for i, v in enumerate(limpias):
        ax2.text(i, v + 3.5, f"{v}%", ha="center", fontsize=8.5, fontweight="bold", color="#1D4ED8")
    for i, v in enumerate(margen_pct):
        ax2_t.text(i, v + 0.3, f"{v}%", ha="center", fontsize=8.5, fontweight="bold", color="#047857")
    lines = l1 + l2
    labels_leg = [l.get_label() for l in lines]
    ax2.legend(lines, labels_leg, loc="lower right", fontsize=8.5)

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "13_planificacion_inversion_vs_beneficio.png"), dpi=200)
    plt.close()


def main():
    # Limpiar PNGs antiguos de assets_doc para no dejar archivos obsoletos
    os.makedirs(OUT_DIR, exist_ok=True)
    for old_f in os.listdir(OUT_DIR):
        if old_f.endswith(".png"):
            os.remove(os.path.join(OUT_DIR, old_f))

    setup_style()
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

    make_01_uml_oltp()
    make_02_uml_etl_actividades()
    make_03_uml_dw_constelacion()
    make_04_uml_datamarts()
    make_05_uml_componentes_sistema()
    make_06_auditoria_impacto(res_exec)
    make_07_exploratorio_comercial(dm_com)
    make_08_estadistica(dm_oper, dm_mkt)
    make_09_marketing_rfm_demografia(dm_mkt)
    make_10_finanzas_y_stock(dm_fin)
    make_11_optimizacion_y_proyeccion(dm_fin, proy)
    make_12_gantt(res_exec)
    make_13_planificacion_financiera_roi(res_exec)
    print("13 diagramas UML y gráficos generados en", OUT_DIR)


if __name__ == "__main__":
    main()
