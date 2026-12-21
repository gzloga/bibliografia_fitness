import { Plus, Search } from 'lucide-react';
import { useMemo, useState } from 'react';
import { normalizeText } from '../lib/dataLoader';
import type { AppCatalog } from '../types';

interface Props {
  catalog: AppCatalog;
  onOpenExercise: (exerciseId: string) => void;
  onAddToToday: (exerciseId: string) => void;
}

const PATTERN_LABELS: Record<string, string> = {
  squat: 'Sentadilla',
  hinge: 'Bisagra',
  push_horizontal: 'Empuje horizontal',
  push_vertical: 'Empuje vertical',
  pull: 'Tirón',
  core: 'Core',
  carry: 'Acarreo',
  full_body: 'Cuerpo completo',
  isolation: 'Aislamiento',
};

export function ExercisesView({ catalog, onOpenExercise, onAddToToday }: Props) {
  const [query, setQuery] = useState('');
  const [sourceFilter, setSourceFilter] = useState('all');
  const [patternFilter, setPatternFilter] = useState('all');
  const [equipmentFilter, setEquipmentFilter] = useState('all');

  const equipmentOptions = useMemo(() => {
    const set = new Set<string>();
    for (const ex of catalog.exercises.exercises) {
      for (const eq of ex.equipment) set.add(eq);
    }
    return Array.from(set).sort();
  }, [catalog.exercises.exercises]);

  const filtered = useMemo(() => {
    const q = normalizeText(query);
    return catalog.exercises.exercises.filter((ex) => {
      if (sourceFilter !== 'all' && !ex.sources.includes(sourceFilter)) return false;
      if (patternFilter !== 'all' && ex.movement_pattern !== patternFilter) return false;
      if (equipmentFilter !== 'all' && !ex.equipment.includes(equipmentFilter)) return false;
      if (!q) return true;
      const hay = normalizeText(
        `${ex.name} ${(ex.aliases ?? []).join(' ')} ${ex.primary_muscles.join(' ')} ${ex.equipment.join(' ')}`,
      );
      return hay.includes(q);
    });
  }, [catalog.exercises.exercises, query, sourceFilter, patternFilter, equipmentFilter]);

  return (
    <div className="stack-md">
      <div className="view-header">
        <div>
          <h1>Ejercicios</h1>
          <p className="view-subtitle">
            Repositorio completo de {catalog.exercises.total_exercises} ejercicios con técnica e imágenes de referencia.
          </p>
        </div>
        <span className="chip">{filtered.length} mostrados</span>
      </div>

      <section className="panel panel-tight" aria-label="Filtros de ejercicios">
        <div className="filter-bar">
          <div className="search-wrap">
            <Search size={16} className="search-icon" aria-hidden="true" />
            <input
              type="search"
              className="input search-input"
              placeholder="Buscar por nombre, músculo o alias…"
              aria-label="Buscar ejercicio"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>

          <select
            className="select filter-select"
            aria-label="Filtrar por libro"
            value={sourceFilter}
            onChange={(e) => setSourceFilter(e.target.value)}
          >
            <option value="all">Todos los libros</option>
            <option value="barra_libre">Barra Libre</option>
            <option value="efecto_kettlebell">Efecto Kettlebell</option>
          </select>

          <select
            className="select filter-select"
            aria-label="Filtrar por patrón"
            value={patternFilter}
            onChange={(e) => setPatternFilter(e.target.value)}
          >
            <option value="all">Todos los patrones</option>
            {catalog.exercises.movement_patterns.map((p) => (
              <option key={p} value={p}>
                {PATTERN_LABELS[p] ?? p}
              </option>
            ))}
          </select>

          <select
            className="select filter-select"
            aria-label="Filtrar por equipo"
            value={equipmentFilter}
            onChange={(e) => setEquipmentFilter(e.target.value)}
          >
            <option value="all">Todo el equipo</option>
            {equipmentOptions.map((eq) => (
              <option key={eq} value={eq}>
                {eq.replace(/_/g, ' ')}
              </option>
            ))}
          </select>
        </div>
      </section>

      <section className="panel panel-tight">
        {filtered.length === 0 ? (
          <div className="notice">
            <span>Ningún ejercicio coincide con los filtros actuales.</span>
            <button
              type="button"
              className="btn btn-quiet btn-sm"
              onClick={() => {
                setQuery('');
                setSourceFilter('all');
                setPatternFilter('all');
                setEquipmentFilter('all');
              }}
            >
              Limpiar filtros
            </button>
          </div>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Ejercicio</th>
                  <th>Patrón</th>
                  <th className="hide-mobile">Equipo</th>
                  <th className="hide-mobile">Origen</th>
                  <th style={{ textAlign: 'right' }}>Acción</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((ex) => (
                  <tr key={ex.id}>
                    <td>
                      <button
                        type="button"
                        className="link-btn"
                        style={{ fontSize: 'var(--text-sm)' }}
                        onClick={() => onOpenExercise(ex.id)}
                      >
                        {ex.name}
                      </button>
                    </td>
                    <td>{PATTERN_LABELS[ex.movement_pattern] ?? ex.movement_pattern}</td>
                    <td className="hide-mobile" style={{ color: 'var(--color-muted)' }}>
                      {ex.equipment.map((e) => e.replace(/_/g, ' ')).join(', ')}
                    </td>
                    <td className="hide-mobile">
                      {ex.sources
                        .map((s) => (s === 'barra_libre' ? 'Barra Libre' : 'Kettlebell'))
                        .join(', ')}
                    </td>
                    <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                      <button
                        type="button"
                        className="btn btn-quiet btn-sm"
                        onClick={() => onAddToToday(ex.id)}
                      >
                        <Plus size={14} />
                        Hoy
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
