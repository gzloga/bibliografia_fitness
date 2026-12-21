import type { AppState, NutritionDayLog } from '../types';

const STORAGE_KEY = 'cuaderno_fitness_v1';
const STATE_VERSION = 1;

export function todayIso(): string {
  const d = new Date();
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

export function shiftIsoDate(iso: string, deltaDays: number): string {
  const [y, m, d] = iso.split('-').map(Number);
  const dt = new Date(y, (m || 1) - 1, (d || 1) + deltaDays);
  const yy = dt.getFullYear();
  const mm = String(dt.getMonth() + 1).padStart(2, '0');
  const dd = String(dt.getDate()).padStart(2, '0');
  return `${yy}-${mm}-${dd}`;
}

export function emptyNutritionDay(date: string): NutritionDayLog {
  return {
    date,
    habits: {},
    dayType: 'training',
    waterLiters: 0,
    freeMealUsed: false,
    entries: [],
    recipeEntries: [],
    manualEntries: [],
  };
}

export function createDefaultState(): AppState {
  return {
    version: STATE_VERSION,
    profile: {
      sex: 'hombre',
      age: 32,
      heightCm: 176,
      somatotype: 'mesomorfo',
      activityLevel: 'moderada',
      goal: 'mantenimiento',
      kbLevel: 'intermedio',
    },
    nutritionMode: 'macros',
    formulaMode: 'plan_rx',
    activePlan: {
      programId: 'barra_libre',
      phaseId: 'bl_fase_1_fuerza',
      week: 1,
      dayIndex: 0,
    },
    workoutDraft: null,
    workoutHistory: [],
    nutritionDays: {},
    recipes: [],
    bodyLogs: [],
    fireTestLogs: [],
    recentFoodIds: [],
  };
}

export function loadState(): AppState {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return createDefaultState();
    const parsed = JSON.parse(raw) as Partial<AppState>;
    const base = createDefaultState();
    return {
      ...base,
      ...parsed,
      profile: {
        ...base.profile,
        ...(parsed.profile ?? {}),
      },
      nutritionDays: parsed.nutritionDays ?? {},
      recipes: Array.isArray(parsed.recipes) ? parsed.recipes : [],
      workoutHistory: Array.isArray(parsed.workoutHistory) ? parsed.workoutHistory : [],
      bodyLogs: Array.isArray(parsed.bodyLogs) ? parsed.bodyLogs : [],
      fireTestLogs: Array.isArray(parsed.fireTestLogs) ? parsed.fireTestLogs : [],
      recentFoodIds: Array.isArray(parsed.recentFoodIds) ? parsed.recentFoodIds : [],
    };
  } catch {
    return createDefaultState();
  }
}

export function saveState(state: AppState): void {
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    // Storage quota or private mode; ignore silently
  }
}

export function exportStateJson(state: AppState): void {
  const blob = new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `cuaderno-fitness-${todayIso()}.json`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export function parseImportedState(text: string): AppState {
  const parsed = JSON.parse(text) as Partial<AppState>;
  if (!parsed || typeof parsed !== 'object' || !parsed.profile) {
    throw new Error('El archivo no tiene el formato esperado de Cuaderno Fitness.');
  }
  const base = createDefaultState();
  return {
    ...base,
    ...parsed,
    version: STATE_VERSION,
    profile: { ...base.profile, ...parsed.profile },
    nutritionDays: parsed.nutritionDays && typeof parsed.nutritionDays === 'object' ? parsed.nutritionDays : {},
    recipes: Array.isArray(parsed.recipes) ? parsed.recipes : [],
    workoutHistory: Array.isArray(parsed.workoutHistory) ? parsed.workoutHistory : [],
    bodyLogs: Array.isArray(parsed.bodyLogs) ? parsed.bodyLogs : [],
    fireTestLogs: Array.isArray(parsed.fireTestLogs) ? parsed.fireTestLogs : [],
    recentFoodIds: Array.isArray(parsed.recentFoodIds) ? parsed.recentFoodIds : [],
  };
}

export function makeId(prefix: string): string {
  return `${prefix}_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 7)}`;
}
