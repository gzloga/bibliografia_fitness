import type {
  AppCatalog,
  BarraLibreProgram,
  BedcaDataset,
  BedcaFood,
  BodyTrackingData,
  Exercise,
  ExercisesDataset,
  KettlebellProgram,
  NutritionData,
} from '../types';

async function fetchJson<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) {
    throw new Error(`No se pudo cargar ${url} (${res.status})`);
  }
  return (await res.json()) as T;
}

export async function loadCatalog(): Promise<AppCatalog> {
  const [exercises, barraLibre, kettlebell, nutrition, bodyTracking, bedca] = await Promise.all([
    fetchJson<ExercisesDataset>('./data/exercises.json'),
    fetchJson<BarraLibreProgram>('./data/programs/barra_libre.json'),
    fetchJson<KettlebellProgram>('./data/programs/efecto_kettlebell.json'),
    fetchJson<NutritionData>('./data/nutrition.json'),
    fetchJson<BodyTrackingData>('./data/body_tracking.json'),
    fetchJson<BedcaDataset>('./data/foods_bedca.json'),
  ]);

  const exerciseMap: Record<string, Exercise> = {};
  for (const ex of exercises.exercises) {
    exerciseMap[ex.id] = ex;
  }

  const foodMap: Record<number, BedcaFood> = {};
  for (const f of bedca.foods) {
    foodMap[f.id] = f;
  }

  return {
    exercises,
    exerciseMap,
    barraLibre,
    kettlebell,
    nutrition,
    bodyTracking,
    bedca,
    foodMap,
  };
}

export function mediaUrl(rawPath: string): string {
  const parts = rawPath.split('/');
  if (parts.length >= 4 && parts[0] === 'raw' && parts[2] === 'images') {
    return `./media/${parts[1]}/${parts[3]}`;
  }
  return `./${rawPath}`;
}

export function normalizeText(value: string): string {
  return value
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .trim();
}
