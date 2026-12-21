import { Check, ChevronDown, Plus, Save, Search, Trash2 } from 'lucide-react';
import { useMemo, useState } from 'react';
import { RestTimer } from '../components/RestTimer';
import { estimate1RM, suggestNextLoad } from '../lib/calculations';
import { normalizeText } from '../lib/dataLoader';
import { makeId, todayIso } from '../lib/storage';
import { getBlWeekSlots, getPhaseWeekCount, resolvePlannedWorkout } from '../lib/planResolver';
import type {
  ActivePlan,
  AppCatalog,
  SessionExerciseDraft,
  SetLog,
  WorkoutDraft,
  WorkoutLog,
} from '../types';

interface Props {
  catalog: AppCatalog;
  activePlan: ActivePlan | null;
  draft: WorkoutDraft | null;
  history: WorkoutLog[];
  onChangePlan: (plan: ActivePlan) => void;
  onUpdateDraft: (draft: WorkoutDraft | null) => void;
  onSaveWorkout: (log: WorkoutLog, advanceFromPlan: ActivePlan | null) => void;
  onDeleteWorkout: (id: string) => void;
  onOpenExercise: (exerciseId: string, replaceDraftItemId?: string) => void;
}

function buildSets(count: number, defaultWeight = '', defaultReps = '', defaultDur = ''): SetLog[] {
  const n = Math.max(1, count);
  return Array.from({ length: n }, () => ({
    id: makeId('set'),
    weightKg: defaultWeight,
    reps: defaultReps,
    durationSec: defaultDur,
    side: 'both',
    completed: false,
  }));
}

export function TodayView({
  catalog,
  activePlan,
  draft,
  history,
  onChangePlan,
  onUpdateDraft,
  onSaveWorkout,
  onDeleteWorkout,
  onOpenExercise,
}: Props) {
  const [warmupOpen, setWarmupOpen] = useState(false);
  const [historyOpen, setHistoryOpen] = useState(true);
  const [pickerOpen, setPickerOpen] = useState(false);
  const [pickerQuery, setPickerQuery] = useState('');

  const planned = useMemo(
    () => (activePlan ? resolvePlannedWorkout(activePlan, catalog) : null),
    [activePlan, catalog],
  );

  const filteredExercises = useMemo(() => {
    const q = normalizeText(pickerQuery);
    if (!q) return catalog.exercises.exercises.slice(0, 24);
    return catalog.exercises.exercises
      .filter((ex) => {
        const hay = normalizeText(`${ex.name} ${(ex.aliases ?? []).join(' ')} ${ex.movement_pattern}`);
        return hay.includes(q);
      })
      .slice(0, 30);
  }, [catalog.exercises.exercises, pickerQuery]);

  function loadPlannedSession(targetPlan?: ActivePlan) {
    const plan = targetPlan ?? activePlan;
    if (!plan) return;
    const resolved = resolvePlannedWorkout(plan, catalog);
    if (!resolved) return;
    const exercises: SessionExerciseDraft[] = resolved.exercises.map((item) => {
      const hint = suggestNextLoad(item.exerciseId, history, plan.phaseId);
      const repGuess = item.reps && /^\d+$/.test(item.reps) ? item.reps : '';
      return {
        id: makeId('ex'),
        exerciseId: item.exerciseId,
        targetSets: item.sets,
        targetReps: item.reps,
        targetDurationSec: item.durationSeconds,
        perSide: item.perSide,
        restSeconds: item.restSeconds,
        note: item.note,
        sets: buildSets(
          item.sets,
          hint ? String(hint.suggestedKg) : '',
          repGuess,
          item.durationSeconds ? String(item.durationSeconds) : '',
        ),
      };
    });

    onUpdateDraft({
      mode: 'plan',
      title: resolved.title,
      subtitle: resolved.subtitle,
      planRef: resolved.planRef,
      exercises,
      notes: '',
      startedAt: new Date().toISOString(),
    });
  }

  function startFreeSession() {
    onUpdateDraft({
      mode: 'free',
      title: 'Entrenamiento libre',
      subtitle: todayIso(),
      exercises: [],
      notes: '',
      startedAt: new Date().toISOString(),
    });
    setPickerOpen(true);
  }

  function addExerciseToDraft(exerciseId: string) {
    const ex = catalog.exerciseMap[exerciseId];
    if (!ex) return;
    const hint = suggestNextLoad(exerciseId, history);
    const nextItem: SessionExerciseDraft = {
      id: makeId('ex'),
      exerciseId,
      sets: buildSets(3, hint ? String(hint.suggestedKg) : '', '8', ''),
    };
    if (!draft) {
      onUpdateDraft({
        mode: 'free',
        title: 'Entrenamiento libre',
        subtitle: todayIso(),
        exercises: [nextItem],
        notes: '',
        startedAt: new Date().toISOString(),
      });
    } else {
      onUpdateDraft({ ...draft, exercises: [...draft.exercises, nextItem] });
    }
    setPickerQuery('');
    setPickerOpen(false);
  }

  function updateSet(exDraftId: string, setId: string, patch: Partial<SetLog>) {
    if (!draft) return;
    onUpdateDraft({
      ...draft,
      exercises: draft.exercises.map((ex) =>
        ex.id !== exDraftId
          ? ex
          : { ...ex, sets: ex.sets.map((s) => (s.id === setId ? { ...s, ...patch } : s)) },
      ),
    });
  }

  function addSet(exDraftId: string) {
    if (!draft) return;
    onUpdateDraft({
      ...draft,
      exercises: draft.exercises.map((ex) => {
        if (ex.id !== exDraftId) return ex;
        const last = ex.sets[ex.sets.length - 1];
        return {
          ...ex,
          sets: [
            ...ex.sets,
            {
              id: makeId('set'),
              weightKg: last?.weightKg ?? '',
              reps: last?.reps ?? '',
              durationSec: last?.durationSec ?? '',
              side: last?.side ?? 'both',
              completed: false,
            },
          ],
        };
      }),
    });
  }

  function removeSet(exDraftId: string, setId: string) {
    if (!draft) return;
    onUpdateDraft({
      ...draft,
      exercises: draft.exercises.map((ex) =>
        ex.id !== exDraftId
          ? ex
          : { ...ex, sets: ex.sets.filter((s) => s.id !== setId) },
      ),
    });
  }

  function removeExercise(exDraftId: string) {
    if (!draft) return;
    onUpdateDraft({
      ...draft,
      exercises: draft.exercises.filter((ex) => ex.id !== exDraftId),
    });
  }

  function handleSaveSession() {
    if (!draft) return;
    let totalVolumeKg = 0;
    const loggedExercises = draft.exercises.map((ex) => {
      const name = catalog.exerciseMap[ex.exerciseId]?.name ?? ex.exerciseId;
      const sets = ex.sets.map((s) => {
        const w = Number(s.weightKg) || 0;
        const r = Number(s.reps) || 0;
        const d = Number(s.durationSec) || 0;
        if (s.completed && w > 0 && r > 0) {
          totalVolumeKg += w * r;
        }
        return { weightKg: w, reps: r, durationSec: d, side: s.side, completed: s.completed };
      });
      return { exerciseId: ex.exerciseId, name, sets };
    });

    const log: WorkoutLog = {
      id: makeId('wk'),
      date: todayIso(),
      title: draft.title,
      programId: draft.planRef?.programId,
      phaseId: draft.planRef?.phaseId,
      week: draft.planRef?.week,
      dayIndex: draft.planRef?.dayIndex,
      totalVolumeKg: Math.round(totalVolumeKg),
      notes: draft.notes.trim() || undefined,
      exercises: loggedExercises,
    };

    onSaveWorkout(log, draft.mode === 'plan' ? draft.planRef ?? null : null);
  }

  const blPhase =
    activePlan?.programId === 'barra_libre'
      ? catalog.barraLibre.phases.find((p) => p.id === activePlan.phaseId) ?? catalog.barraLibre.phases[0]
      : null;

  const isTexas =
    activePlan?.programId === 'barra_libre' && activePlan.phaseId === catalog.barraLibre.texas_method.id;

  const blWeekCount = blPhase && !isTexas ? getPhaseWeekCount(blPhase) : 8;
  const blSlots = blPhase && !isTexas ? getBlWeekSlots(blPhase, activePlan?.week ?? 1) : [];

  const kbWeek =
    activePlan?.programId === 'efecto_kettlebell'
      ? catalog.kettlebell.weeks[(activePlan.week ?? 1) - 1] ?? catalog.kettlebell.weeks[0]
      : null;

  return (
    <div className="stack-md">
      <div className="view-header">
        <div>
          <h1>Hoy</h1>
          <p className="view-subtitle">
            Registra la sesión de tu plan activo o abre un entrenamiento libre desde el repositorio.
          </p>
        </div>
        <div className="segmented" role="group" aria-label="Modo de entrenamiento">
          <button
            type="button"
            className="seg-btn"
            aria-pressed={draft?.mode !== 'free'}
            onClick={() => {
              if (!draft || draft.mode === 'free') loadPlannedSession();
            }}
          >
            Plan activo
          </button>
          <button
            type="button"
            className="seg-btn"
            aria-pressed={draft?.mode === 'free'}
            onClick={startFreeSession}
          >
            Sesión libre
          </button>
        </div>
      </div>

      <RestTimer />

      {activePlan && (!draft || draft.mode === 'plan') && (
        <section className="panel panel-tight" aria-label="Selector rápido de sesión del plan">
          <div className="field-grid">
            <div className="field">
              <label htmlFor="today-week">Semana</label>
              <select
                id="today-week"
                className="select"
                value={activePlan.week}
                onChange={(e) => {
                  const next = { ...activePlan, week: Number(e.target.value), dayIndex: 0 };
                  onChangePlan(next);
                  loadPlannedSession(next);
                }}
              >
                {Array.from(
                  {
                    length:
                      activePlan.programId === 'efecto_kettlebell'
                        ? catalog.kettlebell.weeks.length
                        : blWeekCount,
                  },
                  (_, i) => i + 1,
                ).map((w) => (
                  <option key={w} value={w}>
                    Semana {w}
                  </option>
                ))}
              </select>
            </div>

            <div className="field">
              <label htmlFor="today-day">Sesión</label>
              <select
                id="today-day"
                className="select"
                value={activePlan.dayIndex}
                onChange={(e) => {
                  const next = { ...activePlan, dayIndex: Number(e.target.value) };
                  onChangePlan(next);
                  loadPlannedSession(next);
                }}
              >
                {activePlan.programId === 'efecto_kettlebell' && kbWeek
                  ? kbWeek.days.map((d, idx) => (
                      <option key={d.day} value={idx}>
                        {d.name}
                      </option>
                    ))
                  : isTexas
                    ? Object.entries(catalog.barraLibre.texas_method.days).map(([key, s], idx) => (
                        <option key={key} value={idx}>
                          {s.name}
                        </option>
                      ))
                    : blSlots.map((slot, idx) => (
                        <option key={slot.dayKey} value={idx}>
                          {slot.dayLabel} ({slot.sessionCode})
                        </option>
                      ))}
              </select>
            </div>

            <div className="field" style={{ justifyContent: 'flex-end' }}>
              <button type="button" className="btn btn-soft" onClick={() => loadPlannedSession()}>
                {draft?.mode === 'plan' ? 'Recargar sesión' : 'Cargar sesión'}
              </button>
            </div>
          </div>

          {planned && planned.warmupItems.length > 0 && (
            <div>
              <button
                type="button"
                className="disclosure-trigger"
                aria-expanded={warmupOpen}
                onClick={() => setWarmupOpen((v) => !v)}
              >
                <span>Calentamiento sugerido</span>
                <ChevronDown
                  size={18}
                  className={`disclosure-chevron ${warmupOpen ? 'disclosure-chevron-open' : ''}`}
                />
              </button>
              <div className={`disclosure-body ${warmupOpen ? 'disclosure-body-open' : ''}`}>
                <div className="disclosure-inner">
                  <ul className="bullet-list" style={{ paddingTop: '6px' }}>
                    {planned.warmupItems.map((w, i) => (
                      <li key={i}>{w}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}
        </section>
      )}

      <section className="panel" aria-label="Registro de sesión">
        {!draft ? (
          <div className="notice">
            <div>
              <strong>{planned ? planned.title : 'Sin sesión abierta'}</strong>
              <p style={{ color: 'var(--color-muted)', marginTop: '2px' }}>
                {planned
                  ? `${planned.subtitle} (${planned.exercises.length} ejercicios)`
                  : 'Elige un plan o inicia una sesión libre.'}
              </p>
            </div>
            <div className="row-wrap">
              {planned && (
                <button type="button" className="btn" onClick={() => loadPlannedSession()}>
                  Empezar sesión del plan
                </button>
              )}
              <button type="button" className="btn btn-quiet" onClick={startFreeSession}>
                Empezar sesión libre
              </button>
            </div>
          </div>
        ) : (
          <>
            <div className="row-between">
              <div>
                <h2>{draft.title}</h2>
                {draft.subtitle && (
                  <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                    {draft.subtitle}
                  </p>
                )}
              </div>
              <div className="row-wrap">
                <button
                  type="button"
                  className="btn btn-quiet btn-sm"
                  onClick={() => setPickerOpen((v) => !v)}
                >
                  <Plus size={15} />
                  Añadir ejercicio
                </button>
                <button
                  type="button"
                  className="btn btn-danger btn-sm"
                  onClick={() => onUpdateDraft(null)}
                >
                  Descartar
                </button>
              </div>
            </div>

            {pickerOpen && (
              <div className="well">
                <div className="row-between">
                  <div className="search-wrap">
                    <Search size={16} className="search-icon" aria-hidden="true" />
                    <input
                      type="search"
                      className="input search-input"
                      placeholder="Buscar entre los 114 ejercicios…"
                      aria-label="Buscar ejercicio para añadir"
                      value={pickerQuery}
                      onChange={(e) => setPickerQuery(e.target.value)}
                    />
                  </div>
                  <button
                    type="button"
                    className="btn btn-quiet btn-sm"
                    onClick={() => setPickerOpen(false)}
                  >
                    Cerrar
                  </button>
                </div>
                <div className="results-list">
                  {filteredExercises.map((ex) => (
                    <button
                      key={ex.id}
                      type="button"
                      className="result-item"
                      onClick={() => addExerciseToDraft(ex.id)}
                    >
                      <span>{ex.name}</span>
                      <span className="result-meta">{ex.movement_pattern}</span>
                    </button>
                  ))}
                  {filteredExercises.length === 0 && (
                    <p style={{ padding: '12px', fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                      No hay ejercicios que coincidan con «{pickerQuery}».
                    </p>
                  )}
                </div>
              </div>
            )}

            {draft.exercises.length === 0 ? (
              <p className="notice">
                Añade el primer ejercicio para empezar a registrar tus series.
              </p>
            ) : (
              <div className="stack-md">
                {draft.exercises.map((item) => {
                  const exMeta = catalog.exerciseMap[item.exerciseId];
                  const hint = suggestNextLoad(item.exerciseId, history, draft.planRef?.phaseId);
                  const isTimeBased = Boolean(item.targetDurationSec && !item.targetReps);
                  return (
                    <div key={item.id} className="exercise-block">
                      <div className="row-between">
                        <div>
                          <button
                            type="button"
                            className="link-btn"
                            onClick={() => onOpenExercise(item.exerciseId, item.id)}
                          >
                            {exMeta?.name ?? item.exerciseId}
                          </button>
                          <div
                            className="row-wrap"
                            style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)', marginTop: '2px' }}
                          >
                            {item.targetReps && (
                              <span>
                                Objetivo: {item.targetSets ?? item.sets.length} × {item.targetReps}
                                {item.perSide ? ' por lado' : ''}
                              </span>
                            )}
                            {item.targetDurationSec && (
                              <span>Objetivo: {item.targetDurationSec} s</span>
                            )}
                            {hint && <span className="chip chip-ok">{hint.reason}</span>}
                          </div>
                          {item.note && (
                            <p style={{ fontSize: 'var(--text-xs)', color: 'var(--color-ink-2)', marginTop: '4px' }}>
                              {item.note}
                            </p>
                          )}
                        </div>
                        <button
                          type="button"
                          className="icon-btn"
                          aria-label={`Quitar ${exMeta?.name ?? item.exerciseId}`}
                          onClick={() => removeExercise(item.id)}
                        >
                          <Trash2 size={15} />
                        </button>
                      </div>

                      <div className="set-row set-row-header" aria-hidden="true">
                        <span style={{ textAlign: 'center' }}>#</span>
                        <span>Peso (kg)</span>
                        <span>{isTimeBased ? 'Segundos' : 'Reps'}</span>
                        <span>Lado</span>
                        <span style={{ textAlign: 'center' }}>OK</span>
                        <span />
                      </div>

                      {item.sets.map((s, idx) => (
                        <div key={s.id} className="set-row">
                          <span className="set-index">{idx + 1}</span>
                          <input
                            type="number"
                            step="0.5"
                            min="0"
                            inputMode="decimal"
                            className="input input-compact"
                            aria-label={`Peso serie ${idx + 1} de ${exMeta?.name ?? item.exerciseId}`}
                            value={s.weightKg}
                            placeholder="0"
                            onChange={(e) => updateSet(item.id, s.id, { weightKg: e.target.value })}
                          />
                          <input
                            type="number"
                            min="0"
                            inputMode="numeric"
                            className="input input-compact"
                            aria-label={`${isTimeBased ? 'Segundos' : 'Repeticiones'} serie ${idx + 1}`}
                            value={isTimeBased ? s.durationSec : s.reps}
                            placeholder="0"
                            onChange={(e) =>
                              updateSet(
                                item.id,
                                s.id,
                                isTimeBased ? { durationSec: e.target.value } : { reps: e.target.value },
                              )
                            }
                          />
                          <button
                            type="button"
                            className="btn btn-quiet btn-sm"
                            style={{ padding: '0 8px', minHeight: '36px' }}
                            title="Cambiar lado"
                            onClick={() =>
                              updateSet(item.id, s.id, {
                                side: s.side === 'both' ? 'left' : s.side === 'left' ? 'right' : 'both',
                              })
                            }
                          >
                            {s.side === 'both' ? 'Ambos' : s.side === 'left' ? 'Izq' : 'Der'}
                          </button>
                          <button
                            type="button"
                            className="check-btn"
                            aria-pressed={s.completed}
                            aria-label={`Marcar serie ${idx + 1} completada`}
                            onClick={() => updateSet(item.id, s.id, { completed: !s.completed })}
                          >
                            <Check size={16} />
                          </button>
                          <button
                            type="button"
                            className="icon-btn"
                            aria-label={`Eliminar serie ${idx + 1}`}
                            onClick={() => removeSet(item.id, s.id)}
                          >
                            <Trash2 size={14} />
                          </button>
                        </div>
                      ))}

                      <div>
                        <button
                          type="button"
                          className="btn btn-quiet btn-sm"
                          onClick={() => addSet(item.id)}
                        >
                          <Plus size={14} />
                          Añadir serie
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}

            <hr className="divider" />

            <div className="field">
              <label htmlFor="session-notes">Notas de la sesión</label>
              <textarea
                id="session-notes"
                className="textarea"
                placeholder="Sensaciones, fatiga, técnica…"
                value={draft.notes}
                onChange={(e) => onUpdateDraft({ ...draft, notes: e.target.value })}
              />
            </div>

            <div className="row-between">
              <span style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                {draft.mode === 'plan'
                  ? 'Al guardar, el plan avanzará al siguiente día.'
                  : 'La sesión se guardará en tu historial local.'}
              </span>
              <button
                type="button"
                className="btn"
                disabled={draft.exercises.length === 0}
                onClick={handleSaveSession}
              >
                <Save size={16} />
                {draft.mode === 'plan' ? 'Guardar y avanzar' : 'Guardar sesión'}
              </button>
            </div>
          </>
        )}
      </section>

      <section className="panel panel-tight" aria-label="Historial de entrenamientos">
        <button
          type="button"
          className="disclosure-trigger"
          aria-expanded={historyOpen}
          onClick={() => setHistoryOpen((v) => !v)}
        >
          <span>Historial reciente ({history.length})</span>
          <ChevronDown
            size={18}
            className={`disclosure-chevron ${historyOpen ? 'disclosure-chevron-open' : ''}`}
          />
        </button>
        <div className={`disclosure-body ${historyOpen ? 'disclosure-body-open' : ''}`}>
          <div className="disclosure-inner">
            {history.length === 0 ? (
              <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)', paddingTop: '8px' }}>
                Todavía no hay sesiones guardadas.
              </p>
            ) : (
              <div className="table-wrap" style={{ paddingTop: '8px' }}>
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Fecha</th>
                      <th>Sesión</th>
                      <th className="num-col">Volumen</th>
                      <th className="num-col hide-mobile">Mejor 1RM est.</th>
                      <th />
                    </tr>
                  </thead>
                  <tbody>
                    {history.slice(0, 12).map((log) => {
                      let top1Rm = 0;
                      let topName = '';
                      for (const ex of log.exercises) {
                        for (const s of ex.sets) {
                          if (s.completed && s.weightKg > 0 && s.reps > 0) {
                            const est = estimate1RM(s.weightKg, s.reps).epley;
                            if (est > top1Rm) {
                              top1Rm = est;
                              topName = ex.name;
                            }
                          }
                        }
                      }
                      return (
                        <tr key={log.id}>
                          <td className="mono">{log.date}</td>
                          <td>
                            <strong>{log.title}</strong>
                            <div style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                              {log.exercises.length} ejercicios
                            </div>
                          </td>
                          <td className="num-col">{log.totalVolumeKg} kg</td>
                          <td className="num-col hide-mobile">
                            {top1Rm > 0 ? `${top1Rm} kg (${topName.split(' ')[0]})` : 'n/d'}
                          </td>
                          <td style={{ textAlign: 'right' }}>
                            <button
                              type="button"
                              className="icon-btn"
                              aria-label={`Eliminar sesión ${log.title}`}
                              onClick={() => onDeleteWorkout(log.id)}
                            >
                              <Trash2 size={14} />
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      </section>
    </div>
  );
}
