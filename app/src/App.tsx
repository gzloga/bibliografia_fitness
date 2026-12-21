import {
  Apple,
  BookOpen,
  CalendarRange,
  Dumbbell,
  TrendingUp,
  UserCircle2,
} from 'lucide-react';
import { useEffect, useState } from 'react';
import { ExerciseDetailDialog } from './components/ExerciseDetailDialog';
import { ProfileModal } from './components/ProfileModal';
import { loadCatalog } from './lib/dataLoader';
import { advancePlan } from './lib/planResolver';
import { loadState, makeId, saveState, todayIso } from './lib/storage';
import type {
  ActivePlan,
  AppCatalog,
  AppState,
  TabId,
  WorkoutLog,
} from './types';
import { ExercisesView } from './views/ExercisesView';
import { NutritionView } from './views/NutritionView';
import { PlansView } from './views/PlansView';
import { ProgressView } from './views/ProgressView';
import { TodayView } from './views/TodayView';

const TABS: Array<{ id: TabId; label: string; icon: typeof Dumbbell }> = [
  { id: 'hoy', label: 'Hoy', icon: Dumbbell },
  { id: 'planes', label: 'Planes', icon: CalendarRange },
  { id: 'ejercicios', label: 'Ejercicios', icon: BookOpen },
  { id: 'nutricion', label: 'Nutrición', icon: Apple },
  { id: 'progreso', label: 'Progreso', icon: TrendingUp },
];

function readTabFromHash(): TabId {
  const h = window.location.hash.replace('#', '').toLowerCase();
  if (h === 'planes' || h === 'ejercicios' || h === 'nutricion' || h === 'progreso' || h === 'hoy') {
    return h;
  }
  return 'hoy';
}

export function App() {
  const [tab, setTab] = useState<TabId>(readTabFromHash);
  const [catalog, setCatalog] = useState<AppCatalog | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [state, setState] = useState<AppState>(() => loadState());
  const [profileOpen, setProfileOpen] = useState(false);
  const [openExerciseId, setOpenExerciseId] = useState<string | null>(null);
  const [replaceDraftItemId, setReplaceDraftItemId] = useState<string | undefined>(undefined);
  const [toast, setToast] = useState<{ message: string; undo?: () => void } | null>(null);

  useEffect(() => {
    saveState(state);
  }, [state]);

  useEffect(() => {
    const onHash = () => setTab(readTabFromHash());
    window.addEventListener('hashchange', onHash);
    return () => window.removeEventListener('hashchange', onHash);
  }, []);

  useEffect(() => {
    let cancelled = false;
    setError(null);
    loadCatalog()
      .then((data) => {
        if (!cancelled) setCatalog(data);
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof Error ? err.message : 'Error cargando datos.');
      });
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    if (!toast) return;
    const t = window.setTimeout(() => setToast(null), 4500);
    return () => window.clearTimeout(t);
  }, [toast]);

  function navigate(nextTab: TabId) {
    setTab(nextTab);
    window.location.hash = nextTab;
  }

  function showToast(message: string, undo?: () => void) {
    setToast({ message, undo });
  }

  function handleActivatePlan(plan: ActivePlan) {
    setState((prev) => ({
      ...prev,
      activePlan: plan,
      workoutDraft: null,
    }));
    navigate('hoy');
    showToast('Plan activado en Hoy.');
  }

  function handleAddExerciseToToday(exerciseId: string) {
    if (!catalog) return;
    const ex = catalog.exerciseMap[exerciseId];
    if (!ex) return;
    setState((prev) => {
      const nextItem = {
        id: makeId('ex'),
        exerciseId,
        sets: [
          { id: makeId('set'), weightKg: '', reps: '8', durationSec: '', side: 'both' as const, completed: false },
          { id: makeId('set'), weightKg: '', reps: '8', durationSec: '', side: 'both' as const, completed: false },
          { id: makeId('set'), weightKg: '', reps: '8', durationSec: '', side: 'both' as const, completed: false },
        ],
      };
      if (!prev.workoutDraft) {
        return {
          ...prev,
          workoutDraft: {
            mode: 'free',
            title: 'Entrenamiento libre',
            subtitle: todayIso(),
            exercises: [nextItem],
            notes: '',
            startedAt: new Date().toISOString(),
          },
        };
      }
      return {
        ...prev,
        workoutDraft: {
          ...prev.workoutDraft,
          exercises: [...prev.workoutDraft.exercises, nextItem],
        },
      };
    });
    showToast(`Añadido a Hoy: ${ex.name}`);
  }

  function handleReplaceInToday(newExerciseId: string) {
    if (!replaceDraftItemId) return;
    setState((prev) => {
      if (!prev.workoutDraft) return prev;
      return {
        ...prev,
        workoutDraft: {
          ...prev.workoutDraft,
          exercises: prev.workoutDraft.exercises.map((item) =>
            item.id === replaceDraftItemId ? { ...item, exerciseId: newExerciseId } : item,
          ),
        },
      };
    });
    setOpenExerciseId(null);
    setReplaceDraftItemId(undefined);
    showToast('Ejercicio sustituido en la sesión.');
  }

  function handleSaveWorkout(log: WorkoutLog, advanceFromPlan: ActivePlan | null) {
    setState((prev) => ({
      ...prev,
      workoutHistory: [log, ...prev.workoutHistory],
      workoutDraft: null,
      activePlan:
        advanceFromPlan && catalog ? advancePlan(advanceFromPlan, catalog) : prev.activePlan,
    }));
    showToast(
      advanceFromPlan
        ? 'Sesión guardada. Siguiente día del plan listo.'
        : 'Sesión guardada en el historial.',
    );
  }

  function handleDeleteWorkout(id: string) {
    const removed = state.workoutHistory.find((w) => w.id === id);
    if (!removed) return;
    setState((prev) => ({
      ...prev,
      workoutHistory: prev.workoutHistory.filter((w) => w.id !== id),
    }));
    showToast('Sesión eliminada.', () => {
      setState((prev) => ({
        ...prev,
        workoutHistory: [removed, ...prev.workoutHistory].sort((a, b) =>
          a.date < b.date ? 1 : -1,
        ),
      }));
    });
  }

  const openExercise =
    catalog && openExerciseId ? catalog.exerciseMap[openExerciseId] ?? null : null;

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-inner">
          <div className="brand">
            <div className="brand-mark" aria-hidden="true">
              <Dumbbell size={16} />
            </div>
            <span className="brand-title">Cuaderno Fitness</span>
          </div>

          <nav className="desktop-nav" aria-label="Navegación principal">
            {TABS.map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                type="button"
                className="nav-tab"
                aria-current={tab === id ? 'page' : undefined}
                onClick={() => navigate(id)}
              >
                <Icon size={16} aria-hidden="true" />
                <span>{label}</span>
              </button>
            ))}
          </nav>

          <button
            type="button"
            className="btn btn-quiet btn-sm"
            onClick={() => setProfileOpen(true)}
          >
            <UserCircle2 size={16} aria-hidden="true" />
            <span className="hide-mobile">Perfil y copia</span>
          </button>
        </div>
      </header>

      <main className="main-content">
        {error ? (
          <div className="notice notice-error" role="alert">
            <span>{error}</span>
            <button type="button" className="btn btn-quiet btn-sm" onClick={() => window.location.reload()}>
              Reintentar
            </button>
          </div>
        ) : !catalog ? (
          <div className="stack-md" aria-label="Cargando datos">
            <div className="skeleton" style={{ width: '180px', height: '28px' }} />
            <div className="skeleton skeleton-lg" />
            <div className="skeleton skeleton-lg" />
          </div>
        ) : (
          <>
            {tab === 'hoy' && (
              <TodayView
                catalog={catalog}
                activePlan={state.activePlan}
                draft={state.workoutDraft}
                history={state.workoutHistory}
                onChangePlan={(plan) => setState((prev) => ({ ...prev, activePlan: plan }))}
                onUpdateDraft={(draft) => setState((prev) => ({ ...prev, workoutDraft: draft }))}
                onSaveWorkout={handleSaveWorkout}
                onDeleteWorkout={handleDeleteWorkout}
                onOpenExercise={(id, replaceId) => {
                  setOpenExerciseId(id);
                  setReplaceDraftItemId(replaceId);
                }}
              />
            )}

            {tab === 'planes' && (
              <PlansView
                catalog={catalog}
                activePlan={state.activePlan}
                history={state.workoutHistory}
                bodyLogs={state.bodyLogs}
                sex={state.profile.sex}
                fireTestLogs={state.fireTestLogs}
                onActivatePlan={handleActivatePlan}
                onAddFireTestLog={(entry) =>
                  setState((prev) => ({
                    ...prev,
                    fireTestLogs: [entry, ...prev.fireTestLogs],
                  }))
                }
                onOpenExercise={(id) => {
                  setOpenExerciseId(id);
                  setReplaceDraftItemId(undefined);
                }}
              />
            )}

            {tab === 'ejercicios' && (
              <ExercisesView
                catalog={catalog}
                onOpenExercise={(id) => {
                  setOpenExerciseId(id);
                  setReplaceDraftItemId(undefined);
                }}
                onAddToToday={handleAddExerciseToToday}
              />
            )}

            {tab === 'nutricion' && (
              <NutritionView
                catalog={catalog}
                profile={state.profile}
                nutritionMode={state.nutritionMode}
                formulaMode={state.formulaMode}
                customTargets={state.customTargets}
                nutritionDays={state.nutritionDays}
                recipes={state.recipes}
                bodyLogs={state.bodyLogs}
                recentFoodIds={state.recentFoodIds}
                onUpdateProfile={(profile) => setState((prev) => ({ ...prev, profile }))}
                onChangeMode={(nutritionMode) => setState((prev) => ({ ...prev, nutritionMode }))}
                onChangeFormula={(formulaMode) => setState((prev) => ({ ...prev, formulaMode }))}
                onUpdateCustomTargets={(customTargets) =>
                  setState((prev) => ({ ...prev, customTargets }))
                }
                onUpdateDay={(date, dayLog) =>
                  setState((prev) => ({
                    ...prev,
                    nutritionDays: { ...prev.nutritionDays, [date]: dayLog },
                  }))
                }
                onSaveRecipe={(recipe) => {
                  setState((prev) => {
                    const exists = prev.recipes.some((r) => r.id === recipe.id);
                    return {
                      ...prev,
                      recipes: exists
                        ? prev.recipes.map((r) => (r.id === recipe.id ? recipe : r))
                        : [recipe, ...prev.recipes],
                    };
                  });
                  showToast(`Receta guardada: ${recipe.name}`);
                }}
                onDeleteRecipe={(recipeId) => {
                  setState((prev) => ({
                    ...prev,
                    recipes: prev.recipes.filter((r) => r.id !== recipeId),
                  }));
                  showToast('Receta eliminada.');
                }}
                onAddRecentFood={(foodId) =>
                  setState((prev) => ({
                    ...prev,
                    recentFoodIds: [foodId, ...prev.recentFoodIds.filter((x) => x !== foodId)].slice(
                      0,
                      12,
                    ),
                  }))
                }
                onGoToProgress={() => navigate('progreso')}
              />
            )}

            {tab === 'progreso' && (
              <ProgressView
                catalog={catalog}
                profile={state.profile}
                formulaMode={state.formulaMode}
                customTargets={state.customTargets}
                workoutHistory={state.workoutHistory}
                nutritionDays={state.nutritionDays}
                recipes={state.recipes}
                bodyLogs={state.bodyLogs}
                fireTestLogs={state.fireTestLogs}
                onAddBodyLog={(log) => {
                  setState((prev) => ({
                    ...prev,
                    bodyLogs: [...prev.bodyLogs, log],
                  }));
                  showToast('Medición guardada.');
                }}
                onDeleteBodyLog={(id) => {
                  setState((prev) => ({
                    ...prev,
                    bodyLogs: prev.bodyLogs.filter((b) => b.id !== id),
                  }));
                  showToast('Medición eliminada.');
                }}
              />
            )}
          </>
        )}
      </main>

      <footer className="app-footer">
        <span>Datos guardados en este navegador (local-first).</span>
        <span>
          Fuente nutricional: AESAN/BEDCA Base de Datos Española de Composición de Alimentos v1.0 (2010).
        </span>
      </footer>

      <nav className="bottom-nav" aria-label="Navegación móvil">
        <div className="bottom-nav-grid">
          {TABS.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              type="button"
              className="bottom-tab"
              aria-current={tab === id ? 'page' : undefined}
              onClick={() => navigate(id)}
            >
              <Icon size={18} aria-hidden="true" />
              <span>{label}</span>
            </button>
          ))}
        </div>
      </nav>

      {catalog && (
        <ExerciseDetailDialog
          exercise={openExercise}
          catalog={catalog}
          onClose={() => {
            setOpenExerciseId(null);
            setReplaceDraftItemId(undefined);
          }}
          onSelectVariant={(vid) => setOpenExerciseId(vid)}
          onAddToToday={handleAddExerciseToToday}
          onReplaceInToday={replaceDraftItemId ? handleReplaceInToday : undefined}
        />
      )}

      <ProfileModal
        open={profileOpen}
        state={state}
        onClose={() => setProfileOpen(false)}
        onUpdateProfile={(profile) => {
          setState((prev) => ({ ...prev, profile }));
          showToast('Perfil actualizado.');
        }}
        onImportState={(imported) => {
          setState(imported);
          showToast('Copia de seguridad restaurada.');
        }}
      />

      {toast && (
        <div className="toast" role="status" aria-live="polite">
          <span>{toast.message}</span>
          {toast.undo && (
            <button
              type="button"
              className="toast-undo"
              onClick={() => {
                toast.undo?.();
                setToast(null);
              }}
            >
              Deshacer
            </button>
          )}
        </div>
      )}
    </div>
  );
}
