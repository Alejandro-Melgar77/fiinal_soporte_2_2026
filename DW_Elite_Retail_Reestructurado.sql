/* ============================================================================
   ELITE RETAIL UK - DATA WAREHOUSE REESTRUCTURADO Y DATA MARTS
   Motor objetivo: SQL Server (T-SQL / SSMS / SSIS)
   Arquitectura:
     - stg           : Área de Staging (aterrizaje crudo desde CSV / OLTP)
     - dw            : Data Warehouse Corporativo (Esquema Constelación)
     - dm_comercial  : Data Mart Comercial y Ventas
     - dm_marketing  : Data Mart de Marketing, Clientes y Lealtad (RFM)
     - dm_finanzas   : Data Mart Financiero, Márgenes y Proveedores
     - dm_operaciones: Data Mart de Operaciones, Tiendas, Inventario y RR.HH.
   ============================================================================ */

USE master;
GO
IF DB_ID(N'DW_Elite_Retail_Reestructurado') IS NULL
    CREATE DATABASE DW_Elite_Retail_Reestructurado;
GO
USE DW_Elite_Retail_Reestructurado;
GO

/* 1. CREACIÓN DE ESQUEMAS */
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = N'stg') EXEC(N'CREATE SCHEMA stg');
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = N'dw') EXEC(N'CREATE SCHEMA dw');
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = N'dm_comercial') EXEC(N'CREATE SCHEMA dm_comercial');
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = N'dm_marketing') EXEC(N'CREATE SCHEMA dm_marketing');
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = N'dm_finanzas') EXEC(N'CREATE SCHEMA dm_finanzas');
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = N'dm_operaciones') EXEC(N'CREATE SCHEMA dm_operaciones');
GO

/* ============================================================================
   2. CAPA STAGING (stg) - Aterrizaje desde fuentes OLTP/CSV
   ============================================================================ */
IF OBJECT_ID(N'stg.customers_master', N'U') IS NULL
CREATE TABLE stg.customers_master (
    customer_id INT NOT NULL,
    first_name NVARCHAR(100),
    last_name NVARCHAR(100),
    email NVARCHAR(255),
    phone NVARCHAR(50),
    date_of_birth DATE,
    gender NVARCHAR(30),
    street_address NVARCHAR(300),
    city NVARCHAR(120),
    postcode NVARCHAR(30),
    country NVARCHAR(120),
    loyalty_tier NVARCHAR(80),
    registration_date DATE
);

IF OBJECT_ID(N'stg.product_categories', N'U') IS NULL
CREATE TABLE stg.product_categories (
    category_id INT NOT NULL,
    category_name NVARCHAR(150),
    department NVARCHAR(150),
    manager_name NVARCHAR(200)
);

IF OBJECT_ID(N'stg.products_catalog', N'U') IS NULL
CREATE TABLE stg.products_catalog (
    product_id INT NOT NULL,
    product_name NVARCHAR(250),
    sku_code NVARCHAR(100),
    category_id INT,
    supplier_id INT,
    unit_cost DECIMAL(19,4),
    retail_price DECIMAL(19,4),
    weight_kg DECIMAL(18,4),
    is_active BIT,
    reorder_level INT,
    brand NVARCHAR(120),
    color NVARCHAR(80),
    material NVARCHAR(120)
);

IF OBJECT_ID(N'stg.store_locations', N'U') IS NULL
CREATE TABLE stg.store_locations (
    store_id INT NOT NULL,
    store_name NVARCHAR(200),
    store_type NVARCHAR(100),
    region NVARCHAR(150),
    manager_id INT,
    opening_year SMALLINT,
    square_footage DECIMAL(18,2)
);

IF OBJECT_ID(N'stg.staff_records', N'U') IS NULL
CREATE TABLE stg.staff_records (
    staff_id INT NOT NULL,
    staff_name NVARCHAR(200),
    job_title NVARCHAR(150),
    store_id INT,
    hire_date DATE,
    is_full_time BIT
);

IF OBJECT_ID(N'stg.supplier_directory', N'U') IS NULL
CREATE TABLE stg.supplier_directory (
    supplier_id INT NOT NULL,
    company_name NVARCHAR(250),
    contact_person NVARCHAR(200),
    contact_email NVARCHAR(255),
    phone_number NVARCHAR(50),
    address NVARCHAR(300),
    city NVARCHAR(120),
    country NVARCHAR(120),
    credit_limit DECIMAL(19,2),
    payment_terms NVARCHAR(150)
);

IF OBJECT_ID(N'stg.sales_raw_oltp', N'U') IS NULL
CREATE TABLE stg.sales_raw_oltp (
    txn_id BIGINT NOT NULL,
    customer_id INT NOT NULL,
    product_id INT NOT NULL,
    store_id INT NOT NULL,
    staff_id INT NOT NULL,
    quantity INT NOT NULL,
    payment_method NVARCHAR(100),
    event_time DATETIME2(6) NOT NULL
);
GO

/* ============================================================================
   3. CAPA DATA WAREHOUSE CORPORATIVO (dw) - Dimensiones Conformadas
   ============================================================================ */

-- Mejora clave: dim_tiempo pasa de granularidad mensual (AAAAMM) a DIARIA (AAAAMMDD)
IF OBJECT_ID(N'dw.dim_tiempo', N'U') IS NULL
CREATE TABLE dw.dim_tiempo (
    tiempo_key INT NOT NULL PRIMARY KEY, -- AAAAMMDD
    fecha DATE NOT NULL UNIQUE,
    anio SMALLINT NOT NULL,
    semestre TINYINT NOT NULL CHECK (semestre IN (1,2)),
    trimestre TINYINT NOT NULL CHECK (trimestre BETWEEN 1 AND 4),
    mes TINYINT NOT NULL CHECK (mes BETWEEN 1 AND 12),
    nombre_mes NVARCHAR(20) NOT NULL,
    anio_mes INT NOT NULL, -- AAAAMM
    dia_mes TINYINT NOT NULL CHECK (dia_mes BETWEEN 1 AND 31),
    dia_semana TINYINT NOT NULL CHECK (dia_semana BETWEEN 1 AND 7), -- 1=Lun..7=Dom
    nombre_dia NVARCHAR(20) NOT NULL,
    es_fin_de_semana BIT NOT NULL
);

IF OBJECT_ID(N'dw.dim_hora', N'U') IS NULL
CREATE TABLE dw.dim_hora (
    hora_key TINYINT NOT NULL PRIMARY KEY CHECK (hora_key BETWEEN 0 AND 23),
    franja_horaria NVARCHAR(30) NOT NULL, -- Madrugada, Mañana, Tarde, Noche
    es_horario_comercial BIT NOT NULL
);

IF OBJECT_ID(N'dw.dim_cliente', N'U') IS NULL
CREATE TABLE dw.dim_cliente (
    cliente_key INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    customer_id INT NOT NULL UNIQUE,
    full_name NVARCHAR(220) NOT NULL,
    email NVARCHAR(255) NULL,
    es_email_duplicado BIT NOT NULL DEFAULT 0,
    phone NVARCHAR(50) NULL,
    date_of_birth DATE NULL,
    edad_2025 TINYINT NULL,
    rango_etario NVARCHAR(30) NULL,
    gender NVARCHAR(30) NULL,
    street_address NVARCHAR(300) NULL,
    city NVARCHAR(120) NULL,
    postcode NVARCHAR(30) NULL,
    country NVARCHAR(120) NULL,
    loyalty_tier_name NVARCHAR(80) NOT NULL,
    registration_date DATE NULL,
    flag_registro_futuro BIT NOT NULL DEFAULT 0
);

IF OBJECT_ID(N'dw.dim_producto', N'U') IS NULL
CREATE TABLE dw.dim_producto (
    producto_key INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    product_id INT NOT NULL UNIQUE,
    product_name NVARCHAR(250) NOT NULL,
    sku_code NVARCHAR(100) NOT NULL,
    brand NVARCHAR(120) NULL,
    color NVARCHAR(80) NULL,
    material NVARCHAR(120) NULL,
    weight_kg DECIMAL(18,4) NULL,
    reorder_level INT NULL,
    is_active BIT NOT NULL,
    category_id INT NOT NULL,
    category_name NVARCHAR(150) NOT NULL,
    department NVARCHAR(150) NOT NULL,
    category_manager NVARCHAR(200) NULL,
    unit_cost_catalogo DECIMAL(19,4) NOT NULL,
    retail_price_catalogo DECIMAL(19,4) NOT NULL,
    margen_catalogo_pct AS (
        CONVERT(DECIMAL(7,2),
            CASE WHEN retail_price_catalogo > 0
                 THEN ((retail_price_catalogo - unit_cost_catalogo) / retail_price_catalogo) * 100.0
                 ELSE 0 END)
    ) PERSISTED
);

IF OBJECT_ID(N'dw.dim_proveedor', N'U') IS NULL
CREATE TABLE dw.dim_proveedor (
    proveedor_key INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    supplier_id INT NOT NULL UNIQUE,
    company_name NVARCHAR(250) NOT NULL,
    contact_person NVARCHAR(200) NULL,
    contact_email NVARCHAR(255) NULL,
    phone_number NVARCHAR(50) NULL,
    address NVARCHAR(300) NULL,
    city NVARCHAR(120) NULL,
    country NVARCHAR(120) NULL,
    credit_limit DECIMAL(19,2) NOT NULL,
    payment_terms NVARCHAR(150) NOT NULL,
    dias_credito_plazo SMALLINT NOT NULL
);

IF OBJECT_ID(N'dw.dim_tienda', N'U') IS NULL
CREATE TABLE dw.dim_tienda (
    tienda_key INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    store_id INT NOT NULL UNIQUE,
    store_name NVARCHAR(200) NOT NULL,
    store_type NVARCHAR(100) NOT NULL,
    region NVARCHAR(150) NOT NULL,
    manager_id INT NULL,
    manager_name NVARCHAR(200) NOT NULL DEFAULT N'No asignado / Huérfano en OLTP',
    flag_manager_huerfano BIT NOT NULL DEFAULT 1,
    opening_year SMALLINT NULL,
    antiguedad_anios SMALLINT NULL,
    square_footage DECIMAL(18,2) NOT NULL,
    tamano_segmento NVARCHAR(30) NOT NULL
);

IF OBJECT_ID(N'dw.dim_empleado', N'U') IS NULL
CREATE TABLE dw.dim_empleado (
    empleado_key INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    staff_id INT NOT NULL UNIQUE,
    staff_name NVARCHAR(200) NOT NULL,
    job_title NVARCHAR(150) NOT NULL,
    assigned_store_id INT NOT NULL,
    hire_date DATE NOT NULL,
    is_full_time BIT NOT NULL
);

IF OBJECT_ID(N'dw.dim_metodo_pago', N'U') IS NULL
CREATE TABLE dw.dim_metodo_pago (
    metodo_pago_key INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    payment_method_id INT NOT NULL UNIQUE,
    payment_method_name NVARCHAR(150) NOT NULL UNIQUE,
    es_digital BIT NOT NULL
);
GO

/* ============================================================================
   4. CAPA DATA WAREHOUSE CORPORATIVO (dw) - Tablas de Hechos y Auditoría
   ============================================================================ */

-- Hecho 1: Transacciones de venta a granularidad diaria + hora + banderas de calidad
IF OBJECT_ID(N'dw.fact_ventas', N'U') IS NULL
CREATE TABLE dw.fact_ventas (
    venta_key BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    txn_id BIGINT NOT NULL UNIQUE,
    tiempo_key INT NOT NULL REFERENCES dw.dim_tiempo(tiempo_key),
    hora_key TINYINT NOT NULL REFERENCES dw.dim_hora(hora_key),
    cliente_key INT NOT NULL REFERENCES dw.dim_cliente(cliente_key),
    producto_key INT NOT NULL REFERENCES dw.dim_producto(producto_key),
    proveedor_key INT NOT NULL REFERENCES dw.dim_proveedor(proveedor_key),
    tienda_key INT NOT NULL REFERENCES dw.dim_tienda(tienda_key),
    empleado_key INT NOT NULL REFERENCES dw.dim_empleado(empleado_key),
    metodo_pago_key INT NOT NULL REFERENCES dw.dim_metodo_pago(metodo_pago_key),
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(19,4) NOT NULL CHECK (unit_price >= 0),
    unit_cost DECIMAL(19,4) NOT NULL CHECK (unit_cost >= 0),
    sales_amount AS (CONVERT(DECIMAL(28,4), quantity * unit_price)) PERSISTED,
    cost_amount AS (CONVERT(DECIMAL(28,4), quantity * unit_cost)) PERSISTED,
    gross_margin AS (CONVERT(DECIMAL(28,4), quantity * (unit_price - unit_cost))) PERSISTED,
    -- Banderas de Gobierno y Calidad del OLTP
    flag_producto_inactivo BIT NOT NULL DEFAULT 0,
    flag_venta_pre_registro BIT NOT NULL DEFAULT 0,
    flag_empleado_otra_tienda BIT NOT NULL DEFAULT 0,
    flag_venta_pre_contrato BIT NOT NULL DEFAULT 0,
    es_transaccion_limpia AS (
        CONVERT(BIT, CASE WHEN flag_producto_inactivo = 0
                           AND flag_venta_pre_registro = 0
                           AND flag_empleado_otra_tienda = 0
                           AND flag_venta_pre_contrato = 0
                          THEN 1 ELSE 0 END)
    ) PERSISTED
);

-- Hecho 2: Exposición financiera y abastecimiento mensual por Proveedor
IF OBJECT_ID(N'dw.fact_abastecimiento_mensual', N'U') IS NULL
CREATE TABLE dw.fact_abastecimiento_mensual (
    abastecimiento_key BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    anio_mes INT NOT NULL, -- AAAAMM
    proveedor_key INT NOT NULL REFERENCES dw.dim_proveedor(proveedor_key),
    skus_activos_vendidos INT NOT NULL,
    unidades_demandadas INT NOT NULL,
    costo_compras_mes DECIMAL(28,4) NOT NULL,
    venta_asociada_mes DECIMAL(28,4) NOT NULL,
    credit_limit_snapshot DECIMAL(19,2) NOT NULL,
    ratio_costo_sobre_credito AS (
        CONVERT(DECIMAL(18,2), CASE WHEN credit_limit_snapshot > 0 THEN costo_compras_mes / credit_limit_snapshot ELSE 0 END)
    ) PERSISTED,
    CONSTRAINT UQ_fact_abastecimiento UNIQUE (anio_mes, proveedor_key)
);

-- Hecho 3: Log de auditoría ETL y reglas de calidad
IF OBJECT_ID(N'dw.etl_audit_log', N'U') IS NULL
CREATE TABLE dw.etl_audit_log (
    audit_id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    fecha_ejecucion DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    regla_calidad NVARCHAR(150) NOT NULL,
    tabla_afectada NVARCHAR(100) NOT NULL,
    registros_afectados BIGINT NOT NULL,
    porcentaje_sobre_total DECIMAL(7,4) NULL,
    impacto_monetario DECIMAL(28,2) NULL,
    severidad NVARCHAR(20) NOT NULL
);

CREATE INDEX IX_fact_ventas_tiempo ON dw.fact_ventas(tiempo_key);
CREATE INDEX IX_fact_ventas_cliente ON dw.fact_ventas(cliente_key);
CREATE INDEX IX_fact_ventas_producto ON dw.fact_ventas(producto_key);
CREATE INDEX IX_fact_ventas_tienda ON dw.fact_ventas(tienda_key);
CREATE INDEX IX_fact_ventas_proveedor ON dw.fact_ventas(proveedor_key);
GO

/* ============================================================================
   5. CAPA DE DATA MARTS (dm_*) - Vistas Analíticas Especializadas
   ============================================================================ */

-- DM1: Comercial y Ventas
CREATE OR ALTER VIEW dm_comercial.v_desempeno_ventas AS
SELECT
    t.anio, t.trimestre, t.mes, t.nombre_mes, t.anio_mes, t.es_fin_de_semana,
    ti.store_id, ti.store_name, ti.store_type, ti.region,
    pr.category_name, pr.department, pr.brand, pr.is_active,
    COUNT(f.venta_key) AS total_transacciones,
    SUM(f.quantity) AS unidades_vendidas,
    SUM(f.sales_amount) AS ventas_totales,
    SUM(f.cost_amount) AS costo_total,
    SUM(f.gross_margin) AS margen_bruto,
    CASE WHEN SUM(f.sales_amount) > 0 THEN SUM(f.gross_margin) * 100.0 / SUM(f.sales_amount) ELSE 0 END AS margen_pct,
    SUM(CASE WHEN f.flag_producto_inactivo = 1 THEN f.sales_amount ELSE 0 END) AS ventas_productos_inactivos
FROM dw.fact_ventas f
JOIN dw.dim_tiempo t ON f.tiempo_key = t.tiempo_key
JOIN dw.dim_tienda ti ON f.tienda_key = ti.tienda_key
JOIN dw.dim_producto pr ON f.producto_key = pr.producto_key
GROUP BY t.anio, t.trimestre, t.mes, t.nombre_mes, t.anio_mes, t.es_fin_de_semana,
         ti.store_id, ti.store_name, ti.store_type, ti.region,
         pr.category_name, pr.department, pr.brand, pr.is_active;
GO

-- DM2: Marketing y Clientes (Base para Segmentación RFM y Lealtad)
CREATE OR ALTER VIEW dm_marketing.v_perfil_rfm_clientes AS
SELECT
    c.cliente_key, c.customer_id, c.full_name, c.loyalty_tier_name,
    c.rango_etario, c.gender, c.city, c.es_email_duplicado, c.flag_registro_futuro,
    DATEDIFF(DAY, MAX(t.fecha), '2025-12-30') AS recencia_dias,
    COUNT(f.venta_key) AS frecuencia_compras,
    SUM(f.quantity) AS unidades_compradas,
    SUM(f.sales_amount) AS valor_monetario_total,
    AVG(f.sales_amount) AS ticket_promedio,
    SUM(CASE WHEN mp.payment_method_name = N'Points' THEN 1 ELSE 0 END) AS compras_con_puntos
FROM dw.dim_cliente c
LEFT JOIN dw.fact_ventas f ON c.cliente_key = f.cliente_key
LEFT JOIN dw.dim_tiempo t ON f.tiempo_key = t.tiempo_key
LEFT JOIN dw.dim_metodo_pago mp ON f.metodo_pago_key = mp.metodo_pago_key
GROUP BY c.cliente_key, c.customer_id, c.full_name, c.loyalty_tier_name,
         c.rango_etario, c.gender, c.city, c.es_email_duplicado, c.flag_registro_futuro;
GO

-- DM3: Financiero y Riesgo de Proveedores
CREATE OR ALTER VIEW dm_finanzas.v_riesgo_credito_proveedores AS
SELECT
    pv.supplier_id, pv.company_name, pv.country, pv.payment_terms, pv.dias_credito_plazo, pv.credit_limit,
    COUNT(DISTINCT a.anio_mes) AS meses_activos,
    SUM(a.unidades_demandadas) AS unidades_anuales,
    SUM(a.costo_compras_mes) AS costo_compras_anual,
    AVG(a.costo_compras_mes) AS costo_compras_mensual_prom,
    AVG(a.ratio_costo_sobre_credito) AS ratio_mensual_sobre_credito,
    SUM(a.venta_asociada_mes) AS ventas_generadas_anual
FROM dw.fact_abastecimiento_mensual a
JOIN dw.dim_proveedor pv ON a.proveedor_key = pv.proveedor_key
GROUP BY pv.supplier_id, pv.company_name, pv.country, pv.payment_terms, pv.dias_credito_plazo, pv.credit_limit;
GO

-- DM4: Operaciones, Productividad de Tiendas, Stock y RR.HH.
CREATE OR ALTER VIEW dm_operaciones.v_productividad_tiendas AS
SELECT
    ti.store_id, ti.store_name, ti.store_type, ti.region, ti.opening_year, ti.square_footage, ti.tamano_segmento,
    ti.flag_manager_huerfano,
    COUNT(f.venta_key) AS total_transacciones,
    SUM(f.sales_amount) AS ventas_totales,
    SUM(f.gross_margin) AS margen_bruto,
    SUM(f.sales_amount) / NULLIF(ti.square_footage, 0) AS ventas_por_pie2,
    SUM(CASE WHEN f.flag_empleado_otra_tienda = 1 THEN 1 ELSE 0 END) AS txns_empleado_otra_tienda,
    SUM(CASE WHEN f.flag_venta_pre_contrato = 1 THEN 1 ELSE 0 END) AS txns_pre_contrato
FROM dw.dim_tienda ti
LEFT JOIN dw.fact_ventas f ON ti.tienda_key = f.tienda_key
GROUP BY ti.store_id, ti.store_name, ti.store_type, ti.region, ti.opening_year, ti.square_footage, ti.tamano_segmento, ti.flag_manager_huerfano;
GO
