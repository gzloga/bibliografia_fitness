import { ChevronDown, Trash2 } from 'lucide-react';
import { useMemo, useState } from 'react';
import { BodyTrendChart } from '../components/BodyTrendChart';
import { TrendLineChart } from '../components/TrendLineChart';
import {
  aggregateDayBedca,
  best1RMForExercise,
  calcLeanMass,
  calcNutritionTargets,
  estimate1RM,
  expandDayFoodEntries,
  getLatestBody,
} from '../lib/calculations';
import { makeId, todayIso } from '../lib/storage';
import type {
  AppCatalog,
  BodyLog,
  CustomMacroTargets,
  FireTestLog,
  FormulaMode,
  NutritionDayLog,
  Recipe,
  UserProfile,
  WorkoutLog,
} from '../types';

interface Props {
  catalog: AppCatalog;
  profile: UserProfile;
  formulaMode: FormulaMode;
  customTargets?: CustomMacroTargets;
  workoutHistory: WorkoutLog[];
  nutritionDays: Record<string, NutritionDayLog>;
  recipes: Recipe[];
  bodyLogs: BodyLog[];
  fireTestLogs: FireTestLog[];
  onAddBodyLog: (log: BodyLog) => void;
  onDeleteBodyLog: (id: string) => void;
}

const CIRCUMFERENCE_FIELDS: Array<{ id: string; label: string }> = [
  { id: 'wrist_cm', label: 'Muñeca (cm)' },
  { id: 'neck_cm', label: 'Cuello (cm)' },
  { id: 'shoulders_cm', label: 'Hombros (cm)' },
  { id: 'chest_cm', label: 'Pecho (cm)' },
  { id: 'bicep_cm', label: 'Bíceps (cm)' },
  { id: 'waist_cm', label: 'Cintura (cm)' },
  { id: 'hip_cm', label: 'Cadera (cm)' },
  { id: 'thigh_cm', label: 'Muslo (cm)' },
  { id: 'knee_cm', label: 'Rodilla (cm)' },
  { id: 'calf_cm', label: 'Pantorrilla (cm)' },
];

const METRIC_LABELS: Record<string, string> = {
  bicep_cm: 'Bíceps',
  wrist_cm: 'Muñeca',
  chest_cm: 'Pecho',
  shoulders_cm: 'Hombros',
  waist_cm: 'Cintura',
  calf_cm: 'Pantorrilla',
  neck_cm: 'Cuello',
  thigh_cm: 'Muslo',
  knee_cm: 'Rodilla',
};

export function ProgressView({
  catalog,
  profile,
  formulaMode,
  customTargets,
  workoutHistory,
  nutritionDays,
  recipes,
  bodyLogs,
  fireTestLogs,
  onAddBodyLog,
  onDeleteBodyLog,
}: Props) {
  const latestBody = useMemo(() => getLatestBody(bodyLogs), [bodyLogs]);

  // Body log form
  const [date, setDate] = useState(todayIso());
  const [weightInput, setWeightInput] = useState(latestBody ? String(latestBody.weightKg) : '');
  const [fatInput, setFatInput] = useState(
    latestBody?.bodyFatPct !== null && latestBody?.bodyFatPct !== undefined
      ? String(latestBody.bodyFatPct)
      : '',
  );
  const [measuresOpen, setMeasuresOpen] = useState(false);
  const [measures, setMeasures] = useState<Record<string, string>>({});

  // Strength exercise selector
  const loggedExercises = useMemo(() => {
    const map = new Map<string, string>();
    for (const session of workoutHistory) {
      for (const ex of session.exercises) {
        if (ex.sets.some((s) => s.completed && s.weightKg > 0 && s.reps > 0)) {
          map.set(ex.exerciseId, ex.name);
        }
      }
    }
    return Array.from(map.entries()).map(([id, name]) => ({ id, name }));
  }, [workoutHistory]);

  const [selectedExId, setSelectedExId] = useState<string>('');
  const activeExId = selectedExId || loggedExercises[0]?.id || '';

  const exTrend = useMemo(() => {
    if (!activeExId) return [];
    const ordered = [...workoutHistory].sort((a, b) => (a.date < b.date ? -1 : 1));
    const pts: Array<{ date: string; label: string; value: number; weight: number; reps: number }> = [];
    for (const s of ordered) {
      const match = s.exercises.find((e) => e.exerciseId === activeExId);
      if (!match) continue;
      let best = 0;
      let bestW = 0;
      let bestR = 0;
      for (const st of match.sets) {
        if (!st.completed || st.weightKg <= 0 || st.reps <= 0) continue;
        const est = estimate1RM(st.weightKg, st.reps).epley;
        if (est > best) {
          best = est;
          bestW = st.weightKg;
          bestR = st.reps;
        }
      }
      if (best > 0) {
        pts.push({
          date: s.date,
          label: s.date.slice(5),
          value: best,
          weight: bestW,
          reps: bestR,
        });
      }
    }
    return pts;
  }, [workoutHistory, activeExId]);

  // Nutrition history & habits
  const nutritionSeries = useMemo(() => {
    const habitCount = catalog.nutrition.plan_r.daily_habits.length;
    const days = Object.values(nutritionDays).sort((a, b) => (a.date < b.date ? -1 : 1));
    return days
      .map((d) => {
        const expanded = expandDayFoodEntries(d.entries, d.recipeEntries ?? [], recipes);
        const agg = aggregateDayBedca(
          expanded,
          d.manualEntries,
          catalog.foodMap,
          catalog.bedca.nutrients_meta,
          profile.sex,
        );
        const habitsDone = catalog.nutrition.plan_r.daily_habits.filter((h) => d.habits[h.id]).length;
        const adherencePct = Math.round((habitsDone / habitCount) * 100);
        return {
          date: d.date,
          label: d.date.slice(5),
          kcal: agg.kcal,
          prot: agg.prot,
          cho: agg.cho,
          fat: agg.fat,
          water: d.waterLiters,
          adherencePct,
          hasFood: d.entries.length > 0 || (d.recipeEntries?.length ?? 0) > 0 || d.manualEntries.length > 0,
        };
      })
      .filter((d) => d.hasFood || d.adherencePct > 0 || d.water > 0);
  }, [nutritionDays, recipes, catalog, profile.sex]);

  const kcalTarget = useMemo(
    () =>
      calcNutritionTargets(
        profile,
        latestBody,
        catalog.nutrition,
        formulaMode,
        'training',
        customTargets,
      ).targetKcal,
    [profile, latestBody, catalog.nutrition, formulaMode, customTargets],
  );

  const avgAdherence7d = useMemo(() => {
    const recent = nutritionSeries.slice(-7);
    if (recent.length === 0) return null;
    const sum = recent.reduce((acc, d) => acc + d.adherencePct, 0);
    return Math.round(sum / recent.length);
  }, [nutritionSeries]);

  const totalVolume = useMemo(
    () => workoutHistory.reduce((acc, w) => acc + w.totalVolumeKg, 0),
    [workoutHistory],
  );

  const previewLean = useMemo(() => {
    const w = Number(weightInput);
    const f = fatInput.trim() === '' ? null : Number(fatInput);
    if (!Number.isFinite(w) || w <= 0) return null;
    return calcLeanMass(w, f);
  }, [weightInput, fatInput]);

  // Latest circumferences merged from newest logs that contain each measurement
  const latestMeasures = useMemo(() => {
    const merged: Record<string, number> = {};
    const ordered = [...bodyLogs].sort((a, b) => (a.date < b.date ? -1 : 1));
    for (const log of ordered) {
      if (!log.circumferences) continue;
      for (const [k, v] of Object.entries(log.circumferences)) {
        if (typeof v === 'number' && v > 0) merged[k] = v;
      }
    }
    return merged;
  }, [bodyLogs]);

  const refWeight = latestBody?.weightKg ?? (profile.sex === 'hombre' ? 75 : 62);

  function handleSaveBody(e: React.FormEvent) {
    e.preventDefault();
    const w = Number(weightInput);
    if (!Number.isFinite(w) || w <= 20 || w >= 300) return;
    const f = fatInput.trim() === '' ? null : Number(fatInput);
    const lean = calcLeanMass(w, f);
    const circumferences: Record<string, number> = {};
    for (const [k, v] of Object.entries(measures)) {
      const n = Number(v);
      if (v.trim() !== '' && Number.isFinite(n) && n > 0) {
        circumferences[k] = Math.round(n * 10) / 10;
      }
    }
    onAddBodyLog({
      id: makeId('body'),
      date,
      weightKg: Math.round(w * 10) / 10,
      bodyFatPct: f !== null && Number.isFinite(f) ? Math.round(f * 10) / 10 : null,
      leanMassKg: lean,
      circumferences: Object.keys(circumferences).length > 0 ? circumferences : undefined,
    });
    setMeasures({});
  }

  return (
    <div className="stack-md">
      <div className="view-header">
        <div>
          <h1>Progreso</h1>
          <p className="view-subtitle">
            Evolución completa de composición corporal, medidas, fuerza, Pruebas de Fuego y nutrición.
          </p>
        </div>
      </div>

      {/* General Summary KPIs */}
      <section className="panel panel-tight" aria-label="Resumen general">
        <div className="stat-row" style={{ border: 0, padding: 0 }}>
          <div className="stat-item">
            <span className="stat-label">Sesiones registradas</span>
            <span className="stat-value">{workoutHistory.length}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Volumen acumulado</span>
            <span className="stat-value">
              {totalVolume.toLocaleString('es-ES')}
              <span className="stat-unit">kg</span>
            </span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Último peso</span>
            <span className="stat-value">
              {latestBody ? latestBody.weightKg : 'n/d'}
              {latestBody && <span className="stat-unit">kg</span>}
            </span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Masa magra</span>
            <span className="stat-value">
              {latestBody?.leanMassKg !== null && latestBody?.leanMassKg !== undefined
                ? latestBody.leanMassKg
                : 'n/d'}
              {latestBody?.leanMassKg !== null && latestBody?.leanMassKg !== undefined && (
                <span className="stat-unit">kg</span>
              )}
            </span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Adherencia hábitos</span>
            <span className="stat-value">
              {avgAdherence7d !== null ? avgAdherence7d : 'n/d'}
              {avgAdherence7d !== null && <span className="stat-unit">%</span>}
            </span>
          </div>
        </div>
      </section>

      {/* Body Composition & Circumferences */}
      <section className="panel">
        <div>
          <h2>Composición corporal y medidas</h2>
          <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
            {catalog.bodyTracking.recommended_measurement_frequency}
          </p>
        </div>

        <form className="stack-sm" onSubmit={handleSaveBody}>
          <div className="field-grid">
            <div className="field">
              <label htmlFor="prog-date">Fecha</label>
              <input
                id="prog-date"
                type="date"
                className="input mono"
                value={date}
                onChange={(e) => e.target.value && setDate(e.target.value)}
              />
            </div>
            <div className="field">
              <label htmlFor="prog-weight">Peso (kg)</label>
              <input
                id="prog-weight"
                type="number"
                step="0.1"
                min="25"
                max="250"
                inputMode="decimal"
                className="input mono"
                placeholder="74.5"
                value={weightInput}
                onChange={(e) => setWeightInput(e.target.value)}
              />
            </div>
            <div className="field">
              <label htmlFor="prog-fat">% grasa (opcional)</label>
              <input
                id="prog-fat"
                type="number"
                step="0.1"
                min="3"
                max="70"
                inputMode="decimal"
                className="input mono"
                placeholder="16.5"
                value={fatInput}
                onChange={(e) => setFatInput(e.target.value)}
              />
            </div>
          </div>

          <div>
            <button
              type="button"
              className="disclosure-trigger"
              aria-expanded={measuresOpen}
              onClick={() => setMeasuresOpen((v) => !v)}
            >
              <span>Medidas corporales</span>
              <ChevronDown
                size={18}
                className={`disclosure-chevron ${measuresOpen ? 'disclosure-chevron-open' : ''}`}
              />
            </button>
            <div className={`disclosure-body ${measuresOpen ? 'disclosure-body-open' : ''}`}>
              <div className="disclosure-inner" style={{ paddingTop: '8px' }}>
                <div className="field-grid">
                  {CIRCUMFERENCE_FIELDS.map((mf) => (
                    <div key={mf.id} className="field">
                      <label htmlFor={`m-${mf.id}`}>{mf.label}</label>
                      <input
                        id={`m-${mf.id}`}
                        type="number"
                        step="0.1"
                        min="10"
                        max="250"
                        inputMode="decimal"
                        className="input mono"
                        placeholder={latestMeasures[mf.id] ? String(latestMeasures[mf.id]) : ''}
                        value={measures[mf.id] ?? ''}
                        onChange={(e) =>
                          setMeasures((prev) => ({ ...prev, [mf.id]: e.target.value }))
                        }
                      />
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>

          <div className="row-between">
            <span style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
              Masa magra estimada:{' '}
              <strong className="mono">{previewLean !== null ? `${previewLean} kg` : 'n/d'}</strong>
            </span>
            <button type="submit" className="btn">
              Guardar medición
            </button>
          </div>
        </form>

        <BodyTrendChart logs={bodyLogs} />

        {bodyLogs.length > 0 && (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Fecha</th>
                  <th className="num-col">Peso</th>
                  <th className="num-col">% grasa</th>
                  <th className="num-col">Masa magra</th>
                  <th className="hide-mobile">Medidas</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {[...bodyLogs]
                  .sort((a, b) => (a.date < b.date ? 1 : -1))
                  .slice(0, 12)
                  .map((entry) => (
                    <tr key={entry.id}>
                      <td className="mono">{entry.date}</td>
                      <td className="num-col">{entry.weightKg} kg</td>
                      <td className="num-col">
                        {entry.bodyFatPct !== null ? `${entry.bodyFatPct} %` : 'n/d'}
                      </td>
                      <td className="num-col">
                        {entry.leanMassKg !== null ? `${entry.leanMassKg} kg` : 'n/d'}
                      </td>
                      <td className="hide-mobile" style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                        {entry.circumferences
                          ? `${Object.keys(entry.circumferences).length} registradas`
                          : 'n/a'}
                      </td>
                      <td style={{ textAlign: 'right' }}>
                        <button
                          type="button"
                          className="icon-btn"
                          aria-label={`Eliminar medición del ${entry.date}`}
                          onClick={() => onDeleteBodyLog(entry.id)}
                        >
                          <Trash2 size={14} />
                        </button>
                      </td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* Divine Proportions (Barra Libre) */}
      <section className="panel">
        <div>
          <h2>Proporciones Divinas (Barra Libre)</h2>
          <p style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
            {catalog.bodyTracking.divine_proportions.when_to_measure}
          </p>
        </div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Relación</th>
                <th className="num-col">Rango ideal</th>
                <th className="num-col">Tu ratio</th>
                <th>Estado</th>
              </tr>
            </thead>
            <tbody>
              {catalog.bodyTracking.divine_proportions.ratios.map((r) => {
                const tVal = latestMeasures[r.target];
                const refVal = latestMeasures[r.reference];
                const actual = tVal && refVal ? Math.round((tVal / refVal) * 100) / 100 : null;
                const [minR, maxR] = r.multiplier_range;
                const idealText = minR === maxR ? `${minR}` : `${minR} a ${maxR}`;
                const inRange = actual !== null && actual >= minR * 0.96 && actual <= maxR * 1.04;
                return (
                  <tr key={r.formula}>
                    <td>
                      {METRIC_LABELS[r.target] ?? r.target} / {METRIC_LABELS[r.reference] ?? r.reference}
                    </td>
                    <td className="num-col">{idealText}</td>
                    <td className="num-col">{actual !== null ? actual : 'n/d'}</td>
                    <td>
                      {actual === null ? (
                        <span style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                          Faltan medidas
                        </span>
                      ) : (
                        <span className={`chip ${inRange ? 'chip-ok' : 'chip-warn'}`}>
                          {inRange ? 'Equilibrada' : actual < minR ? 'Por debajo' : 'Por encima'}
                        </span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>

      {/* Strength Progression & Standards */}
      <section className="panel">
        <div className="row-between">
          <div>
            <h2>Evolución de fuerza (1RM estimado)</h2>
            <p style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
              Calculado con la fórmula de Epley a partir de tus series completadas.
            </p>
          </div>
          {loggedExercises.length > 0 && (
            <select
              className="select"
              style={{ width: 'auto', minWidth: '190px' }}
              aria-label="Seleccionar ejercicio para ver progreso"
              value={activeExId}
              onChange={(e) => setSelectedExId(e.target.value)}
            >
              {loggedExercises.map((ex) => (
                <option key={ex.id} value={ex.id}>
                  {ex.name}
                </option>
              ))}
            </select>
          )}
        </div>

        {loggedExercises.length === 0 ? (
          <p className="notice">
            Guarda entrenamientos con peso y repeticiones en Hoy para ver tus gráficas de fuerza.
          </p>
        ) : (
          <>
            <TrendLineChart
              points={exTrend.map((p) => ({ label: p.label, value: p.value }))}
              unit="kg"
              ariaLabel="1RM estimado"
              emptyText="Registra este ejercicio en al menos 2 sesiones para ver la curva de 1RM."
            />
            {exTrend.length > 0 && (
              <div className="table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Fecha</th>
                      <th className="num-col">Mejor serie</th>
                      <th className="num-col">1RM est.</th>
                    </tr>
                  </thead>
                  <tbody>
                    {[...exTrend].reverse().slice(0, 8).map((p) => (
                      <tr key={p.date}>
                        <td className="mono">{p.date}</td>
                        <td className="num-col">
                          {p.weight} kg × {p.reps}
                        </td>
                        <td className="num-col">{p.value} kg</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </>
        )}

        <hr className="divider" />

        <h3>Estándares de fuerza Barra Libre ({refWeight} kg corporal)</h3>
        <div className="meter-grid">
          {Object.entries(catalog.barraLibre.strength_standards.novice_to_intermediate_1rm_ratios).map(
            ([eid, ratio]) => {
              const target = Math.round(refWeight * ratio * 2) / 2;
              const best = best1RMForExercise(eid, workoutHistory);
              const pct = target > 0 ? Math.min(1, best / target) : 0;
              return (
                <div key={eid} className="meter-row">
                  <div className="meter-head">
                    <span>{catalog.exerciseMap[eid]?.name ?? eid}</span>
                    <span className="meter-nums">
                      {best} / {target} kg
                    </span>
                  </div>
                  <div className="meter-track">
                    <div className="meter-fill" style={{ transform: `scaleX(${pct})` }} />
                  </div>
                </div>
              );
            },
          )}
        </div>
      </section>

      {/* Fire Tests History */}
      {fireTestLogs.length > 0 && (
        <section className="panel">
          <h2>Pruebas de fuego (Efecto Kettlebell)</h2>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Fecha</th>
                  <th>Prueba</th>
                  <th className="num-col">KB</th>
                  <th>Resultado</th>
                  <th>Estado</th>
                </tr>
              </thead>
              <tbody>
                {fireTestLogs.map((entry) => (
                  <tr key={entry.id}>
                    <td className="mono">{entry.date}</td>
                    <td>
                      {catalog.kettlebell.fire_tests.find((f) => f.id === entry.testId)?.name ??
                        entry.testId}
                    </td>
                    <td className="num-col">{entry.kbWeightKg} kg</td>
                    <td>{entry.result}</td>
                    <td>
                      <span className={`chip ${entry.passed ? 'chip-ok' : 'chip-warn'}`}>
                        {entry.passed ? 'Superada' : 'En progreso'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* Nutrition & Habits Progress */}
      <section className="panel">
        <h2>Tendencia de nutrición y hábitos</h2>
        {nutritionSeries.length === 0 ? (
          <p className="notice">
            Registra comidas o hábitos en Nutrición para ver tu evolución diaria.
          </p>
        ) : (
          <>
            <TrendLineChart
              points={nutritionSeries.slice(-14).map((d) => ({ label: d.label, value: d.kcal }))}
              unit="kcal"
              ariaLabel="Calorías diarias"
              referenceValue={kcalTarget}
              referenceLabel="Objetivo actual"
              emptyText="Registra al menos 2 días en Nutrición para ver la gráfica calórica."
            />
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Fecha</th>
                    <th className="num-col">kcal</th>
                    <th className="num-col hide-mobile">P / C / G</th>
                    <th className="num-col hide-mobile">Agua</th>
                    <th className="num-col">Hábitos</th>
                  </tr>
                </thead>
                <tbody>
                  {[...nutritionSeries].reverse().slice(0, 14).map((d) => (
                    <tr key={d.date}>
                      <td className="mono">{d.date}</td>
                      <td className="num-col">{d.kcal}</td>
                      <td className="num-col hide-mobile">
                        {d.prot} / {d.cho} / {d.fat}
                      </td>
                      <td className="num-col hide-mobile">{d.water.toFixed(1)} L</td>
                      <td className="num-col">{d.adherencePct} %</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </section>
    </div>
  );
}
