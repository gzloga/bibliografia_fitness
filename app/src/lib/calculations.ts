import type {
  BedcaFood,
  BodyLog,
  CustomMacroTargets,
  DayType,
  FoodEntry,
  FormulaMode,
  ManualMacroEntry,
  NutrientMeta,
  NutritionData,
  Recipe,
  RecipeEntry,
  UserProfile,
  WorkoutLog,
} from '../types';

export function calcLeanMass(weightKg: number, bodyFatPct: number | null): number | null {
  if (bodyFatPct === null || !Number.isFinite(bodyFatPct) || bodyFatPct <= 0 || bodyFatPct >= 80) {
    return null;
  }
  return Math.round((weightKg * (1 - bodyFatPct / 100)) * 10) / 10;
}

export function estimate1RM(weightKg: number, reps: number): { epley: number; brzycki: number } {
  if (weightKg <= 0 || reps <= 0) return { epley: 0, brzycki: 0 };
  if (reps === 1) return { epley: weightKg, brzycki: weightKg };
  const epley = weightKg * reps * 0.0333 + weightKg;
  const brzycki = reps < 37 ? weightKg / (1.0278 - 0.0278 * reps) : epley;
  return {
    epley: Math.round(epley * 10) / 10,
    brzycki: Math.round(brzycki * 10) / 10,
  };
}

export function best1RMForExercise(exerciseId: string, history: WorkoutLog[]): number {
  let best = 0;
  for (const session of history) {
    for (const ex of session.exercises) {
      if (ex.exerciseId !== exerciseId) continue;
      for (const s of ex.sets) {
        if (!s.completed || s.weightKg <= 0 || s.reps <= 0) continue;
        const est = estimate1RM(s.weightKg, s.reps).epley;
        if (est > best) best = est;
      }
    }
  }
  return Math.round(best * 10) / 10;
}

export function suggestNextLoad(
  exerciseId: string,
  history: WorkoutLog[],
  phaseId?: string,
): { lastWeight: number; lastReps: number; suggestedKg: number; reason: string } | null {
  for (const session of history) {
    const match = session.exercises.find((e) => e.exerciseId === exerciseId);
    if (!match) continue;
    const doneSets = match.sets.filter((s) => s.completed && s.weightKg > 0);
    if (doneSets.length === 0) continue;
    const maxWeight = Math.max(...doneSets.map((s) => s.weightKg));
    const atMax = doneSets.filter((s) => s.weightKg === maxWeight);
    const minReps = Math.min(...atMax.map((s) => s.reps));
    const isLower =
      exerciseId.includes('squat') ||
      exerciseId.includes('deadlift') ||
      exerciseId.includes('hip_thrust');

    if (phaseId === 'bl_fase_1_fuerza') {
      const inc = isLower ? 2.5 : 1.25;
      if (minReps >= 5) {
        return {
          lastWeight: maxWeight,
          lastReps: minReps,
          suggestedKg: Math.round((maxWeight + inc) * 4) / 4,
          reason: `Última sesión ${maxWeight} kg × ${minReps}. Subir +${inc} kg.`,
        };
      }
    }

    return {
      lastWeight: maxWeight,
      lastReps: minReps,
      suggestedKg: maxWeight,
      reason: `Última marca: ${maxWeight} kg × ${minReps}.`,
    };
  }
  return null;
}

export interface NutritionTargets {
  bmr: number;
  maintenance: number;
  targetKcal: number;
  protG: number;
  choG: number;
  fatG: number;
  fibtG: number;
  formulaLabel: string;
  adjustmentLabel: string;
}

export function getLatestBody(bodyLogs: BodyLog[]): BodyLog | null {
  if (bodyLogs.length === 0) return null;
  const sorted = [...bodyLogs].sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : 0));
  return sorted[0];
}

export function calcNutritionTargets(
  profile: UserProfile,
  latestBody: BodyLog | null,
  nutrition: NutritionData,
  formulaMode: FormulaMode,
  dayType: DayType,
  customTargets?: CustomMacroTargets,
): NutritionTargets {
  const weightKg = latestBody?.weightKg ?? (profile.sex === 'hombre' ? 75 : 62);
  const leanMass =
    latestBody?.leanMassKg ??
    (latestBody?.bodyFatPct ? calcLeanMass(weightKg, latestBody.bodyFatPct) : null);

  let bmr = 0;
  let maintenance = 0;
  let formulaLabel = '';

  if (formulaMode === 'plan_rx') {
    if (profile.sex === 'hombre') {
      bmr = 66.473 + 13.751 * weightKg + 5.0033 * profile.heightCm - 6.55 * profile.age;
    } else {
      bmr = 665.51 + 9.463 * weightKg + 1.8 * profile.heightCm - 4.6756 * profile.age;
    }
    const mult = nutrition.plan_rx.activity_multipliers[profile.activityLevel]?.factor ?? 1.55;
    maintenance = bmr * mult;
    formulaLabel = `Harris-Benedict × ${mult}`;
  } else {
    const mifflin =
      profile.sex === 'hombre'
        ? 10 * weightKg + 6.25 * profile.heightCm - 5 * profile.age + 5
        : 10 * weightKg + 6.25 * profile.heightCm - 5 * profile.age - 161;
    if (leanMass !== null && leanMass > 20) {
      const katch = 370 + 21.6 * leanMass;
      bmr = (mifflin + katch) / 2;
      formulaLabel = 'Media Mifflin-St Jeor y Katch-McArdle × 1.65';
    } else {
      bmr = mifflin;
      formulaLabel = 'Mifflin-St Jeor × 1.65';
    }
    maintenance = bmr * (nutrition.barra_libre_nutrition_cycles.activity_factor_barra_libre ?? 1.65);
  }

  let targetKcal = maintenance;
  let adjustmentLabel = 'Mantenimiento';

  if (dayType === 'definicion_maxima') {
    targetKcal = weightKg * 22;
    adjustmentLabel = 'Definición máxima (peso × 22)';
  } else if (dayType === 'refeed') {
    targetKcal = maintenance * 1.15;
    adjustmentLabel = 'Recarga (+15 %)';
  } else if (profile.goal === 'perdida_grasa') {
    const fatPct = latestBody?.bodyFatPct ?? (profile.sex === 'hombre' ? 18 : 26);
    const highLevel =
      (profile.sex === 'hombre' && fatPct >= 16) || (profile.sex === 'mujer' && fatPct >= 25);
    const deficit = highLevel ? 0.2 : 0.15;
    targetKcal = maintenance * (1 - deficit);
    adjustmentLabel = `Déficit (−${Math.round(deficit * 100)} %)`;
  } else if (profile.goal === 'volumen') {
    targetKcal = maintenance * 1.12;
    adjustmentLabel = 'Volumen (+12 %)';
  } else if (profile.goal === 'recomposicion') {
    targetKcal = dayType === 'training' ? maintenance * 1.05 : maintenance * 0.9;
    adjustmentLabel = dayType === 'training' ? 'Recomposición (+5 %)' : 'Recomposición (−10 %)';
  }

  const soma = nutrition.plan_rx.macro_distribution_percent[profile.somatotype];
  const split = profile.activityLevel === 'baja' ? soma.baja_actividad : soma.alta_actividad;

  let pPct = split.P;
  let cPct = split.C;
  let gPct = split.G;
  if (dayType === 'refeed') {
    pPct = 25;
    cPct = 55;
    gPct = 20;
  } else if (dayType === 'definicion_maxima') {
    pPct = 40;
    cPct = 25;
    gPct = 35;
  }

  if (customTargets && customTargets.enabled && customTargets.kcal > 0) {
    return {
      bmr: Math.round(bmr),
      maintenance: Math.round(maintenance),
      targetKcal: Math.round(customTargets.kcal),
      protG: Math.round(customTargets.protG),
      choG: Math.round(customTargets.choG),
      fatG: Math.round(customTargets.fatG),
      fibtG: Math.round(customTargets.fibtG || (profile.sex === 'hombre' ? 30 : 25)),
      formulaLabel,
      adjustmentLabel: 'Objetivo manual',
    };
  }

  return {
    bmr: Math.round(bmr),
    maintenance: Math.round(maintenance),
    targetKcal: Math.round(targetKcal),
    protG: Math.round((targetKcal * (pPct / 100)) / 4),
    choG: Math.round((targetKcal * (cPct / 100)) / 4),
    fatG: Math.round((targetKcal * (gPct / 100)) / 9),
    fibtG: profile.sex === 'hombre' ? 30 : 25,
    formulaLabel,
    adjustmentLabel,
  };
}

export interface RecipeIngredientBreakdown {
  foodId: number;
  name: string;
  grams: number;
  kcal: number;
  prot: number;
  cho: number;
  fat: number;
  fibt: number;
}

export interface RecipeTotals {
  items: RecipeIngredientBreakdown[];
  totalGrams: number;
  kcal: number;
  prot: number;
  cho: number;
  fat: number;
  fibt: number;
}

export function calcRecipeTotals(
  recipe: Recipe,
  foodMap: Record<number, BedcaFood>,
  servings = 1,
): RecipeTotals {
  const s = servings > 0 ? servings : 1;
  let totalGrams = 0;
  let kcal = 0;
  let prot = 0;
  let cho = 0;
  let fat = 0;
  let fibt = 0;
  const items: RecipeIngredientBreakdown[] = [];

  for (const ing of recipe.ingredients) {
    const food = foodMap[ing.foodId];
    if (!food || ing.grams <= 0) continue;
    const g = Math.round(ing.grams * s * 10) / 10;
    const f = g / 100;
    const ikcal = Math.round((food.m.kcal ?? 0) * f);
    const iprot = Math.round((food.m.prot ?? 0) * f * 10) / 10;
    const icho = Math.round((food.m.cho ?? 0) * f * 10) / 10;
    const ifat = Math.round((food.m.fat ?? 0) * f * 10) / 10;
    const ifibt = Math.round((food.m.fibt ?? 0) * f * 10) / 10;

    totalGrams += g;
    kcal += (food.m.kcal ?? 0) * f;
    prot += (food.m.prot ?? 0) * f;
    cho += (food.m.cho ?? 0) * f;
    fat += (food.m.fat ?? 0) * f;
    fibt += (food.m.fibt ?? 0) * f;

    items.push({
      foodId: food.id,
      name: food.name,
      grams: g,
      kcal: ikcal,
      prot: iprot,
      cho: icho,
      fat: ifat,
      fibt: ifibt,
    });
  }

  return {
    items,
    totalGrams: Math.round(totalGrams),
    kcal: Math.round(kcal),
    prot: Math.round(prot * 10) / 10,
    cho: Math.round(cho * 10) / 10,
    fat: Math.round(fat * 10) / 10,
    fibt: Math.round(fibt * 10) / 10,
  };
}

export function expandDayFoodEntries(
  entries: FoodEntry[],
  recipeEntries: RecipeEntry[],
  recipes: Recipe[],
): FoodEntry[] {
  const recipeMap: Record<string, Recipe> = {};
  for (const r of recipes) recipeMap[r.id] = r;

  const expanded: FoodEntry[] = [...entries];
  for (const re of recipeEntries) {
    const recipe = recipeMap[re.recipeId];
    if (!recipe || re.servings <= 0) continue;
    for (const ing of recipe.ingredients) {
      if (ing.grams <= 0) continue;
      expanded.push({
        id: `${re.id}_${ing.foodId}`,
        foodId: ing.foodId,
        grams: ing.grams * re.servings,
        meal: re.meal,
      });
    }
  }
  return expanded;
}

export interface MicroAggregate {
  meta: NutrientMeta;
  value: number;
  dri: number | null;
  pct: number | null;
  coveredCount: number;
  totalEntries: number;
}

export interface DayNutritionAggregate {
  kcal: number;
  prot: number;
  cho: number;
  fat: number;
  fibt: number;
  micros: MicroAggregate[];
  totalFoodEntries: number;
}

export function aggregateDayBedca(
  entries: FoodEntry[],
  manualEntries: ManualMacroEntry[],
  foodMap: Record<number, BedcaFood>,
  nutrientsMeta: NutrientMeta[],
  sex: 'hombre' | 'mujer',
): DayNutritionAggregate {
  let kcal = 0;
  let prot = 0;
  let cho = 0;
  let fat = 0;
  let fibt = 0;

  const tracked = nutrientsMeta.filter((n) => n.tracked_daily);
  const microSums: Record<string, number> = {};
  const microCovered: Record<string, number> = {};
  for (const n of tracked) {
    microSums[n.key] = 0;
    microCovered[n.key] = 0;
  }

  let validFoodEntries = 0;
  for (const entry of entries) {
    const food = foodMap[entry.foodId];
    if (!food || entry.grams <= 0) continue;
    validFoodEntries += 1;
    const f = entry.grams / 100;
    kcal += (food.m.kcal ?? 0) * f;
    prot += (food.m.prot ?? 0) * f;
    cho += (food.m.cho ?? 0) * f;
    fat += (food.m.fat ?? 0) * f;
    fibt += (food.m.fibt ?? 0) * f;

    for (const n of tracked) {
      const bucket = n.group === 'vitamina' ? food.v : food.min;
      const val = bucket[n.key];
      if (typeof val === 'number' && Number.isFinite(val)) {
        microSums[n.key] += val * f;
        microCovered[n.key] += 1;
      }
    }
  }

  for (const man of manualEntries) {
    kcal += man.kcal;
    prot += man.prot;
    cho += man.cho;
    fat += man.fat;
    fibt += man.fibt;
  }

  const micros: MicroAggregate[] = tracked.map((meta) => {
    const value = Math.round(microSums[meta.key] * 100) / 100;
    const dri = meta.dri ? meta.dri[sex] : null;
    const pct = dri && dri > 0 ? Math.round((value / dri) * 100) : null;
    return {
      meta,
      value,
      dri,
      pct,
      coveredCount: microCovered[meta.key],
      totalEntries: validFoodEntries,
    };
  });

  return {
    kcal: Math.round(kcal),
    prot: Math.round(prot * 10) / 10,
    cho: Math.round(cho * 10) / 10,
    fat: Math.round(fat * 10) / 10,
    fibt: Math.round(fibt * 10) / 10,
    micros,
    totalFoodEntries: validFoodEntries,
  };
}
