import { ChevronDown, Play } from 'lucide-react';
import { useState } from 'react';
import { best1RMForExercise, getLatestBody } from '../lib/calculations';
import { makeId, todayIso } from '../lib/storage';
import type { ActivePlan, AppCatalog, BodyLog, FireTestLog, WorkoutLog } from '../types';

interface Props {
  catalog: AppCatalog;
  activePlan: ActivePlan | null;
  history: WorkoutLog[];
  bodyLogs: BodyLog[];
  sex: 'hombre' | 'mujer';
  fireTestLogs: FireTestLog[];
  onActivatePlan: (plan: ActivePlan) => void;
  onAddFireTestLog: (entry: FireTestLog) => void;
  onOpenExercise: (exerciseId: string) => void;
}

export function PlansView({
  catalog,
  activePlan,
  history,
  bodyLogs,
  sex,
  fireTestLogs,
  onActivatePlan,
  onAddFireTestLog,
  onOpenExercise,
}: Props) {
  const [selectedBook, setSelectedBook] = useState<'barra_libre' | 'efecto_kettlebell'>(
    activePlan?.programId ?? 'barra_libre',
  );
  const [kbWeekNum, setKbWeekNum] = useState<number>(
    activePlan?.programId === 'efecto_kettlebell' ? activePlan.week : 1,
  );
  const [scalingOpen, setScalingOpen] = useState(false);
  const [testId, setTestId] = useState(catalog.kettlebell.fire_tests[0]?.id ?? 'test_aprendiz');
  const [testWeight, setTestWeight] = useState(sex === 'hombre' ? '16' : '8');
  const [testResult, setTestResult] = useState('');
  const [testPassed, setTestPassed] = useState(false);

  const latestBody = getLatestBody(bodyLogs);
  const refWeight = latestBody?.weightKg ?? (sex === 'hombre' ? 75 : 62);

  const bl = catalog.barraLibre;
  const kb = catalog.kettlebell;
  const selectedKbWeek = kb.weeks.find((w) => w.week === kbWeekNum) ?? kb.weeks[0];

  function handleSaveFireTest(e: React.FormEvent) {
    e.preventDefault();
    if (!testResult.trim()) return;
    onAddFireTestLog({
      id: makeId('ft'),
      testId,
      date: todayIso(),
      kbWeightKg: Number(testWeight) || 0,
      result: testResult.trim(),
      passed: testPassed,
    });
    setTestResult('');
  }

  return (
    <div className="stack-md">
      <div className="view-header">
        <div>
          <h1>Planes</h1>
          <p className="view-subtitle">
            Elige un programa estructurado de Barra Libre o Efecto Kettlebell para cargar en Hoy.
          </p>
        </div>
        <div className="segmented" role="group" aria-label="Programa">
          <button
            type="button"
            className="seg-btn"
            aria-pressed={selectedBook === 'barra_libre'}
            onClick={() => setSelectedBook('barra_libre')}
          >
            Barra Libre
          </button>
          <button
            type="button"
            className="seg-btn"
            aria-pressed={selectedBook === 'efecto_kettlebell'}
            onClick={() => setSelectedBook('efecto_kettlebell')}
          >
            Efecto Kettlebell
          </button>
        </div>
      </div>

      {selectedBook === 'barra_libre' ? (
        <div className="stack-md">
          <div className="plan-grid">
            {bl.phases.map((phase) => {
              const isActive =
                activePlan?.programId === 'barra_libre' && activePlan.phaseId === phase.id;
              return (
                <article key={phase.id} className="panel panel-tight">
                  <div className="row-between">
                    <h2>{phase.name}</h2>
                    {isActive && <span className="chip chip-ok">Activo</span>}
                  </div>
                  <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                    {phase.duration_weeks_default} semanas por defecto ({phase.type})
                  </p>
                  {phase.periodization && (
                    <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-ink-2)' }}>
                      Periodización: {phase.periodization}
                    </p>
                  )}
                  <div className="row-wrap">
                    {Object.values(phase.sessions).map((s) => (
                      <span key={s.name} className="chip">
                        {s.name}
                      </span>
                    ))}
                  </div>
                  {phase.nutrition_summary && (
                    <div style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                      {typeof phase.nutrition_summary === 'string' ? (
                        <p>{phase.nutrition_summary}</p>
                      ) : (
                        <ul className="bullet-list" style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                          {phase.nutrition_summary.daily_calories_formula && (
                            <li>Calorías: {phase.nutrition_summary.daily_calories_formula}</li>
                          )}
                          {phase.nutrition_summary.weekly_refeed_day && (
                            <li>Recarga: {phase.nutrition_summary.weekly_refeed_day}</li>
                          )}
                          {phase.nutrition_summary.intermittent_fasting_option && (
                            <li>Ayuno: {phase.nutrition_summary.intermittent_fasting_option}</li>
                          )}
                        </ul>
                      )}
                    </div>
                  )}
                  <div style={{ marginTop: 'auto', paddingTop: '8px' }}>
                    <button
                      type="button"
                      className={isActive ? 'btn btn-soft' : 'btn'}
                      onClick={() =>
                        onActivatePlan({
                          programId: 'barra_libre',
                          phaseId: phase.id,
                          week: 1,
                          dayIndex: 0,
                        })
                      }
                    >
                      <Play size={15} />
                      {isActive ? 'Continuar fase' : 'Activar fase'}
                    </button>
                  </div>
                </article>
              );
            })}

            <article className="panel panel-tight">
              <div className="row-between">
                <h2>Método Texas</h2>
                {activePlan?.programId === 'barra_libre' &&
                  activePlan.phaseId === bl.texas_method.id && (
                    <span className="chip chip-ok">Activo</span>
                  )}
              </div>
              <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                3 días (Volumen, Recuperación, Intensidad) para intermedios.
              </p>
              <p style={{ fontSize: 'var(--text-xs)', color: 'var(--color-ink-2)' }}>
                {bl.texas_method.prerequisite}
              </p>
              <div style={{ marginTop: 'auto', paddingTop: '8px' }}>
                <button
                  type="button"
                  className="btn"
                  onClick={() =>
                    onActivatePlan({
                      programId: 'barra_libre',
                      phaseId: bl.texas_method.id,
                      week: 1,
                      dayIndex: 0,
                    })
                  }
                >
                  <Play size={15} />
                  Activar Método Texas
                </button>
              </div>
            </article>
          </div>

          <section className="panel" aria-label="Estándares de fuerza">
            <div>
              <h2>Estándares de fuerza (novato a intermedio)</h2>
              <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                Calculados sobre tu último peso ({refWeight} kg).
                {!latestBody && ' Registra tu peso en Nutrición para personalizarlo.'}
              </p>
            </div>
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Ejercicio</th>
                    <th className="num-col">Ratio</th>
                    <th className="num-col">Objetivo 1RM</th>
                    <th className="num-col">Tu mejor 1RM est.</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(bl.strength_standards.novice_to_intermediate_1rm_ratios).map(
                    ([eid, ratio]) => {
                      const target = Math.round(refWeight * ratio * 2) / 2;
                      const best = best1RMForExercise(eid, history);
                      const reached = best >= target && best > 0;
                      return (
                        <tr key={eid}>
                          <td>
                            <button
                              type="button"
                              className="link-btn"
                              style={{ fontSize: 'var(--text-sm)' }}
                              onClick={() => onOpenExercise(eid)}
                            >
                              {catalog.exerciseMap[eid]?.name ?? eid}
                            </button>
                          </td>
                          <td className="num-col">{ratio}×</td>
                          <td className="num-col">{target} kg</td>
                          <td className="num-col">
                            {best > 0 ? (
                              <span className={reached ? 'chip chip-ok' : 'chip'}>
                                {best} kg
                              </span>
                            ) : (
                              'Sin registros'
                            )}
                          </td>
                        </tr>
                      );
                    },
                  )}
                </tbody>
              </table>
            </div>
            <p style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
              {bl.one_rm_estimation.safety_note}
            </p>
          </section>
        </div>
      ) : (
        <div className="stack-md">
          <section className="panel panel-tight">
            <div className="row-between">
              <div>
                <h2>Efecto Kettlebell (10 semanas)</h2>
                <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                  {kb.recommended_schedule}
                </p>
              </div>
              <button
                type="button"
                className="btn"
                onClick={() =>
                  onActivatePlan({
                    programId: 'efecto_kettlebell',
                    week: kbWeekNum,
                    dayIndex: 0,
                  })
                }
              >
                <Play size={15} />
                Activar semana {kbWeekNum}
              </button>
            </div>

            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Peso inicial recomendado ({sex})</th>
                    <th className="num-col">Baja condición</th>
                    <th className="num-col">Normal</th>
                    <th className="num-col">Fuerte</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>Kettlebell de partida</td>
                    <td className="num-col">{kb.recommended_weights_kg[sex].baja_condicion} kg</td>
                    <td className="num-col">{kb.recommended_weights_kg[sex].normal} kg</td>
                    <td className="num-col">{kb.recommended_weights_kg[sex].fuerte} kg</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </section>

          <section className="panel">
            <div className="row-between">
              <h2>Mapa de semanas y días</h2>
              <div className="row-wrap">
                {kb.weeks.map((w) => (
                  <button
                    key={w.week}
                    type="button"
                    className={`btn btn-sm ${kbWeekNum === w.week ? 'btn-soft' : 'btn-quiet'}`}
                    onClick={() => setKbWeekNum(w.week)}
                  >
                    S{w.week}
                  </button>
                ))}
              </div>
            </div>

            {selectedKbWeek && (
              <>
                <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                  {kb.blocks.find((b) => b.id === selectedKbWeek.block)?.name}:{' '}
                  {kb.blocks.find((b) => b.id === selectedKbWeek.block)?.focus}
                </p>
                <div className="week-strip">
                  {selectedKbWeek.days.map((day, idx) => {
                    const isCurrent =
                      activePlan?.programId === 'efecto_kettlebell' &&
                      activePlan.week === selectedKbWeek.week &&
                      activePlan.dayIndex === idx;
                    return (
                      <button
                        key={day.day}
                        type="button"
                        className={`day-btn ${isCurrent ? 'day-btn-active' : ''}`}
                        onClick={() =>
                          onActivatePlan({
                            programId: 'efecto_kettlebell',
                            week: selectedKbWeek.week,
                            dayIndex: idx,
                          })
                        }
                      >
                        <strong>{day.name}</strong>
                        <span style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                          {day.items.length} ejercicios
                        </span>
                        {day.format && <span className="chip">{day.format}</span>}
                      </button>
                    );
                  })}
                </div>
              </>
            )}
          </section>

          <section className="panel panel-tight">
            <button
              type="button"
              className="disclosure-trigger"
              aria-expanded={scalingOpen}
              onClick={() => setScalingOpen((v) => !v)}
            >
              <span>Matriz de escalado</span>
              <ChevronDown
                size={18}
                className={`disclosure-chevron ${scalingOpen ? 'disclosure-chevron-open' : ''}`}
              />
            </button>
            <div className={`disclosure-body ${scalingOpen ? 'disclosure-body-open' : ''}`}>
              <div className="disclosure-inner">
                <div className="table-wrap" style={{ paddingTop: '8px' }}>
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Ejercicio base</th>
                        <th>Más fácil</th>
                        <th>Más difícil</th>
                        <th className="hide-mobile">Opciones</th>
                      </tr>
                    </thead>
                    <tbody>
                      {kb.scaling_matrix.map((row) => (
                        <tr key={row.exercise_id}>
                          <td>
                            <button
                              type="button"
                              className="link-btn"
                              style={{ fontSize: 'var(--text-sm)' }}
                              onClick={() => onOpenExercise(row.exercise_id)}
                            >
                              {catalog.exerciseMap[row.exercise_id]?.name ?? row.exercise_id}
                            </button>
                          </td>
                          <td>
                            {row.easier ? catalog.exerciseMap[row.easier]?.name ?? row.easier : 'n/a'}
                          </td>
                          <td>
                            {row.harder ? catalog.exerciseMap[row.harder]?.name ?? row.harder : 'n/a'}
                          </td>
                          <td className="hide-mobile">
                            <div className="row-wrap">
                              {row.bodyweight && <span className="chip">Corporal</span>}
                              {row.double_kb && <span className="chip">Doble KB</span>}
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </section>

          <section className="panel">
            <h2>Pruebas de fuego</h2>
            <div className="plan-grid">
              {kb.fire_tests.map((ft) => (
                <div key={ft.id} className="well">
                  <h3>{ft.name}</h3>
                  <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-ink-2)' }}>{ft.goal}</p>
                  {ft.min_weight_kg && (
                    <span className="chip">
                      Peso mínimo ({sex}): {ft.min_weight_kg[sex]} kg
                    </span>
                  )}
                </div>
              ))}
            </div>

            <hr className="divider" />

            <form className="field-grid" onSubmit={handleSaveFireTest}>
              <div className="field">
                <label htmlFor="ft-select">Prueba</label>
                <select
                  id="ft-select"
                  className="select"
                  value={testId}
                  onChange={(e) => setTestId(e.target.value)}
                >
                  {kb.fire_tests.map((ft) => (
                    <option key={ft.id} value={ft.id}>
                      {ft.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="field">
                <label htmlFor="ft-weight">Peso KB (kg)</label>
                <input
                  id="ft-weight"
                  type="number"
                  step="1"
                  className="input mono"
                  value={testWeight}
                  onChange={(e) => setTestWeight(e.target.value)}
                />
              </div>
              <div className="field">
                <label htmlFor="ft-result">Resultado</label>
                <input
                  id="ft-result"
                  type="text"
                  className="input"
                  placeholder="Ej. 100 swings en 4:38"
                  value={testResult}
                  onChange={(e) => setTestResult(e.target.value)}
                />
              </div>
              <div className="field" style={{ justifyContent: 'flex-end' }}>
                <label className="row-wrap" style={{ cursor: 'pointer', minHeight: '40px' }}>
                  <input
                    type="checkbox"
                    checked={testPassed}
                    onChange={(e) => setTestPassed(e.target.checked)}
                    style={{ width: '18px', height: '18px', accentColor: 'var(--color-accent)' }}
                  />
                  <span>Superada</span>
                </label>
              </div>
              <div className="field" style={{ justifyContent: 'flex-end' }}>
                <button type="submit" className="btn">
                  Registrar intento
                </button>
              </div>
            </form>

            {fireTestLogs.length > 0 && (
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
                    {fireTestLogs.slice(0, 10).map((entry) => (
                      <tr key={entry.id}>
                        <td className="mono">{entry.date}</td>
                        <td>{kb.fire_tests.find((f) => f.id === entry.testId)?.name ?? entry.testId}</td>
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
            )}
          </section>
        </div>
      )}
    </div>
  );
}
