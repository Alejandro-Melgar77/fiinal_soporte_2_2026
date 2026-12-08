"""
Generador del documento Word integral y formal para Gerencia:
Proyecto_Integrador_Elite_Retail_UK_Completo.docx

Cumple punto por punto cada fase, materia y subtema de Proyecto Integrador.docx,
incluye Presentación del caso, Identificación del problema u oportunidad y Objetivos,
diagramas en notación UML, la tabla exacta de 10 propuestas (id, propuesta, como,
costo, tiempo, cambios) y 1 gráfico significativo debajo por cada propuesta.
"""

import json
import os
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Inches, Pt, RGBColor


ASSETS = "./assets_doc"
PROP_ASSETS = "./assets_doc/propuestas"
WEB_DATA = "./web/public/data"
OUT_DOCX = "./Proyecto_Integrador_Elite_Retail_UK_Completo.docx"


def set_cell_bg(cell, hex_color: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    hdr_cells = table.rows[0].cells
    for j, h in enumerate(headers):
        hdr_cells[j].text = ""
        p = hdr_cells[j].paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_bg(hdr_cells[j], "1E3A8A")

    for i, row_data in enumerate(rows):
        cells = table.rows[i + 1].cells
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_data):
            cells[j].text = ""
            p = cells[j].paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(8.8)
            run.font.color.rgb = RGBColor(30, 41, 59)
            set_cell_bg(cells[j], bg)

    if col_widths:
        for row in table.rows:
            for j, w in enumerate(col_widths):
                row.cells[j].width = Inches(w)
    doc.add_paragraph()


def add_heading_clean(doc: Document, text: str, level: int = 1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        if level == 1:
            run.font.color.rgb = RGBColor(15, 23, 42)
            run.font.size = Pt(15)
        elif level == 2:
            run.font.color.rgb = RGBColor(30, 58, 138)
            run.font.size = Pt(12.5)
        else:
            run.font.color.rgb = RGBColor(51, 65, 85)
            run.font.size = Pt(11)
    return h


def add_image_with_caption(doc: Document, path: str, caption: str, width_inches: float = 6.2):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.add_run().add_picture(path, width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_cap.add_run(caption)
    r.italic = True
    r.font.size = Pt(8.8)
    r.font.color.rgb = RGBColor(71, 85, 105)


def add_bullet(doc: Document, bold_prefix: str, text: str):
    p = doc.add_paragraph(style="List Bullet")
    r1 = p.add_run(bold_prefix)
    r1.bold = True
    r1.font.size = Pt(10.5)
    r2 = p.add_run(text)
    r2.font.size = Pt(10.5)
    return p


def build_document():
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
    with open("./propuestas_10.json", encoding="utf-8") as f:
        propuestas = json.load(f)

    doc = Document()
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10.5)
    normal_style.font.color.rgb = RGBColor(30, 41, 59)

    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)

    k = res_exec["kpis_global"]
    est = res_exec["estadistica"]
    opt = dm_fin["optimizacion"]

    # =========================================================================
    # PORTADA EJECUTIVA
    # =========================================================================
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(32)
    r_sub = p_top.add_run(
        "PROYECTO INTEGRADOR\n"
        "ENFOQUE: SOLUCIÓN DE INTELIGENCIA DE NEGOCIOS PARA LA TOMA DE DECISIONES\n\n"
    )
    r_sub.bold = True
    r_sub.font.size = Pt(11.5)
    r_sub.font.color.rgb = RGBColor(37, 99, 235)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run(
        "Diagnóstico Empresarial, Reestructuración del Data Warehouse en Data Marts "
        "y Plan de Soluciones Tecnológicas para Elite Retail UK"
    )
    r_title.bold = True
    r_title.font.size = Pt(21)
    r_title.font.color.rgb = RGBColor(15, 23, 42)

    p_obj = doc.add_paragraph()
    p_obj.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_obj.paragraph_format.space_before = Pt(20)
    r_obj = p_obj.add_run(
        "Objetivo general del proyecto integrador:\n"
        "Desarrollar una solución de análisis y toma de decisiones basada en datos para una organización, "
        "integrando herramientas estadísticas, modelización, optimización, gestión financiera, "
        "marketing y almacenamiento de datos."
    )
    r_obj.font.size = Pt(11)
    r_obj.font.color.rgb = RGBColor(71, 85, 105)

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_before = Pt(65)
    r_meta = p_meta.add_run(
        "Organización analizada: Elite Retail UK (Periodo analizado: Año 2025 — 1,000,000 de transacciones)\n"
        "Divisa de referencia: Libras esterlinas (GBP)\n"
        "Presentación dirigida a: Alta Gerencia y Comité Evaluador\n\n"
        "Autores / Integrantes: [Completar nombres]  |  Docente: [Completar nombre]\n"
        "Gestión: 2-2026"
    )
    r_meta.font.size = Pt(10)
    r_meta.font.color.rgb = RGBColor(100, 116, 139)

    doc.add_page_break()

    # =========================================================================
    # PRESENTACIÓN DEL CASO / IDENTIFICACIÓN / OBJETIVOS (APERTURA FORMAL)
    # =========================================================================
    add_heading_clean(doc, "Presentación del caso", level=1)
    doc.add_paragraph(
        "Elite Retail UK es una empresa minorista con presencia nacional en el Reino Unido. Su operación comercial "
        "atiende a 100,000 clientes registrados mediante una red de 20 sucursales distribuidas en cinco regiones "
        "(Central, West, North, South y East). Con el propósito de atender distintos hábitos de compra, la compañía "
        "administra tres formatos de establecimiento: 8 supermercados (Supermarket), 7 locales de proximidad "
        "(Express) y 5 centros orientados a despacho digital (Online Warehouse), cuyas superficies oscilan entre "
        "2,061 y 14,887 pies cuadrados."
    )
    doc.add_paragraph(
        "Para sostener su actividad comercial, la organización cuenta con un catálogo de 2,000 artículos agrupados "
        "en 10 categorías de consumo (Electrónica, Electrodomésticos, Muebles, Vestimenta, Calzado, Juguetes, "
        "Alimentos, Belleza, Automotriz y Deportes), abastecidos por 100 proveedores internacionales. En el plano "
        "operativo dispone de 500 colaboradores (251 a tiempo completo y 249 a tiempo parcial) distribuidos en "
        "cuatro cargos: Auxiliar de Inventario, Cajero, Jefe de Piso y Gerente de Tienda."
    )
    add_styled_table(
        doc,
        ["Indicador operativo y financiero de Elite Retail UK", "Cifra observada (Año 2025)"],
        [
            ["Periodo analizado en las transacciones", "01 de enero de 2025 al 30 de diciembre de 2025"],
            ["Transacciones registradas", f"{int(k['total_transacciones']):,} operaciones únicas"],
            ["Unidades vendidas", f"{int(k['total_unidades']):,} unidades"],
            ["Clientes activos con al menos una compra", f"{int(k['clientes_activos']):,} de 100,000 registrados"],
            ["Ingresos brutos por ventas", f"{k['ventas_totales']:,.2f} GBP"],
            ["Costo total de mercadería vendida", f"{k['costo_total']:,.2f} GBP"],
            ["Margen bruto global", f"{k['margen_bruto']:,.2f} GBP (74.78%)"],
            ["Ticket promedio y unidades por compra", f"{k['ticket_promedio']:,.2f} GBP ({k['unidades_por_ticket']} unidades)"],
        ],
        col_widths=[3.6, 3.1],
    )

    add_heading_clean(doc, "Identificación del problema u oportunidad", level=1)
    doc.add_paragraph(
        "Si bien el volumen de ventas anuales refleja una empresa de gran escala, una revisión detallada de sus "
        "registros históricos mediante el nuevo almacén de datos evidenció una debilidad crítica en los controles "
        "internos de operación: de 1,000,000 de ventas realizadas en 2025, únicamente 35,247 transacciones (3.52%) "
        "cumplen íntegramente con las reglas de validez comercial, financiera y administrativa. El 96.48% restante "
        "presenta al menos una irregularidad."
    )
    doc.add_paragraph(
        "Entre los problemas de mayor impacto destacan la facturación de 212 productos dados de baja por 930.67 millones "
        "de GBP, la superación sistemática de los límites de crédito en el 100% de los meses con proveedores, la "
        "existencia de 733 artículos con menos de tres días de inventario de respaldo y un programa de fidelización "
        "que no logra incentivar un mayor gasto entre los clientes de categorías superiores."
    )
    doc.add_paragraph(
        "Frente a este escenario surge una oportunidad estratégica de alto valor para la gerencia: ordenar los procesos "
        "de control en caja, corregir los registros maestros, segmentar adecuadamente a los clientes y redistribuir el "
        "surtido según la capacidad de cada formato permitiría mejorar sustancialmente la rentabilidad y la liquidez "
        "sin necesidad de ampliar la infraestructura física ni incrementar el presupuesto de compras."
    )

    add_heading_clean(doc, "Objetivos", level=1)
    add_bullet(
        doc,
        "Objetivo general: ",
        "Desarrollar una solución integral de Inteligencia de Negocios para Elite Retail UK que unifique y depure sus fuentes "
        "transaccionales, cuantifique sus brechas operativas mediante métodos estadísticos, financieros, de marketing y de "
        "optimización, y proponga una hoja de ruta tecnológica con prototipos funcionales orientados a la toma de decisiones gerenciales.",
    )
    add_bullet(
        doc,
        "Objetivo específico 1 (Saneamiento y control operativo): ",
        "Elevar la proporción de transacciones completamente válidas desde el 3.52% actual hasta más del 88% durante el primer "
        "mes de ejecución y superar el 99% al noveno mes, eliminando la venta de artículos inactivos y el registro cruzado de personal.",
    )
    add_bullet(
        doc,
        "Objetivo específico 2 (Estabilidad financiera y abastecimiento): ",
        "Regularizar los límites de crédito y plazos de pago con los 100 proveedores y ampliar la cobertura mínima de inventario "
        "desde 3.84 días promedio hacia un rango seguro de 14 a 18 días.",
    )
    add_bullet(
        doc,
        "Objetivo específico 3 (Crecimiento comercial y eficiencia): ",
        "Incrementar la rentabilidad del surtido mediante programación lineal (+85.49 millones de GBP anuales adicionales de margen "
        "con el mismo capital de compras), diferenciar el programa de lealtad según el comportamiento real de compra y activar "
        "la demanda estacional del último trimestre del año.",
    )

    doc.add_page_break()

    # =========================================================================
    # FASE 1. Identificación del problema empresarial (Proyecto Integrador I)
    # =========================================================================
    add_heading_clean(doc, "FASE 1. Identificación del problema empresarial", level=1)
    add_heading_clean(doc, "Proyecto Integrador I", level=2)

    add_heading_clean(doc, "Identificación del problema u oportunidad", level=3)
    doc.add_paragraph(
        "Para orientar las decisiones de la Alta Gerencia hacia acciones de retorno rápido, los ocho problemas "
        "identificados en el diagnóstico se agruparon y ordenaron según el beneficio directo e inmediato que otorga "
        "su resolución:"
    )
    add_styled_table(
        doc,
        ["Prioridad", "Problema detectado", "Evidencia observada en los datos", "Beneficio directo al resolverlo"],
        [
            ["1", "Venta sin bloqueo de productos inactivos", "212 artículos con estado inactivo generaron 106,026 ventas (10.60%) por 930.67 M GBP.", "Detiene errores de facturación, reclamos y costos ocultos de reposición desde el primer día."],
            ["2", "Descalce de crédito y plazos con proveedores", "100% de meses-proveedor exceden el límite de crédito (exceso acumulado: 2,142.31 M GBP); 35 exigen pago inmediato.", "Evita bloqueos de despacho y mejora el flujo de caja al negociar plazos de 30 y 60 días."],
            ["3", "Puntos de reorden insuficientes", "733 de 2,000 artículos (36.65%) cubren menos de 3 días de venta (promedio general: 3.84 días).", "Previene quiebres de inventario y pérdida de ventas en productos de alta rotación."],
            ["4", "Programa de lealtad y puntos sin diferenciación", "Los niveles Bronce, Plata, Oro y Platino gastan igual (~86,200 GBP/año) y usan puntos en idéntica proporción (~25%).", "Incrementa la frecuencia de compra y retiene a los clientes de mayor valor económico."],
            ["5", "Subutilización espacial y ausencia de estacionalidad", "Tiendas de 14,887 ft² venden igual que locales de 2,061 ft² (brecha 7.25x); noviembre y diciembre venden menos que enero.", "Eleva la rentabilidad por metro cuadrado y capta picos de demanda en temporada alta."],
            ["6", "Duplicidad y fechas inconsistentes en clientes", "23,967 clientes (23.97%) comparten correo electrónico y 143,804 ventas (14.38%) ocurrieron antes de la fecha de alta.", "Permite campañas comerciales precisas sin envíos duplicados ni distorsiones de antigüedad."],
            ["7", "Descontrol de personal, cargos y sucursales", "94.98% de las ventas fueron cobradas por personal asignado a otra tienda y el cargo de bodega registra más cobros que los cajeros.", "Previene fraudes en caja, aclara la productividad individual y optimiza la asignación de turnos."],
            ["8", "Gerentes de tienda sin vínculo válido", "Las 20 tiendas apuntan a códigos de gerente (101–120) inexistentes en la nómina de personal (201–700).", "Establece responsabilidad directa y rendición de cuentas en cada sucursal."],
        ],
        col_widths=[0.6, 1.65, 2.25, 2.2],
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "06_auditoria_y_impacto_problemas.png"),
        "Figura 1. Frecuencia de anomalías operativas detectadas y exposición monetaria asociada en el año 2025.",
    )

    add_heading_clean(doc, "Objetivo del proyecto", level=3)
    doc.add_paragraph(
        "El proyecto tiene como propósito establecer una plataforma única de información gerencial mediante un Data "
        "Warehouse reestructurado y cuatro Data Marts especializados. Sobre esa base confiable, busca explicar las causas "
        "de la ineficiencia comercial, evaluar financieramente diez alternativas tecnológicas ordenadas por plazo de "
        "retorno, optimizar la composición del inventario y entregar un entorno web estático con proyecciones y "
        "prototipos operativos listos para su aprobación ejecutiva."
    )

    add_heading_clean(doc, "Requerimientos de información", level=3)
    doc.add_paragraph(
        "Cada dirección de la empresa exige información específica y desagregada por granularidad temporal (hora, "
        "día, mes, trimestre y semestre) para sustentar sus decisiones diarias y estratégicas:"
    )
    add_bullet(doc, "Gerencia General y Comercial: ", "Demanda visualizar el comportamiento de ventas, costos y márgenes por hora del día, día de semana, mes y semestre, diferenciando ingresos válidos de fugas por artículos inactivos y comparando los formatos Supermarket, Express y Online Warehouse.")
    add_bullet(doc, "Gerencia de Marketing: ", "Requiere conocer el perfil único de cada comprador (sin duplicidades), su recencia, frecuencia y gasto acumulado, el rendimiento real por rango de edad y el uso efectivo de puntos según nivel de lealtad.")
    add_bullet(doc, "Gerencia Financiera y Compras: ", "Necesita vigilar mensualmente el volumen de compras frente al límite de crédito de cada proveedor, los plazos de pago pactados y la rentabilidad por categoría.")
    add_bullet(doc, "Gerencia de Operaciones y Talento Humano: ", "Precisa medir las ventas por pie cuadrado de cada local, los días reales de respaldo del inventario antes del agotamiento y el cumplimiento de cargos y sucursales por colaborador.")

    add_heading_clean(doc, "Definición de indicadores clave (KPIs)", level=3)
    doc.add_paragraph(
        "Para evaluar objetivamente la situación actual y el avance tras implementar las soluciones propuestas, se "
        "definieron ocho indicadores clave de desempeño:"
    )
    add_styled_table(
        doc,
        ["Indicador (KPI)", "Forma de cálculo (lenguaje simple)", "Línea Base 2025", "Meta tras el plan"],
        [
            ["Integridad operativa (%)", "Porcentaje de ventas sin ninguna falla de control sobre el total anual", "3.52%", "> 99.50%"],
            ["Margen bruto porcentual", "Utilidad bruta dividida entre las ventas totales", "74.78%", "77.62%"],
            ["Ventas en artículos inactivos", "Monto facturado en productos marcados como dados de baja", "930.67 M GBP", "0.00 GBP"],
            ["Cobertura de inventario", "Días que cubre el punto de reorden según la venta diaria promedio", "3.84 días", "18.00 días"],
            ["Exposición crediticia", "Compra mensual promedio dividida entre el límite de crédito registrado", "92.12 veces", "< 0.80 veces"],
            ["Brecha de productividad espacial", "Relación entre la tienda con mayor y menor venta por pie cuadrado", "7.25 veces", "< 2.20 veces"],
            ["Diferencia por lealtad", "Variación del gasto anual entre clientes Platino y clientes Bronce", "0.05% (nula)", "> +25.00%"],
            ["Impulso estacional Q4", "Variación de ventas de noviembre y diciembre frente al promedio mensual", "-3.10%", "+18.00%"],
        ],
        col_widths=[1.75, 2.55, 1.2, 1.2],
    )

    # =========================================================================
    # FASE 2. Construcción y organización de los datos (Data Warehousing)
    # =========================================================================
    add_heading_clean(doc, "FASE 2. Construcción y organización de los datos", level=1)
    add_heading_clean(doc, "Data Warehousing", level=2)

    add_heading_clean(doc, "Identificación de fuentes de datos", level=3)
    doc.add_paragraph(
        "Las fuentes de datos provienen del sistema transaccional (OLTP) de Elite Retail UK, conformado por siete "
        "tablas independientes en formato CSV que registran tanto los catálogos maestros como los eventos diarios de "
        "venta. La auditoría inicial detectó ausencia de restricciones cruzadas entre dichas tablas, lo que explica "
        "la presencia de códigos de gerentes huérfanos y registros inconsistentes."
    )
    add_styled_table(
        doc,
        ["Archivo fuente (OLTP)", "Registros", "Función en el negocio", "Incidencias encontradas en origen"],
        [
            ["sales_raw_oltp.csv", "1,000,000", "Registro de cada venta, cantidad, medio de pago y fecha-hora.", "Permite facturar artículos inactivos, personal ajeno a la tienda y fechas inconsistentes."],
            ["customers_master.csv", "100,000", "Datos personales, ubicación, nivel de lealtad y fecha de alta.", "23,967 clientes con correo duplicado y 4,459 altas registradas en 2026."],
            ["products_catalog.csv", "2,000", "Catálogo de artículos, costos, precios, peso y punto de reorden.", "212 productos inactivos siguen vendiéndose y 733 cubren < 3 días de demanda."],
            ["product_categories.csv", "10", "Clasificación en categorías, departamentos y responsables.", "Sin anomalías estructurales; requiere integración con el catálogo."],
            ["store_locations.csv", "20", "Sucursales, formato, región, año de apertura y superficie.", "Los 20 códigos de gerente (101–120) no existen en la tabla de personal."],
            ["staff_records.csv", "500", "Colaboradores, cargo, sucursal asignada y fecha de contratación.", "82,029 ventas anteriores al ingreso laboral y 94.98% en otra sucursal."],
            ["supplier_directory.csv", "100", "Proveedores, país, límite de crédito y plazo de pago.", "Límites desactualizados frente al volumen real de compras mensuales."],
        ],
        col_widths=[1.45, 0.75, 2.2, 2.3],
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "01_uml_oltp_transaccional.png"),
        "Figura 2. Diagrama UML de Clases/Entidades de la base transaccional original (OLTP) con las fallas de integridad.",
    )

    add_heading_clean(doc, "Integración y limpieza de datos", level=3)
    doc.add_paragraph(
        "El proceso de Extracción, Transformación y Carga (ETL), implementado en Python mediante el script "
        "etl_dw_elite_retail.py, integra los siete archivos en una capa intermedia de aterrizaje (Staging), limpia "
        "y estandariza formatos, y ejecuta ocho reglas automáticas de auditoría. Se adoptó el principio de trazabilidad "
        "financiera: no se eliminan transacciones anómalas (pues desaparecerían ingresos reales reportados en 2025), "
        "sino que cada venta recibe banderas explícitas de calidad para separar la operación limpia de las excepciones."
    )
    add_styled_table(
        doc,
        ["Regla de auditoría evaluada en el ETL", "Tabla destino", "Registros", "% tabla", "Impacto monetario (GBP)"],
        [
            ["Empleado registra venta en tienda distinta a la asignada", "dw.fact_ventas", "949,755", "94.98%", "8,187,963,407.31"],
            ["Mes-Proveedor con compras superiores al límite de crédito", "dw.fact_abastecimiento", "1,200", "100.00%", "2,142,308,464.59"],
            ["Compras registradas antes de la fecha de alta del cliente", "dw.fact_ventas", "143,804", "14.38%", "1,238,283,309.33"],
            ["Venta de productos marcados como inactivos", "dw.fact_ventas", "106,026", "10.60%", "930,672,816.45"],
            ["Empleado registra venta antes de su fecha de contrato", "dw.fact_ventas", "82,029", "8.20%", "706,416,127.58"],
            ["Clientes con correo electrónico duplicado en el maestro", "dw.dim_cliente", "23,967", "23.97%", "Estructural (sin impacto directo)"],
            ["Sucursales con código de gerente inexistente", "dw.dim_tienda", "20", "100.00%", "Estructural (gobierno interno)"],
            ["Transacciones 100% limpias (sin ninguna anomalía)", "dw.fact_ventas", "35,247", "3.52%", "303,414,518.52"],
        ],
        col_widths=[2.45, 1.25, 0.75, 0.65, 1.6],
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "02_uml_etl_actividades.png"),
        "Figura 3. Diagrama UML de Actividades con carriles del proceso ETL, validación de calidad y exportación estática.",
    )

    add_heading_clean(doc, "Diseño del modelo de datos", level=3)
    doc.add_paragraph(
        "El esquema inicial proporcionado en el archivo DW_Elite_Retail_Destino.sql.txt presentaba restricciones "
        "importantes: su dimensión de tiempo solo llegaba al nivel de mes (AAAAMM), impedía analizar franjas horarias "
        "o fines de semana, y carecía de tablas para controlar el riesgo crediticio mensual con proveedores y la "
        "calidad de datos. Para resolverlo, el diseño fue reestructurado bajo un Modelo Constelación que combina "
        "dos tablas de hechos de distinta granularidad compartiendo ocho dimensiones conformadas."
    )
    add_paragraph(
        "Adicionalmente, para que cada gerencia consulte únicamente la información pertinente sin recorrer millones de "
        "filas sin filtro, el almacén se organizó en cuatro Data Marts departamentales: Comercial, Marketing y Finanzas "
        "(este último diseñado bajo esquema Copo de Nieve para respetar la jerarquía Producto → Categoría → Departamento "
        "y los plazos de crédito) y Operaciones."
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "03_uml_dw_constelacion.png"),
        "Figura 4. Diagrama UML del Data Warehouse Corporativo bajo Modelo Constelación (2 hechos + 8 dimensiones).",
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "04_uml_datamarts_estrella_copo.png"),
        "Figura 5. Diagrama UML de paquetes de los 4 Data Marts departamentales (modelos Estrella y Copo de Nieve).",
    )

    add_heading_clean(doc, "Construcción del Data Warehouse", level=3)
    doc.add_paragraph(
        "El nuevo diseño quedó formalizado en lenguaje T-SQL (DW_Elite_Retail_Reestructurado.sql) y materializado "
        "en la base analítica DW_Elite_Retail_Reestructurado.db con todas sus tablas indexadas y vistas operativas:"
    )
    add_bullet(doc, "Ocho dimensiones conformadas: ", "dim_tiempo (364 días calendario), dim_hora (24 franjas horarias), dim_cliente (100,000 clientes con rango de edad y banderas), dim_producto (2,000 artículos enriquecidos con su categoría y margen teórico), dim_proveedor (100 proveedores con días de plazo), dim_tienda (20 sucursales con segmento de tamaño y bandera de gerente), dim_empleado (500 colaboradores) y dim_metodo_pago (4 medios).")
    add_bullet(doc, "Tablas de hechos y auditoría: ", "fact_ventas (1,000,000 de líneas con métricas calculadas y 4 banderas de control), fact_abastecimiento_mensual (1,200 registros Mes × Proveedor para vigilar límites de crédito) y etl_audit_log (8 reglas de control).")
    add_bullet(doc, "Cuatro Data Marts listos para explotación: ", "DM1 Comercial (dm_comercial_desempeno_ventas), DM2 Marketing RFM (dm_marketing_perfil_rfm_clientes), DM3 Finanzas y Proveedores (dm_finanzas_riesgo_credito_proveedores) y DM4 Operaciones y Stock (dm_operaciones_productividad_tiendas y dm_operaciones_cobertura_inventario).")

    # =========================================================================
    # FASE 3. Análisis estadístico y modelización
    # =========================================================================
    add_heading_clean(doc, "FASE 3. Análisis estadístico y modelización", level=1)
    add_heading_clean(doc, "Métodos y Programas Estadísticos para Ciencia de Datos IV", level=2)

    add_heading_clean(doc, "Análisis exploratorio de datos", level=3)
    doc.add_paragraph(
        "El análisis exploratorio sobre el millón de registros muestra que los precios minoristas del catálogo oscilan "
        "entre 450.26 y 1,199.68 GBP (mediana de 815.93 GBP), mientras los costos unitarios se ubican entre 5.04 y "
        "399.15 GBP (mediana de 210.77 GBP). A nivel de categorías, el margen bruto porcentual presenta una dispersión "
        "muy estrecha, entre 73.14% en Muebles y 76.58% en Electrodomésticos."
    )
    add_styled_table(
        doc,
        ["Categoría", "Transacciones", "Unidades", "Ventas (M GBP)", "Margen Bruto (M GBP)", "Margen %"],
        [
            [
                c["category_name"],
                f"{c['transacciones']:,}",
                f"{c['unidades']:,}",
                f"{c['ventas']/1e6:,.2f}",
                f"{c['margen']/1e6:,.2f}",
                f"{c['margen_pct']}%",
            ]
            for c in dm_com["por_categoria"]
        ],
        col_widths=[1.45, 1.05, 1.05, 1.05, 1.25, 0.85],
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "07_exploratorio_comercial_tiempo.png"),
        "Figura 6. Desempeño comercial por categoría y comportamiento horario plano durante las 24 horas del día.",
    )

    add_heading_clean(doc, "Identificación de relaciones y patrones", level=3)
    doc.add_paragraph(
        "Al cruzar variables de tiempo, sucursal y clientes emergieron cuatro patrones anómalos para el sector "
        "minorista: primero, todas las horas del día presentan prácticamente el mismo volumen de facturación (~41,500 "
        "ventas/hora incluso durante la madrugada); segundo, las ventas de noviembre (709.9 M GBP) y diciembre (708.0 M GBP) "
        "son inferiores a las de enero (738.3 M GBP); tercero, las 20 sucursales venden alrededor de 431 M GBP anuales "
        "cada una sin importar si miden 2,061 o 14,887 pies cuadrados; y cuarto, los cuatro medios de pago se distribuyen "
        "en proporciones idénticas (~25% cada uno) en todos los niveles de lealtad."
    )

    add_heading_clean(doc, "Aplicación de métodos estadísticos", level=3)
    doc.add_paragraph(
        "Para validar científicamente si las diferencias observadas entre grupos eran reales o producto del azar, se "
        "ejecutaron cinco pruebas estadísticas formales sobre la base completa utilizando Python y la librería SciPy "
        "(con nivel de significancia alfa = 0.05):"
    )
    add_styled_table(
        doc,
        ["Relación evaluada", "Método estadístico", "Estadístico", "Valor p", "Decisión estadística"],
        [
            ["Gasto anual entre niveles Bronce, Plata, Oro y Platino", "ANOVA de un factor", f"F = {est['anova_loyalty_tier']['F']}", f"{est['anova_loyalty_tier']['p_value']}", "No se rechaza igualdad de medias"],
            ["Ventas anuales entre Supermarket, Express y Online", "ANOVA de un factor", f"F = {est['anova_store_type']['F']}", f"{est['anova_store_type']['p_value']}", "No se rechaza igualdad de medias"],
            ["Superficie de la tienda frente a ventas totales", "Correlación de Pearson", f"r = {est['corr_sqft_ventas']['r']}", f"{est['corr_sqft_ventas']['p_value']}", "Sin correlación lineal significativa"],
            ["Superficie de la tienda frente a ventas por pie cuadrado", "Correlación de Pearson", f"r = {est['corr_sqft_productividad']['r']}", "< 0.0001", "Correlación negativa muy fuerte"],
            ["Nivel de lealtad frente a método de pago empleado", "Prueba Chi-cuadrado", f"χ² = {est['chi2_tier_payment']['chi2']}", f"{est['chi2_tier_payment']['p_value']}", "Variables independientes"],
        ],
        col_widths=[1.95, 1.35, 0.9, 0.75, 1.75],
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "08_estadistica_tiendas_y_lealtad.png"),
        "Figura 7. Relación inversa entre tamaño de sucursal y productividad espacial (izq.) y gasto plano entre niveles de lealtad (der.).",
    )

    add_heading_clean(doc, "Interpretación de resultados", level=3)
    doc.add_paragraph(
        "Para la toma de decisiones gerenciales, estas pruebas demuestran hechos contundentes: (1) el programa de "
        "lealtad actual no genera ningún retorno incremental, ya que un cliente Platino gasta exactamente igual que un "
        "cliente Bronce (p = 0.6989) y utiliza puntos con la misma frecuencia (p = 0.7951); (2) los centros Online "
        "Warehouse y los Supermercados no se diferencian operativamente de las tiendas Express (p = 0.8901); y "
        "(3) mantener tiendas de gran tamaño con el mismo surtido estándar destruye la eficiencia del espacio físico "
        "(r = -0.8783), generando una brecha de 7.25 veces entre el local más productivo y el menos productivo."
    )

    add_heading_clean(doc, "Modelización Empresarial I", level=2)
    add_heading_clean(doc, "Definición de variables empresariales", level=3)
    doc.add_paragraph(
        "Con el fin de simular el comportamiento futuro de Elite Retail UK tras corregir sus fallas, el modelo de "
        "proyección se estructuró en tres conjuntos de variables claramente diferenciados:"
    )
    add_bullet(doc, "Variables de entrada (parámetros base 2025): ", "Demanda histórica por hora, día, mes y categoría; costos unitarios y precios vigentes; superficie por tienda y tasa base de anomalías.")
    add_bullet(doc, "Variables de decisión (palancas gerenciales): ", "Porcentaje de bloqueo sobre artículos inactivos (100%) con tasa de sustitución hacia productos activos (75%); días objetivo de cobertura de inventario (de 3.84 a 18 días); incremento de frecuencia en clientes fieles y campañas estacionales de noviembre–diciembre.")
    add_bullet(doc, "Variables de resultado (salidas del modelo): ", "Ingresos anuales proyectados, margen bruto monetario y porcentual, porcentaje de transacciones limpias, exposición crediticia y brecha de productividad espacial.")

    add_heading_clean(doc, "Construcción del modelo", level=3)
    doc.add_paragraph(
        "El modelo empresarial vincula las variables de decisión mediante reglas escalonadas en el tiempo. En el "
        "corto plazo (Horizonte 1), el bloqueo de productos inactivos reduce ligeramente las ventas brutas iniciales "
        "(-2.65%, dado que el 75% de esa demanda se redirige a artículos activos equivalentes), pero eleva de inmediato "
        "el margen porcentual al eliminar errores y reprocesos. En el mediano plazo (Horizonte 2), el saneamiento "
        "de clientes y las campañas segmentadas impulsan las ventas de temporada alta (+15% en noviembre y diciembre). "
        "Finalmente, en el largo plazo (Horizonte 3), la integración del canal electrónico y la mezcla óptima de "
        "inventario concentran el tráfico en horarios de mayor valor y elevan el margen bruto al 77.62%."
    )

    add_heading_clean(doc, "Análisis de escenarios", level=3)
    h_rows = [
        [
            h["nombre"],
            h["plazo"],
            f"{h['ventas_totales']/1e6:,.1f} M",
            f"{h['margen_bruto']/1e6:,.1f} M ({h['margen_pct']}%)",
            f"{h['txns_limpias_pct']}%",
            f"{h['dias_cobertura_stock']} días",
            f"{h['brecha_productividad_ft2']}x",
        ]
        for h in proy["resumen_horizontes"]
    ]
    add_styled_table(
        doc,
        ["Escenario proyectado", "Horizonte", "Ventas anuales", "Margen bruto (%)", "Operaciones limpias", "Cobertura", "Brecha ft²"],
        h_rows,
        col_widths=[1.45, 1.05, 1.0, 1.35, 0.7, 0.6, 0.55],
    )

    # =========================================================================
    # FASE 4. Análisis financiero y de marketing
    # =========================================================================
    add_heading_clean(doc, "FASE 4. Análisis financiero y de marketing", level=1)
    add_heading_clean(doc, "Dirección Financiera", level=2)

    add_heading_clean(doc, "Análisis de indicadores financieros", level=3)
    doc.add_paragraph(
        "El estado de resultados operativo muestra ingresos por 8,621.56 millones de GBP frente a costos directos de "
        "2,174.18 millones de GBP. No obstante, el análisis del Data Mart Financiero (DM3) revela una vulnerabilidad "
        "severa en la gestión de cuentas por pagar: los límites de crédito registrados en el sistema oscilan apenas "
        "entre 5,160 y 49,952 GBP, mientras las compras mensuales promedio por proveedor alcanzan entre 0.83 y 3.04 "
        "millones de GBP. Como consecuencia, los 100 proveedores superan su límite cada mes (con picos de hasta 319.63 "
        "veces en James Group) y 35 de ellos operan bajo pago inmediato (Due on Receipt, sumando 718.04 millones de GBP "
        "anuales sin financiamiento), frente a 33 en Net 30 (717.86 M) y 32 en Net 60 (738.28 M)."
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "10_finanzas_proveedores_y_stock.png"),
        "Figura 8. Principales proveedores con descalce de crédito (izq.) y distribución de días de cobertura de inventario (der.).",
    )

    add_heading_clean(doc, "Evaluación de alternativas de decisión", level=3)
    doc.add_paragraph(
        "Con base en todo el diagnóstico previo, se seleccionaron las 10 propuestas tecnológicas más adecuadas para "
        "resolver simultáneamente los problemas detectados, ordenadas desde las de implementación más rápida e impacto "
        "inmediato hasta los proyectos estructurales de largo plazo:"
    )
    add_styled_table(
        doc,
        ["id", "propuesta", "como", "costo", "tiempo", "cambios"],
        [
            [p["id"], p["propuesta"], p["como"], p["costo"], p["tiempo"], p["cambios"]]
            for p in propuestas
        ],
        col_widths=[0.48, 1.35, 2.35, 0.82, 0.72, 0.98],
    )

    doc.add_paragraph(
        "A continuación se presenta la evidencia gráfica específica que respalda la ejecución e impacto esperado "
        "de cada una de las diez propuestas:"
    )

    prop_imgs = [
        ("P01_bloqueo_inactivos.png", "Propuesta P-01: Bloqueo de productos inactivos y control de reglas en caja (elimina 930.67 M GBP en ventas indebidas)."),
        ("P02_tableros_visibilidad.png", "Propuesta P-02: Tableros ejecutivos de seguimiento diario por área (visibilidad continua de calidad del 3.52% hacia 99.6%)."),
        ("P03_reorden_stock.png", "Propuesta P-03: Reposición automática para inventario crítico (protege los 733 artículos que cubren menos de 3 días de demanda)."),
        ("P04_credito_proveedores.png", "Propuesta P-04: Actualización de límites de crédito y plazos con proveedores (reestructura 718 M en pago inmediato y corrige ratio 92.1x)."),
        ("P05_saneamiento_maestro.png", "Propuesta P-05: Depuración y registro único de clientes y gerentes (lleva a cero los 23,967 correos duplicados, fechas 2026 y 20 gerentes vacantes)."),
        ("P06_permisos_y_turnos.png", "Propuesta P-06: Control de permisos de cobro y asignación de turnos por sucursal (corrige el 94.98% de ventas cruzadas y cobros de bodega)."),
        ("P07_lealtad_y_campanas.png", "Propuesta P-07: Rediseño del programa de lealtad y campañas segmentadas (alineado al gasto real RFM y reactivación de noviembre–diciembre)."),
        ("P08_optimizacion_surtido.png", "Propuesta P-08: Reequilibrio del surtido y precios diferenciados por categoría (+85.49 M GBP/año sin presupuesto adicional)."),
        ("P09_especializacion_formatos.png", "Propuesta P-09: Especialización logística por formato y centralización en almacenes (reduce la brecha espacial de 7.25x entre sucursales)."),
        ("P10_ecommerce_omnicanal.png", "Propuesta P-10: Canal de comercio electrónico omnicanal integrado (convierte los centros digitales en un canal web real y rentable)."),
    ]
    for img_name, cap in prop_imgs:
        add_image_with_caption(doc, os.path.join(PROP_ASSETS, img_name), cap, width_inches=5.9)

    add_heading_clean(doc, "Impacto financiero de las decisiones", level=3)
    doc.add_paragraph(
        "La inversión total requerida para implementar las diez propuestas asciende a 2,685,000 GBP distribuidos en "
        "36 semanas. El paquete inicial de corto plazo (P-01 a P-04) demanda apenas 195,000 GBP y genera beneficios "
        "anualizados estimados en 120.5 millones de GBP por reducción de fugas, estabilización de inventario y alivio "
        "de capital de trabajo. De este modo, las mejoras logradas durante los primeros treinta días autofinancian por "
        "completo las fases de mediano plazo (P-05 a P-08, con 455,000 GBP de costo) y la transformación omnicanal "
        "de largo plazo (P-09 y P-10, con 1,870,000 GBP de costo)."
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "13_planificacion_inversion_vs_beneficio.png"),
        "Figura 19. Comparativa financiera de inversión vs. beneficio por horizonte y evolución acumulada de calidad y margen.",
    )

    add_heading_clean(doc, "Dirección de Marketing", level=2)
    add_heading_clean(doc, "Análisis de clientes y mercado", level=3)
    doc.add_paragraph(
        "El mercado atendido abarca 99,996 compradores activos residentes en el Reino Unido con edades comprendidas "
        "entre 17 y 80 años (mediana de 49 años). Al analizar la cartera por rango etario, los mayores de 60 años "
        "aportan el 33.1% de los ingresos totales (2,854.38 M GBP), seguidos por el grupo de 40 a 59 años (2,723.88 M GBP). "
        "Sin embargo, la presencia de 23,967 correos duplicados impide consolidar el historial individual de consumo y "
        "genera duplicidad de esfuerzos en las comunicaciones comerciales."
    )

    add_heading_clean(doc, "Segmentación", level=3)
    doc.add_paragraph(
        "Ante la ineficacia de las etiquetas tradicionales de fidelización, se ejecutó una segmentación real mediante "
        "metodología RFM (Recencia en días desde la última compra, Frecuencia anual y Valor Monetario total) desde el "
        "Data Mart de Marketing (DM2), dividiendo a la cartera activa en cinco segmentos accionables:"
    )
    rfm_rows = [
        [r["segmento_rfm"], f"{r['clientes']:,}", f"{r['recencia_prom']} días", f"{r['frecuencia_prom']}", f"{r['valor_prom']:,.2f}", f"{r['valor_total']/1e6:,.2f} M"]
        for r in dm_mkt["rfm_segmentos"]
    ]
    add_styled_table(
        doc,
        ["Segmento RFM", "Clientes", "Recencia prom.", "Frecuencia prom.", "Gasto anual prom.", "Ventas totales (GBP)"],
        rfm_rows,
        col_widths=[1.65, 0.9, 1.0, 0.95, 1.15, 1.05],
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "09_marketing_rfm_demografia.png"),
        "Figura 20. Segmentación RFM real de clientes activos (izq.) y distribución de ventas por rango etario (der.).",
    )

    add_heading_clean(doc, "Indicadores de marketing", level=3)
    doc.add_paragraph(
        "Los indicadores comerciales de fidelización confirman la necesidad de rediseño: la recencia promedio es "
        "prácticamente idéntica en los cuatro niveles (entre 35.5 y 36.3 días), la frecuencia anual se estanca en 10.0 "
        "compras por cliente y el ticket promedio permanece invariable alrededor de 8,620 GBP. Además, el uso del "
        "medio de pago con puntos representa cerca del 25% de las ventas tanto en clientes Bronce (62,000 operaciones) "
        "como en clientes Platino (62,199 operaciones), evidenciando ausencia de reglas de acumulación y canje."
    )

    add_heading_clean(doc, "Identificación de oportunidades comerciales", level=3)
    doc.add_paragraph(
        "El cruce RFM revela dos oportunidades inmediatas de crecimiento comercial: en primer lugar, recuperar a los "
        "17,641 clientes del segmento En Riesgo (Alto Valor), quienes promedian un gasto superior a 104,800 GBP/año "
        "pero llevan en promedio 60 días sin comprar, mediante ofertas dirigidas (Propuesta P-07); y en segundo lugar, "
        "capitalizar la temporada de noviembre y diciembre —hoy desaprovechada— mediante campañas digitales "
        "diferenciadas por grupo etario y nivel de lealtad."
    )

    # =========================================================================
    # FASE 5. Optimización y toma de decisiones (Optimización Empresarial I)
    # =========================================================================
    add_heading_clean(doc, "FASE 5. Optimización y toma de decisiones", level=1)
    add_heading_clean(doc, "Optimización Empresarial I", level=2)

    add_heading_clean(doc, "Definición del problema de decisión", level=3)
    doc.add_paragraph(
        "La gerencia enfrenta el desafío de elevar la rentabilidad operativa sin comprometer capital adicional para "
        "inventario ni desabastecer categorías esenciales. Se planteó un problema de decisión de Programación Lineal "
        "para reasignar el presupuesto mensual actual de compras entre las diez categorías de productos, maximizando "
        "el margen bruto mensual total bajo restricciones reales de capital, capacidad logística en peso y demanda."
    )

    add_heading_clean(doc, "Variables y restricciones", level=3)
    add_bullet(doc, "Variables de decisión (x_1 a x_10): ", "Cantidad óptima de unidades mensuales a adquirir y comercializar en cada una de las diez categorías del catálogo.")
    add_bullet(doc, "Función objetivo: ", "Maximizar la suma del margen bruto unitario promedio multiplicado por las unidades mensuales de cada categoría.")
    add_bullet(doc, "Restricción de presupuesto de compras: ", f"El costo mensual total no puede exceder el presupuesto histórico vigente ({opt['presupuesto_mensual']/1e6:,.2f} millones de GBP al mes).")
    add_bullet(doc, "Restricción logística de peso y cotas de demanda: ", "El peso total movilizado no puede superar en más de 2% la capacidad logística actual; además, ninguna categoría puede bajar del 85% de su volumen base (evitando desabastecimiento) ni crecer más del 135% (límite de absorción de mercado).")

    add_heading_clean(doc, "Aplicación del modelo de optimización", level=3)
    doc.add_paragraph(
        "El modelo se resolvió mediante el algoritmo Simplex de alta precisión (HiGHS en SciPy), arrojando una mezcla "
        "óptima que expande en 35% el volumen de las tres categorías de mayor contribución marginal relativa (Electrónica, "
        "Electrodomésticos y Juguetes) y modera un 12.9% a 15% el exceso de categorías más pesadas o de menor aporte:"
    )
    opt_rows = [
        [
            o["category_name"],
            f"{o['unidades_mes_actual']:,.0f}",
            f"{o['unidades_mes_optimo']:,.0f}",
            f"{o['delta_unidades_pct']:+.1f}%",
            f"{o['margen_mes_actual']/1e6:,.2f} M",
            f"{o['margen_mes_optimo']/1e6:,.2f} M",
        ]
        for o in opt["detalle_categorias"]
    ]
    add_styled_table(
        doc,
        ["Categoría", "Unidades/mes actual", "Unidades/mes óptimo", "Ajuste %", "Margen mes actual", "Margen mes óptimo"],
        opt_rows,
        col_widths=[1.3, 1.15, 1.15, 0.85, 1.1, 1.15],
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "11_optimizacion_y_proyecciones_horizontes.png"),
        "Figura 21. Resultados del modelo de optimización lineal por categoría (izq.) y proyecciones mensuales de ventas (der.).",
    )

    add_heading_clean(doc, "Selección de la mejor alternativa", level=3)
    doc.add_paragraph(
        f"La alternativa óptima seleccionada eleva el margen bruto mensual desde {opt['margen_mensual_actual']/1e6:,.2f} "
        f"millones de GBP hasta {opt['margen_mensual_optimo']/1e6:,.2f} millones de GBP (+{opt['mejora_margen_pct']}%), "
        f"lo que representa una ganancia incremental de 85.49 millones de GBP al año con exactamente el mismo presupuesto "
        f"de compras. Para su ejecución coordinada junto con las diez propuestas tecnológicas, se definió un cronograma "
        f"de 36 semanas (9 meses) representado en el siguiente Diagrama de Gantt:"
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "12_planificacion_gantt_detallado.png"),
        "Figura 22. Planificación temporal (Diagrama de Gantt) de las 10 propuestas tecnológicas en un horizonte de 36 semanas.",
    )

    # =========================================================================
    # FASE 6. Integración y solución de Business Intelligence (Todas las materias)
    # =========================================================================
    add_heading_clean(doc, "FASE 6. Integración y solución de Business Intelligence", level=1)
    add_heading_clean(doc, "Todas las materias", level=2)

    add_heading_clean(doc, "Integración de datos, análisis y modelos", level=3)
    doc.add_paragraph(
        "Todos los componentes desarrollados convergen en una arquitectura de Business Intelligence ligera y de alto "
        "impacto visual: los scripts de procesamiento en Python consolidan el Data Warehouse y exportan los resultados "
        "hacia archivos JSON estáticos consumidos directamente por una aplicación web desarrollada en React, TypeScript "
        "y Vite. Esta decisión técnica elimina la dependencia de servidores de bases de datos complejos para la "
        "visualización ejecutiva y garantiza tiempos de respuesta inmediatos ante cualquier filtro."
    )
    add_image_with_caption(
        doc,
        os.path.join(ASSETS, "05_uml_arquitectura_sistema.png"),
        "Figura 23. Diagrama UML de Componentes de la arquitectura tecnológica estática y los cuatro prototipos gerenciales.",
    )

    add_heading_clean(doc, "Visualización de KPIs", level=3)
    doc.add_paragraph(
        "La suite web ofrece al equipo directivo tres módulos de consulta visual e interactiva: (1) un Resumen Ejecutivo "
        "con semáforos de auditoría y el diagrama Gantt interactivo de las soluciones; (2) un Explorador de los cuatro "
        "Data Marts con cambio dinámico de granularidad temporal (por hora, día de la semana, día calendario, mes y "
        "semestre); y (3) un Simulador de Proyecciones por Fases que contrasta la Línea Base 2025 frente a los escenarios "
        "de corto, mediano y largo plazo."
    )

    add_heading_clean(doc, "Presentación de resultados", level=3)
    doc.add_paragraph(
        "Con el fin de demostrar en forma tangible el funcionamiento de las propuestas ante el Directorio, la misma "
        "plataforma web incorpora cuatro prototipos interactivos conectados a registros reales de Elite Retail UK:"
    )
    add_bullet(doc, "Prototipo 1 — Módulo de Caja con Validación Preventiva (P-01 y P-06): ", "Permite probar transacciones reales y comprueba cómo el sistema bloquea automáticamente productos inactivos, clientes con fecha de alta inválida, pagos con puntos en nivel Bronce y cobros por empleados ajenos a la sucursal.")
    add_bullet(doc, "Prototipo 2 — Consola de Alertas de Crédito y Reorden Dinámico (P-03 y P-04): ", "Muestra el exceso real de crédito por proveedor, calcula el nuevo límite sugerido y recalcula en vivo los puntos de reorden según los días objetivo de respaldo.")
    add_bullet(doc, "Prototipo 3 — Portal de Ventas en Línea e Incentivos por Lealtad (P-07 y P-10): ", "Simula la tienda digital conectada a los centros de despacho, oculta automáticamente productos dados de baja, reconoce el segmento RFM del cliente y aplica descuentos escalonados.")
    add_bullet(doc, "Prototipo 4 — Asignador de Personal y Surtido por Sucursal (P-06 y P-09): ", "Diagnostica cada una de las 20 tiendas y propone la dotación óptima de cajeros y auxiliares logísticos junto con la estrategia de catálogo según formato.")

    add_heading_clean(doc, "Recomendaciones para la toma de decisiones", level=3)
    add_bullet(
        doc,
        "1. Aprobación inmediata del paquete de Corto Plazo (Semanas 1 a 4 — Propuestas P-01 a P-04): ",
        "Autorizar la inversión inicial de 195,000 GBP para detener la fuga de 930.67 millones en artículos inactivos, "
        "habilitar los tableros gerenciales, proteger los 733 artículos con inventario crítico y renegociar los plazos "
        "con proveedores. Su retorno comienza durante el primer mes.",
    )
    add_bullet(
        doc,
        "2. Ejecución de ordenamiento interno y comercial (Meses 2 a 5 — Propuestas P-05 a P-08): ",
        "Utilizar los ahorros iniciales para depurar la base de clientes y gerentes, ordenar los permisos y turnos por "
        "sucursal, lanzar el programa de fidelización segmentado por RFM y aplicar la mezcla óptima de inventario.",
    )
    add_bullet(
        doc,
        "3. Despliegue de la estrategia omnicanal (Meses 4 a 9 — Propuestas P-09 y P-10): ",
        "Especializar los formatos de tienda física, centralizar artículos pesados en los centros de despacho y lanzar "
        "la tienda virtual integrada en tiempo real para consolidar un margen bruto del 77.62% y una calidad de datos superior al 99.5%.",
    )

    doc.save(OUT_DOCX)
    print("Documento Word reevaluado y generado con éxito:", OUT_DOCX)


if __name__ == "__main__":
    build_document()
