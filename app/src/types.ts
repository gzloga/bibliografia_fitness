export type TabId = 'hoy' | 'planes' | 'ejercicios' | 'nutricion' | 'progreso';

export type Sex = 'hombre' | 'mujer';
export type Somatotype = 'ectomorfo' | 'mesomorfo' | 'endomorfo';
export type ActivityLevel = 'baja' | 'moderada' | 'intensa';
export type Goal = 'perdida_grasa' | 'mantenimiento' | 'volumen' | 'recomposicion';
export type NutritionMode = 'plan_r' | 'macros';
export type FormulaMode = 'plan_rx' | 'barra_libre';
export type DayType = 'training' | 'rest' | 'refeed' | 'definicion_maxima';
export type MealSlot = 'desayuno' | 'comida' | 'cena' | 'snack';

export interface Exercise {
  id: string;
  name: string;
  aliases?: string[];
  sources: string[];
  equipment: string[];
  category: string;
  movement_pattern: string;
  unilateral: boolean;
  difficulty: string;
  primary_muscles: string[];
  cues: string[];
  common_mistakes: string[];
  variants?: string[];
  images: string[];
}

export interface ExercisesDataset {
  schema_version: string;
  total_exercises: number;
  movement_patterns: string[];
  categories: string[];
  exercises: Exercise[];
}

export interface ProgramItemRaw {
  exercise_id: string;
  sets?: number;
  reps?: string | number;
  duration_seconds?: number;
  duration_minutes?: number | number[];
  per_side?: boolean;
  rest_seconds?: number;
  load_rule?: string;
  notes?: string;
  alternates_weekly_with?: string;
}

export interface BarraLibreSessionRaw {
  name: string;
  type?: string;
  default_rest_seconds?: number | number[];
  rest_seconds?: number;
  exercises?: ProgramItemRaw[];
  extra_exercises?: ProgramItemRaw[];
  density_blocks?: Array<{
    duration_minutes: number;
    pair?: string[];
    alternating_single_exercise?: string[];
    alt_second?: string;
    notes?: string;
  }>;
  lagging_zone_slots?: string | number;
}

export interface BarraLibrePhase {
  id: string;
  order: number;
  name: string;
  type: string;
  duration_weeks_default: number;
  duration_weeks_range?: number[];
  structure: string;
  periodization?: string;
  schedule_8_weeks?: Array<Record<string, string | number | null>>;
  schedule_4_weeks?: Array<Record<string, string | number | null>>;
  weekly_schedule_default?: Record<string, string | null>;
  weekly_schedule?: Record<string, string | null>;
  sessions: Record<string, BarraLibreSessionRaw>;
  hiit_sessions?: Array<{
    id: string;
    format: string;
    rounds?: number;
    items: ProgramItemRaw[];
  }>;
  barbell_complexes?: Array<{
    id: string;
    rounds: number;
    rest_between_rounds_seconds?: number;
    load_rule?: string;
    items: ProgramItemRaw[];
  }>;
  warrior_sessions?: Array<{
    id: string;
    sequence: string[];
    calisthenics_hiit?: {
      rounds: number;
      items: ProgramItemRaw[];
    };
  }>;
  lagging_zone_exercise_suggestions?: Record<string, string[]>;
  progression_rules?: Record<string, unknown>;
  contraindications?: string[];
  density_method?: Record<string, unknown>;
  nutrition_summary?:
    | string
    | {
        daily_calories_formula?: string;
        weekly_refeed_day?: string;
        refeed_calories?: string;
        intermittent_fasting_option?: string;
      };
}

export interface BarraLibreProgram {
  program_id: string;
  name: string;
  strength_standards: {
    description: string;
    novice_to_intermediate_1rm_ratios: Record<string, number>;
  };
  one_rm_estimation: {
    formulas: Array<{ name: string; expression: string }>;
    safety_note: string;
  };
  warmup_protocol: {
    description: string;
    example_scheme: Array<{ sets: number; reps: number; load_note: string }>;
  };
  phases: BarraLibrePhase[];
  texas_method: {
    id: string;
    name: string;
    prerequisite: string;
    days: Record<string, BarraLibreSessionRaw>;
  };
  rite_of_passage: {
    pillars: Record<string, string>;
  };
}

export interface KbScalingEntry {
  exercise_id: string;
  easier: string | null;
  bodyweight: boolean;
  harder: string | null;
  double_kb: boolean;
}

export interface KbDay {
  day: number;
  name: string;
  format?: string;
  rounds?: number;
  rest_between_rounds_seconds?: number;
  notes?: string;
  items: ProgramItemRaw[];
}

export interface KbWeek {
  week: number;
  block: string;
  rest_notes?: string;
  days: KbDay[];
}

export interface KbFireTest {
  id: string;
  level: number;
  name: string;
  frequency?: string;
  exercise_id: string;
  goal: string;
  min_weight_kg?: { hombre: number; mujer: number };
  metric?: string;
  criteria?: string[];
}

export interface KettlebellProgram {
  program_id: string;
  name: string;
  duration_weeks: number;
  days_per_week: number;
  recommended_schedule: string;
  recommended_weights_kg: {
    hombre: Record<string, number>;
    mujer: Record<string, number>;
    progression_timeline: string;
  };
  session_components: {
    warmup: {
      options: Array<{
        id: string;
        name: string;
        rounds: number;
        items: Array<string | ProgramItemRaw>;
      }>;
    };
  };
  levels: Array<{ id: string; label: string; criteria: string }>;
  scaling_matrix: KbScalingEntry[];
  blocks: Array<{ id: string; name: string; weeks: number[]; focus: string }>;
  weeks: KbWeek[];
  fire_tests: KbFireTest[];
}

export interface FoodGroupRule {
  priorizar: string[];
  moderar: string[];
  eliminar: string[];
  notes?: string;
}

export interface NutritionData {
  category_rules: Record<string, string>;
  food_groups: Record<string, FoodGroupRule>;
  plan_r: {
    description: string;
    daily_habits: Array<{ id: string; name: string; description: string }>;
    adherence_target_percent: number;
    portion_techniques: {
      hand_guide: {
        regular_meal: Record<string, string>;
        post_workout_meal: Record<string, string>;
        source_images: string[];
      };
      plato_r: {
        regular: string;
        post_workout: string;
      };
      listen_to_body: string;
    };
  };
  plan_rx: {
    activity_multipliers: Record<ActivityLevel, { label: string; factor: number }>;
    macro_distribution_percent: Record<
      Somatotype,
      {
        baja_actividad: { P: number; C: number; G: number };
        alta_actividad: { P: number; C: number; G: number };
      }
    >;
    recommended_deficit_percent: Record<string, { normal?: number; rapida?: number; range?: number[] }>;
  };
  barra_libre_nutrition_cycles: {
    activity_factor_barra_libre: number;
    hydration_l_per_1000_kcal: number[];
    blocks: Record<string, Record<string, unknown>>;
  };
}

export interface NutrientMeta {
  key: string;
  eur_name: string;
  label: string;
  group: 'vitamina' | 'mineral' | 'extra';
  unit: string;
  sport_key: boolean;
  dri: { hombre: number; mujer: number } | null;
  tracked_daily: boolean;
}

export interface BedcaFood {
  id: number;
  name: string;
  en: string;
  ep: number;
  m: Record<string, number>;
  v: Record<string, number>;
  min: Record<string, number>;
  extra?: Record<string, number>;
}

export interface BedcaDataset {
  schema_version: string;
  source: string;
  attribution: string;
  expression: string;
  total_foods: number;
  nutrients_meta: NutrientMeta[];
  foods: BedcaFood[];
}

export interface BodyTrackingMetric {
  id: string;
  label: string;
  unit?: string;
  primary?: boolean;
  calculated?: boolean;
  source?: string;
  note?: string;
}

export interface DivineProportionRatio {
  target: string;
  reference: string;
  multiplier_range: [number, number];
  formula: string;
}

export interface BodyTrackingData {
  recommended_measurement_frequency: string;
  metrics: BodyTrackingMetric[];
  divine_proportions: {
    golden_ratio: number;
    when_to_measure: string;
    ratios: DivineProportionRatio[];
    selection_rule: string;
  };
}

export interface AppCatalog {
  exercises: ExercisesDataset;
  exerciseMap: Record<string, Exercise>;
  barraLibre: BarraLibreProgram;
  kettlebell: KettlebellProgram;
  nutrition: NutritionData;
  bodyTracking: BodyTrackingData;
  bedca: BedcaDataset;
  foodMap: Record<number, BedcaFood>;
}

/* User state persisted in localStorage */
export interface UserProfile {
  sex: Sex;
  age: number;
  heightCm: number;
  somatotype: Somatotype;
  activityLevel: ActivityLevel;
  goal: Goal;
  kbLevel: string;
}

export interface ActivePlan {
  programId: 'barra_libre' | 'efecto_kettlebell';
  phaseId?: string;
  week: number;
  dayIndex: number;
}

export interface SetLog {
  id: string;
  weightKg: string;
  reps: string;
  durationSec: string;
  side: 'both' | 'left' | 'right';
  completed: boolean;
}

export interface SessionExerciseDraft {
  id: string;
  exerciseId: string;
  targetSets?: number;
  targetReps?: string;
  targetDurationSec?: number;
  perSide?: boolean;
  restSeconds?: number;
  note?: string;
  sets: SetLog[];
}

export interface WorkoutDraft {
  mode: 'plan' | 'free';
  title: string;
  subtitle?: string;
  planRef?: ActivePlan;
  exercises: SessionExerciseDraft[];
  notes: string;
  startedAt: string;
}

export interface LoggedWorkoutExercise {
  exerciseId: string;
  name: string;
  sets: Array<{
    weightKg: number;
    reps: number;
    durationSec: number;
    side: 'both' | 'left' | 'right';
    completed: boolean;
  }>;
}

export interface WorkoutLog {
  id: string;
  date: string;
  title: string;
  programId?: 'barra_libre' | 'efecto_kettlebell';
  phaseId?: string;
  week?: number;
  dayIndex?: number;
  durationMinutes?: number;
  totalVolumeKg: number;
  notes?: string;
  exercises: LoggedWorkoutExercise[];
}

export interface FoodEntry {
  id: string;
  foodId: number;
  grams: number;
  meal: MealSlot;
}

export interface ManualMacroEntry {
  id: string;
  label: string;
  kcal: number;
  prot: number;
  cho: number;
  fat: number;
  fibt: number;
}

export interface RecipeIngredient {
  foodId: number;
  grams: number;
}

export interface Recipe {
  id: string;
  name: string;
  ingredients: RecipeIngredient[];
  notes?: string;
}

export interface RecipeEntry {
  id: string;
  recipeId: string;
  servings: number;
  meal: MealSlot;
}

export interface CustomMacroTargets {
  enabled: boolean;
  kcal: number;
  protG: number;
  choG: number;
  fatG: number;
  fibtG: number;
}

export interface NutritionDayLog {
  date: string;
  habits: Record<string, boolean>;
  dayType: DayType;
  waterLiters: number;
  freeMealUsed: boolean;
  entries: FoodEntry[];
  recipeEntries?: RecipeEntry[];
  manualEntries: ManualMacroEntry[];
}

export interface BodyLog {
  id: string;
  date: string;
  weightKg: number;
  bodyFatPct: number | null;
  leanMassKg: number | null;
  circumferences?: Record<string, number>;
}

export interface FireTestLog {
  id: string;
  testId: string;
  date: string;
  kbWeightKg: number;
  result: string;
  passed: boolean;
}

export interface AppState {
  version: number;
  profile: UserProfile;
  nutritionMode: NutritionMode;
  formulaMode: FormulaMode;
  customTargets?: CustomMacroTargets;
  activePlan: ActivePlan | null;
  workoutDraft: WorkoutDraft | null;
  workoutHistory: WorkoutLog[];
  nutritionDays: Record<string, NutritionDayLog>;
  recipes: Recipe[];
  bodyLogs: BodyLog[];
  fireTestLogs: FireTestLog[];
  recentFoodIds: number[];
}

export interface PlannedWorkout {
  title: string;
  subtitle: string;
  warmupItems: string[];
  exercises: Array<{
    exerciseId: string;
    sets: number;
    reps?: string;
    durationSeconds?: number;
    perSide?: boolean;
    restSeconds?: number;
    note?: string;
  }>;
  planRef: ActivePlan;
}
