import React from 'react';
import { Database, GitMerge, Cpu } from 'lucide-react';

export const ArchitectureView: React.FC = () => {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div className="section-header">
        <div>
          <h2 className="section-title">Modelos UML del Data Warehouse, ETL y Arquitectura del Sistema</h2>
          <p className="section-desc">
            Diagramas UML formales del viaje de los datos: desde el OLTP original hasta los 4 Data Marts y la suite web
          </p>
        </div>
      </div>

      <div className="grid-2">
        <article className="card">
          <h3 className="card-title"><Database size={18} aria-hidden="true" /> 1. UML Clases/Entidades: Base Transaccional (OLTP)</h3>
          <p className="section-desc">7 tablas operacionales con multiplicidades UML y quiebres de control identificados.</p>
          <img src="/diagrams/01_uml_oltp_transaccional.png" alt="Diagrama UML de Clases de la base transaccional original OLTP" className="diagram-img" />
        </article>

        <article className="card">
          <h3 className="card-title"><GitMerge size={18} aria-hidden="true" /> 2. UML Actividades: Proceso ETL y Gobernanza</h3>
          <p className="section-desc">Carriles de extracción, transformación, evaluación de 8 reglas de calidad y exportación estática.</p>
          <img src="/diagrams/02_uml_etl_actividades.png" alt="Diagrama UML de Actividades con carriles del proceso ETL" className="diagram-img" />
        </article>

        <article className="card">
          <h3 className="card-title"><Database size={18} aria-hidden="true" /> 3. UML Data Warehouse Corporativo (Modelo Constelación)</h3>
          <p className="section-desc">Dos tablas de hechos de distinta granularidad compartiendo 8 dimensiones conformadas.</p>
          <img src="/diagrams/03_uml_dw_constelacion.png" alt="Diagrama UML del Data Warehouse Corporativo bajo Modelo Constelación" className="diagram-img" />
        </article>

        <article className="card">
          <h3 className="card-title"><Database size={18} aria-hidden="true" /> 4. UML Paquetes: 4 Data Marts (Estrella y Copo de Nieve)</h3>
          <p className="section-desc">Esquemas Estrella (DM1, DM2, DM4) y Copo de Nieve jerárquico (DM3 Finanzas).</p>
          <img src="/diagrams/04_uml_datamarts_estrella_copo.png" alt="Diagrama UML de los 4 Data Marts en Estrella y Copo de Nieve" className="diagram-img" />
        </article>
      </div>

      <article className="card">
        <h3 className="card-title"><Cpu size={18} aria-hidden="true" /> 5. UML Componentes: Arquitectura Tecnológica de la Suite Web y Prototipos</h3>
        <p className="section-desc">Integración desacoplada entre el ETL en Python, los JSON estáticos, la SPA en React + Vite y los 4 prototipos.</p>
        <img src="/diagrams/05_uml_arquitectura_sistema.png" alt="Diagrama UML de Componentes de la arquitectura tecnológica" className="diagram-img" />
      </article>
    </div>
  );
};
