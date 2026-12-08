# Contexto Integral del Proyecto — Elite Retail UK (BI, Data Warehouse, Documentación y Suite Web)

Este documento consolida la memoria técnica y conceptual completa del proyecto desarrollado sobre la carpeta de trabajo `c:\Users\Ale\Documents\soporte\2-2026\examen final`, sirviendo tanto de referencia para gerencia/evaluadores como de guía técnica para continuar el desarrollo y mantenimiento de todos sus componentes.

---

## 1. Propósito Conceptual: Qué se busca lograr con el proyecto

El proyecto responde al enfoque **Solución de Inteligencia de Negocios para la Toma de Decisiones** definido en la guía [Proyecto Integrador.docx](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/Proyecto%20Integrador.docx), integrando siete áreas académicas y gerenciales (*Proyecto Integrador I*, *Data Warehousing*, *Métodos y Programas Estadísticos para Ciencia de Datos IV*, *Modelización Empresarial I*, *Dirección Financiera*, *Dirección de Marketing* y *Optimización Empresarial I*).

### 1.1 El caso de estudio: Elite Retail UK
A partir de la evaluación de dos datasets propuestos en Kaggle (`olistbr/brazilian-ecommerce` y `noahtaylson/elite-retail-transaction-dataset-uk`), se comprobó que el segundo corresponde exactamente al sistema transaccional (OLTP) de la empresa **Elite Retail UK** para el modelo destino [DW_Elite_Retail_Destino.sql.txt](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/DW_Elite_Retail_Destino.sql.txt).

* **Giro del negocio:** Cadena minorista del Reino Unido con **100,000 clientes** (`United Kingdom`), **20 sucursales** en 5 regiones (`Central`, `West`, `North`, `South`, `East`) bajo 3 formatos (`Supermarket`: 8, `Express`: 7, `Online Warehouse`: 5), **500 empleados** en 4 roles (`Inventory Clerk`, `Cashier`, `Floor Manager`, `Store Manager`), **2,000 SKUs** en **10 categorías** y **100 proveedores** internacionales.
* **Línea base operativa (Año 2025, 1 de enero al 30 de diciembre):**
  * Transacciones: **1,000,000** (`10,508,971` unidades vendidas; `99,996` clientes activos).
  * Ventas brutas: **8,621,562,381.26** (ticket promedio: `8,621.56`; unidades por ticket: `10.51`).
  * Costo total de ventas: **2,174,175,652.59**.
  * Margen bruto global: **6,447,386,728.67** (**74.78%**).

### 1.2 Diagnóstico de fondo y lista priorizada de problemas
La auditoría automatizada del millón de transacciones reveló que **únicamente 35,247 transacciones (3.52%) están 100% libres de anomalías**. El 96.48% restante presenta problemas de control operativo, financiero o de integridad de datos. Se agruparon en orden de prioridad según el beneficio directo e inmediato al resolverlos:

| Prioridad | Problema identificado | Evidencia cuantitativa observada | Beneficio directo esperado |
| :---: | :--- | :--- | :--- |
| **1** | **Venta de productos inactivos sin bloqueo** | 212 SKUs (`is_active = 0`) generaron **106,026 ventas (10.60%)** por **930.67 M**. | Eliminación inmediata de errores de caja, quiebres de catálogo y costos ocultos. |
| **2** | **Descalce crítico de crédito y pagos con proveedores** | **1,200 de 1,200 (100%)** meses-proveedor exceden `credit_limit` (exceso anual acumulado: **2,142.31 M**, p. ej. 319.63x en el proveedor #7); 35 proveedores cobran `Due on Receipt` (718.04 M/año). | Protección del suministro y mejora de flujo de caja mediante negociación a `Net 30`/`Net 60`. |
| **3** | **Puntos de reorden obsoletos (`reorder_level`)** | **733 de 2,000 SKUs (36.65%)** cubren **< 3 días** de demanda promedio (media global: **3.84 días**; mínimo 0.62 días). | Reducción rápida de quiebres de inventario en productos de alta rotación. |
| **4** | **Programa de lealtad y pago con `Points` sin diferenciación** | ANOVA `F = 0.4761, p = 0.6989` (gasto anual idéntico ~86.1k–86.4k en `Bronze`, `Silver`, `Gold`, `Platinum`) y $\chi^2 = 5.4324, p = 0.7951$ (`Bronze` pagó 62,000 veces con `Points`). | Incremento de recompra y ticket promedio al premiar realmente la fidelidad. |
| **5** | **Subutilización espacial y ausencia de estacionalidad** | ANOVA por formato `F = 0.1173, p = 0.8901` (~431 M/tienda sin importar formato); correlación `square_footage` vs `ventas_por_pie2` de `r = -0.8783` (brecha de **7.25x**: 209,594 vs 28,925/ft²); noviembre y diciembre venden menos que enero o mayo; ventas planas las 24h. | Aumento de rentabilidad por $\text{pie}^2$ y captura de picos reales en Q4 y horarios comerciales. |
| **6** | **Duplicidad y fechas inválidas en clientes** | **23,967 clientes (23.97%)** tienen email duplicado; **143,804 ventas (14.38%)** por **1,238.28 M** ocurrieron antes de `registration_date` (4,459 altas registradas en 2026). | Visión única real del cliente (RFM sin sesgos) y campañas CRM efectivas. |
| **7** | **Descontrol de personal, roles y turnos por sucursal** | **949,755 ventas (94.98%)** por **8,187.96 M** tienen `staff_id` asignado a otra tienda; **82,029 ventas (8.20%)** por **706.42 M** son previas al `hire_date`; `Inventory Clerk` cobra más ventas que `Cashier`. | Control de caja, auditoría de productividad y asignación de turnos acorde a tráfico real. |
| **8** | **Gerentes de tienda huérfanos en el OLTP** | **20 de 20 tiendas (100%)** referencian `manager_id` (`101–120`) inexistente en `staff_records` (`201–700`). | Responsabilidad y rendición de cuentas clara por sucursal. |

### 1.3 Qué buscan lograr la hoja de ruta y los prototipos
Se plantearon **9 soluciones tecnológicas (`SOL-01` a `SOL-09`)** ordenadas desde implementación inmediata (*Horizonte 1*, semanas 1–4) hasta transformación estructural (*Horizonte 3*, hasta semana 36 / 9 meses), atacando múltiples problemas simultáneamente:
* **Horizonte 1 — Resultados Inmediatos (Semanas 1–4, inversión est. 160k → beneficio est. +84.5 M/año):**
  * `SOL-01`: Reglas de bloqueo POS y validación de catálogo.
  * `SOL-02`: Dashboards interactivos BI sobre los 4 Data Marts.
  * `SOL-03`: Módulo de alertas de crédito y reorden dinámico.
* **Horizonte 2 — Corto / Mediano Plazo (Semanas 5–16, inversión est. 460k → beneficio est. +380 M/año):**
  * `SOL-04`: Saneamiento maestro (MDM ligero) e identidad única.
  * `SOL-05`: Control RBAC y asignación automática de personal por sucursal.
  * `SOL-06`: Campañas CRM automatizadas e incentivos web basados en RFM.
* **Horizonte 3 — Largo Plazo (Semanas 15–36, inversión est. 1.95 M → beneficio est. +1,230 M/año):**
  * `SOL-07`: Centralización logística y surtido diferenciado por formato (aplicando Programación Lineal).
  * `SOL-08`: Página web E-Commerce omnicanal y billetera digital conectada a los `Online Warehouse`.
  * `SOL-09`: Unificación ERP + POS + OMS en tiempo real (elevando transacciones limpias de 3.52% a >99.5%).

La aplicación web tiene como meta **poner en manos de la Alta Gerencia** un entorno visual comprensible sin requerir infraestructura compleja: ver los Data Marts actuales en cualquier granularidad temporal (`hora`, `día`, `mes`, `semestre`), comparar la evolución proyectada tras aplicar cada horizonte, e **interactuar con 4 prototipos funcionales** alimentados con datos reales de Elite Retail UK.

---

## 2. Arquitectura de Datos, ETL y Modelos Implementados

### 2.1 Reestructuración del Data Warehouse
El script original [DW_Elite_Retail_Destino.sql.txt](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/DW_Elite_Retail_Destino.sql.txt) solo contemplaba 1 tabla de hechos (`fact_ventas`) a granularidad mensual (`AAAAMM`), sin trazabilidad de calidad ni análisis de abastecimiento/crédito. Se reestructuró en [DW_Elite_Retail_Reestructurado.sql](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/DW_Elite_Retail_Reestructurado.sql) (T-SQL por esquemas `stg`, `dw`, `dm_comercial`, `dm_marketing`, `dm_finanzas`, `dm_operaciones`) y se materializó en SQLite mediante [etl_dw_elite_retail.py](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/etl_dw_elite_retail.py) generando [DW_Elite_Retail_Reestructurado.db](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/DW_Elite_Retail_Reestructurado.db) (~164 MB):

* **8 Dimensiones Conformadas:**
  1. `dim_tiempo` (364 registros): granularidad diaria (`AAAAMMDD`) con año, semestre, trimestre, mes, día de semana y `es_fin_de_semana`.
  2. `dim_hora` (24 registros): `hora_key` (`0–23`), `franja_horaria` y `es_horario_comercial` (`08:00–21:00`).
  3. `dim_cliente` (100,000 registros): incluye `edad_2025`, `rango_etario`, `es_email_duplicado` y `flag_registro_futuro`.
  4. `dim_producto` (2,000 registros): desnormaliza `products_catalog` + `product_categories`, añade `margen_catalogo_pct` y conserva `is_active` y `reorder_level`.
  5. `dim_proveedor` (100 registros): añade `dias_credito_plazo` (`Due on Receipt`=0, `Net 30`=30, `Net 60`=60).
  6. `dim_tienda` (20 registros): añade `antiguedad_anios`, `tamano_segmento` y `flag_manager_huerfano`.
  7. `dim_empleado` (500 registros): almacena `assigned_store_id`, `job_title`, `hire_date` e `is_full_time`.
  8. `dim_metodo_pago` (4 registros): `Cash`, `Credit Card`, `Digital Wallet`, `Points` con bandera `es_digital`.
* **3 Tablas de Hechos y Auditoría (Esquema Constelación):**
  1. `fact_ventas` (1,000,000 filas): grano por `txn_id`, con `sales_amount`, `cost_amount`, `gross_margin` y las 4 banderas (`flag_producto_inactivo`, `flag_venta_pre_registro`, `flag_empleado_otra_tienda`, `flag_venta_pre_contrato`) + `es_transaccion_limpia`.
  2. `fact_abastecimiento_mensual` (1,200 filas): grano `anio_mes × proveedor_key` con `costo_compras_mes`, `credit_limit_snapshot` y `ratio_costo_sobre_credito`.
  3. `etl_audit_log` (8 filas): resumen de auditoría de reglas de calidad, porcentajes e impacto monetario.

### 2.2 Los 4 Data Marts construidos
1. **DM1 Comercial y Ventas (`dm_comercial_desempeno_ventas`, Modelo Estrella):** Ventas, costos, margen % y fuga por inactivos según tienda, formato, región, categoría y tiempo.
2. **DM2 Marketing y Clientes (`dm_marketing_perfil_rfm_clientes`, Modelo Estrella):** Perfil RFM por cliente (Recencia en días al `2025-12-30`, Frecuencia, Valor Monetario, ticket promedio y pagos con `Points`).
3. **DM3 Finanzas y Proveedores (`dm_finanzas_riesgo_credito_proveedores`, Modelo Copo de Nieve):** Exposición crediticia mensual/anual por proveedor y jerarquía producto → categoría → departamento.
4. **DM4 Operaciones, Stock y RR.HH. (`dm_operaciones_productividad_tiendas` y `dm_operaciones_cobertura_inventario`, Modelo Estrella):** Productividad por $\text{pie}^2$, transacciones fuera de tienda/pre-contrato y días de cobertura de `reorder_level`.

### 2.3 Modelos cuantitativos ejecutados (`analisis_y_exportacion.py`)
El script [analisis_y_exportacion.py](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/analisis_y_exportacion.py) lee `DW_Elite_Retail_Reestructurado.db` y ejecuta:
* **Pruebas estadísticas (`scipy.stats`):** ANOVA de lealtad (`F=0.4761, p=0.6989`), ANOVA de formatos (`F=0.1173, p=0.8901`), Pearson superficie vs ventas (`r=-0.1927, p=0.4157`), Pearson superficie vs ventas/$\text{ft}^2$ (`r=-0.8783, p=0.0`) y Chi-cuadrado tier vs método de pago (`chi2=5.4324, p=0.7951`).
* **Segmentación RFM por quintiles** sobre los `99,996` clientes activos:
  * `Campeones` (17,052 clientes; valor prom. 121,412.10)
  * `Clientes Leales` (20,604 clientes; valor prom. 99,465.37)
  * `En Riesgo (Alto Valor)` (17,641 clientes; recencia prom. 60.05d; valor prom. 104,804.47)
  * `Dormidos / Bajo Compromiso` (30,596 clientes; valor prom. 58,482.74)
  * `Prometedores Recientes` (14,103 clientes; recencia prom. 8.22d; valor prom. 61,239.81)
* **Programación Lineal (`scipy.optimize.linprog` con `highs`):** Maximiza margen bruto mensual manteniendo el presupuesto de compras (`181.18 M/mes`), capacidad de peso (`+2%` máx.) y cotas `[85%, 135%]` por categoría. Eleva el margen mensual de **537.28 M** a **544.41 M** (**+1.33%**, equivalente a **+85.49 M anuales adicionales** expandiendo `Electronics`, `Home Appliances` y `Toys` en +35%).

---

## 3. Parte Técnica de la Implementación Web (`web/`)

### 3.1 Decisiones de arquitectura y stack tecnológico
* **Frontend puro estático (SPA):** Se eligió **React 19 + TypeScript 5.7 + Vite 6** sin backend ni gestor de BD en ejecución. Toda la inteligencia de negocio proviene de **7 archivos JSON estáticos pre-agregados** en `web/public/data/`, lo que permite desplegar o presentar localmente sin latencia de consultas ni dependencias de SQL Server en vivo.
* **Dependencias (`web/package.json`):**
  * `react` (`^19.0.0`) y `react-dom` (`^19.0.0`)
  * `recharts` (`^2.15.0`) para gráficos interactivos (`BarChart`, `LineChart`, `ScatterChart`, `ResponsiveContainer`)
  * `lucide-react` (`^0.469.0`) para iconografía ejecutiva
  * `typescript` (`~5.7.2`) y `vite` (`^6.0.5`)

### 3.2 Contrato de datos estáticos (`web/public/data/`)
Exportados automáticamente por `analisis_y_exportacion.py`:
1. [`resumen_ejecutivo.json`](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/public/data/resumen_ejecutivo.json): KPIs globales, 8 reglas de `audit`, resultados estadísticos y las 9 soluciones del Gantt (`soluciones_gantt`).
2. [`dm_comercial.json`](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/public/data/dm_comercial.json): Series reales en 5 granularidades (`por_hora`, `por_dia`, `por_dia_semana`, `por_mes`, `por_semestre`), `por_categoria` y `por_region_formato`.
3. [`dm_marketing.json`](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/public/data/dm_marketing.json): `rfm_segmentos`, `loyalty_tiers`, `payment_vs_tier` y `rango_etario`.
4. [`dm_finanzas.json`](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/public/data/dm_finanzas.json): Rentabilidad por categoría, exposición crediticia de los 100 `proveedores` y resultados de `optimizacion` lineal.
5. [`dm_operaciones.json`](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/public/data/dm_operaciones.json): Las 20 `tiendas` con ventas/$\text{ft}^2$, `cobertura_resumen`, `top_skus_criticos` y `rrhh_roles`.
6. [`proyecciones_fases.json`](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/public/data/proyecciones_fases.json): `resumen_horizontes` (`actual`, `h1`, `h2`, `h3`) y series comparativas en granularidad `mensual`, `semestral`, `horaria` y `diaria`.
7. [`muestra_prototipos.json`](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/public/data/muestra_prototipos.json): Subconjunto real de productos activos/inactivos, clientes con sus banderas/RFM, las 20 tiendas, empleados y top proveedores para operar los 4 prototipos.

### 3.3 Estructura de componentes y funcionalidades (`web/src/`)
* **[types.ts](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/src/types.ts):** Interfaces estrictas en TypeScript para los 7 JSONs.
* **[App.tsx](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/src/App.tsx):** Orquesta la carga paralela vía `fetch('/data/*.json')` y la navegación principal accesible (`aria-current="page"`) entre 5 módulos:
  1. **[ExecutiveSummary.tsx](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/src/components/ExecutiveSummary.tsx):** 4 tarjetas KPI, gráfico horizontal de auditoría ETL, resumen de evidencia estadística, tabla responsiva de auditoría y diagrama Gantt interactivo de 36 semanas con inversión, beneficio anual y Payback.
  2. **[DataMartsExplorer.tsx](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/src/components/DataMartsExplorer.tsx):** Sub-pestañas ARIA (`role="tablist"`) para los 4 Data Marts. DM1 incluye selector dinámico de granularidad (*Por Hora 24h*, *Día Semana*, *Diario 364d*, *Mensual*, *Semestral*); DM2 muestra RFM horizontal y tabla de lealtad; DM3 muestra barras divergentes de optimización lineal y Top 15 proveedores; DM4 muestra dispersión $\text{ft}^2$ vs ventas/$\text{ft}^2$ y auditoría de roles.
  3. **[ProjectionsView.tsx](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/src/components/ProjectionsView.tsx):** Selector de horizonte (`H1`, `H2`, `H3`) y selector de granularidad (`Por Hora`, `Diaria`, `Mensual`, `Semestral`), comparando en vivo Línea Base 2025 vs. escenario proyectado.
  4. **[PrototypesHub.tsx](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/src/components/PrototypesHub.tsx):** 4 prototipos funcionales interactivos:
     * *P1 — Simulador POS con Validación (`SOL-01/05`):* Evalúa en vivo si el SKU está inactivo, si el cliente tiene registro futuro o email duplicado, si `Bronze` intenta pagar con `Points`, y si el empleado pertenece a otra tienda o tiene rol `Inventory Clerk`.
     * *P2 — Consola de Crédito y Reorden Dinámico (`SOL-03`):* Recalcula límite sugerido (+25% holgura) y punto de reorden dinámico ajustable de 5 a 25 días de cobertura.
     * *P3 — Portal E-Commerce & Incentivos Web (`SOL-06/08`):* Simula sesión como cliente real según tier y RFM, oculta SKUs inactivos, aplica descuentos escalonados (`0%–15%`) y calcula carrito sobre `Online Warehouse`.
     * *P4 — Asignador Automático por Sucursal (`SOL-05/07`):* Diagnostica cada tienda y propone dotación óptima de cajeros/pickers y estrategia de surtido/centralización por formato.
  5. **[ArchitectureView.tsx](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/src/components/ArchitectureView.tsx):** Renderiza los 5 diagramas desde `web/public/diagrams/`.
* **[styles.css](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/web/src/styles.css):** Diseño gerencial claro con contraste $\ge$ 4.5:1, etiquetas con icono + texto (sin depender solo del color), tablas responsivas con `@container (width < 580px)`, controles `min-height: 44px` y focos visibles.

### 3.4 Cómo regenerar datos y ejecutar la web
* **Entorno Python (`.venv`):** Dependencias registradas en [requirements.txt](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/requirements.txt) (`kagglehub`, `pandas`, `scipy`, `matplotlib`, `seaborn`, `python-docx`, `pillow`).
  * Re-ejecutar ETL: `.\.venv\Scripts\python .\etl_dw_elite_retail.py`
  * Re-calcular modelos y JSONs web: `.\.venv\Scripts\python .\analisis_y_exportacion.py`
* **Aplicación Web (`web/`):**
  * Compilación verificada (`tsc -b && vite build` sin errores generando `web/dist/`).
  * Vista desarrollo: `cd web; npm run dev`
  * Vista previa estática: `cd web; npm run preview` (puerto `4173`).

---

## 4. Inventario de Archivos del Proyecto

* **Fuentes y diseño base:** `data/*.csv` (7 archivos originales de Kaggle), [Proyecto Integrador.docx](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/Proyecto%20Integrador.docx), [DW_Elite_Retail_Destino.sql.txt](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/DW_Elite_Retail_Destino.sql.txt).
* **Data Warehouse y Pipeline:** [DW_Elite_Retail_Reestructurado.sql](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/DW_Elite_Retail_Reestructurado.sql), [DW_Elite_Retail_Reestructurado.db](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/DW_Elite_Retail_Reestructurado.db), [etl_dw_elite_retail.py](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/etl_dw_elite_retail.py), [analisis_y_exportacion.py](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/analisis_y_exportacion.py), [analisis_resultados.json](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/analisis_resultados.json).
* **Documentación y gráficos actuales:** [generar_graficos_uml_y_planificacion.py](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/generar_graficos_uml_y_planificacion.py), [generar_documento_word.py](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/generar_documento_word.py), `assets_doc/*.png` (13 imágenes), [Proyecto_Integrador_Elite_Retail_UK.docx](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/Proyecto_Integrador_Elite_Retail_UK.docx), [Proyecto_Integrador_Elite_Retail_UK_Completo.docx](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/Proyecto_Integrador_Elite_Retail_UK_Completo.docx).
* **Aplicación Web:** `web/` (`index.html`, `package.json`, `tsconfig.json`, `vite.config.ts`, `src/*`, `public/data/*`, `public/diagrams/*`).

---

## 5. Estado Actual y Próximos Pendientes Solicitados

El último requerimiento de ajuste sobre el documento quedó en curso tras un reinicio del servidor y marca exactamente las mejoras pendientes por completar:

1. **Diagramas UML reales vía XMI + Sparx Systems Enterprise Architect:**
   * Se verificó que **Sparx Systems EA Trial** está instalado en `C:\Program Files (x86)\Sparx Systems\EA Trial\EA.exe` y que su interfaz de automatización COM (`EA.App` / `EA.Repository` vía PowerShell x86 en `SysWOW64`) responde en el equipo.
   * **Pendiente:** Generar cada diagrama en formato estándar **XMI**, importarlo/renderizarlo en Enterprise Architect para extraer la imagen oficial de cada diagrama UML por separado (OLTP, ETL/Actividades, Data Warehouse Constelación, los 4 Data Marts en Estrella/Copo de Nieve y Componentes del sistema) y reemplazar con esas imágenes reales tanto el documento Word como `web/public/diagrams/`.
2. **Reevaluación conceptual y redacción formal del documento Word:**
   * **Pendiente:** Auditar punto por punto cada una de las 6 fases y subtemas de [Proyecto Integrador.docx](file:///c:/Users/Ale/Documents/soporte/2-2026/examen%20final/Proyecto%20Integrador.docx) para garantizar profundidad conceptual real en cada apartado (sin unir ni resumir en exceso subpuntos obligatorios), redactado en **español formal ejecutivo** (sin expresiones coloquiales ni errores de divisa, usando de forma consistente libras esterlinas GBP / unidades monetarias) y ampliando los gráficos de planificación temporal y financiera.
