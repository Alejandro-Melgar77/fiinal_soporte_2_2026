import React, { useEffect, useState } from 'react';
import {
  LayoutDashboard,
  BarChart3,
  TrendingUp,
  Cpu,
  Database,
} from 'lucide-react';
import type {
  ResumenEjecutivoData,
  DmComercialData,
  DmMarketingData,
  DmFinanzasData,
  DmOperacionesData,
  ProyeccionesData,
  MuestraPrototiposData,
} from './types';
import { ExecutiveSummary } from './components/ExecutiveSummary';
import { DataMartsExplorer } from './components/DataMartsExplorer';
import { ProjectionsView } from './components/ProjectionsView';
import { PrototypesHub } from './components/PrototypesHub';
import { ArchitectureView } from './components/ArchitectureView';

type MainSection = 'resumen' | 'datamarts' | 'proyecciones' | 'prototipos' | 'arquitectura';

interface LoadedBundle {
  resumen: ResumenEjecutivoData;
  comercial: DmComercialData;
  marketing: DmMarketingData;
  finanzas: DmFinanzasData;
  operaciones: DmOperacionesData;
  proyecciones: ProyeccionesData;
  prototipos: MuestraPrototiposData;
}

export function App() {
  const [section, setSection] = useState<MainSection>('resumen');
  const [bundle, setBundle] = useState<LoadedBundle | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      fetch('/data/resumen_ejecutivo.json').then((r) => r.json()),
      fetch('/data/dm_comercial.json').then((r) => r.json()),
      fetch('/data/dm_marketing.json').then((r) => r.json()),
      fetch('/data/dm_finanzas.json').then((r) => r.json()),
      fetch('/data/dm_operaciones.json').then((r) => r.json()),
      fetch('/data/proyecciones_fases.json').then((r) => r.json()),
      fetch('/data/muestra_prototipos.json').then((r) => r.json()),
    ])
      .then(([resumen, comercial, marketing, finanzas, operaciones, proyecciones, prototipos]) => {
        setBundle({ resumen, comercial, marketing, finanzas, operaciones, proyecciones, prototipos });
      })
      .catch((err) => setError(String(err)));
  }, []);

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <h1 className="brand-title">Elite Retail UK — Inteligencia de Negocios y Prototipos Gerenciales</h1>
          <p className="brand-subtitle">
            Proyecto Integrador · Data Warehouse Constelación + 4 Data Marts + Plan de Soluciones
          </p>
        </div>
        <div className="badge-static">
          <Database size={14} aria-hidden="true" /> Fuente estática ETL · 1,000,000 transacciones
        </div>
      </header>

      <nav className="nav-tabs-wrap" aria-label="Navegación principal">
        <div className="tablist">
          <button type="button" aria-current={section === 'resumen' ? 'page' : undefined} className="tab-btn" onClick={() => setSection('resumen')}>
            <LayoutDashboard size={17} aria-hidden="true" /> Resumen Ejecutivo & Gantt
          </button>
          <button type="button" aria-current={section === 'datamarts' ? 'page' : undefined} className="tab-btn" onClick={() => setSection('datamarts')}>
            <BarChart3 size={17} aria-hidden="true" /> Data Marts (Actual 2025)
          </button>
          <button type="button" aria-current={section === 'proyecciones' ? 'page' : undefined} className="tab-btn" onClick={() => setSection('proyecciones')}>
            <TrendingUp size={17} aria-hidden="true" /> Proyecciones por Fases
          </button>
          <button type="button" aria-current={section === 'prototipos' ? 'page' : undefined} className="tab-btn" onClick={() => setSection('prototipos')}>
            <Cpu size={17} aria-hidden="true" /> Prototipos de Soluciones
          </button>
          <button type="button" aria-current={section === 'arquitectura' ? 'page' : undefined} className="tab-btn" onClick={() => setSection('arquitectura')}>
            <Database size={17} aria-hidden="true" /> Modelos de Datos (DW)
          </button>
        </div>
      </nav>

      <main className="main-content">
        {error && (
          <div className="alert-box danger" role="alert">
            <strong>Error cargando los Data Marts estáticos:</strong>
            <span>{error}</span>
          </div>
        )}

        {!bundle && !error && (
          <div className="card">
            <p>Cargando Data Marts estáticos desde el Data Warehouse...</p>
          </div>
        )}

        {bundle && section === 'resumen' && <ExecutiveSummary data={bundle.resumen} />}
        {bundle && section === 'datamarts' && (
          <DataMartsExplorer
            comercial={bundle.comercial}
            marketing={bundle.marketing}
            finanzas={bundle.finanzas}
            operaciones={bundle.operaciones}
          />
        )}
        {bundle && section === 'proyecciones' && <ProjectionsView data={bundle.proyecciones} />}
        {bundle && section === 'prototipos' && <PrototypesHub data={bundle.prototipos} />}
        {bundle && section === 'arquitectura' && <ArchitectureView />}
      </main>
    </div>
  );
}

export default App;
