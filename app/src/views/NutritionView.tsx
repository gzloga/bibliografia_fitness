import {
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  Info,
  Pencil,
  Plus,
  Search,
  Trash2,
} from 'lucide-react';
import { useMemo, useState } from 'react';
import { FoodDetailDialog } from '../components/FoodDetailDialog';
import { RecipeDialog } from '../components/RecipeDialog';
import {
  aggregateDayBedca,
  calcNutritionTargets,
  calcRecipeTotals,
  expandDayFoodEntries,
  getLatestBody,
} from '../lib/calculations';
import { mediaUrl, normalizeText } from '../lib/dataLoader';
import { emptyNutritionDay, makeId, shiftIsoDate, todayIso } from '../lib/storage';
import type {
  ActivityLevel,
  AppCatalog,
  BedcaFood,
  BodyLog,
  CustomMacroTargets,
  DayType,
  FormulaMode,
  Goal,
  MealSlot,
  NutritionDayLog,
  NutritionMode,
  Recipe,
  Somatotype,
  UserProfile,
} from '../types';

interface Props {
  catalog: AppCatalog;
  profile: UserProfile;
  nutritionMode: NutritionMode;
  formulaMode: FormulaMode;
  customTargets?: CustomMacroTargets;
  nutritionDays: Record<string, NutritionDayLog>;
  recipes: Recipe[];
  bodyLogs: BodyLog[];
  recentFoodIds: number[];
  onUpdateProfile: (profile: UserProfile) => void;
  onChangeMode: (mode: NutritionMode) => void;
  onChangeFormula: (mode: FormulaMode) => void;
  onUpdateCustomTargets: (targets: CustomMacroTargets) => void;
  onUpdateDay: (date: string, day: NutritionDayLog) => void;
  onSaveRecipe: (recipe: Recipe) => void;
  onDeleteRecipe: (recipeId: string) => void;
  onAddRecentFood: (foodId: number) => void;
  onGoToProgress: () => void;
}

type NutritionTab = 'registro' | 'objetivos';
type AddMode = 'bedca' | 'recetas' | 'manual';

const MEAL_LABELS: Record<MealSlot, string> = {
  desayuno: 'Desayuno',
  comida: 'Comida',
  cena: 'Cena',
  snack: 'Snack',
};

const GROUP_LABELS: Record<string, string> = {
  vegetales: 'Vegetales',
  frutas: 'Frutas',
  tuberculos: 'Tubérculos',
  carnes: 'Carnes',
  pescados_mariscos: 'Pescados y mariscos',
  huevos_lacteos: 'Huevos y lácteos',
  grasas_aceites: 'Grasas y aceites',
  frutos_secos_semillas: 'Frutos secos y semillas',
  cereales_legumbres: 'Cereales y legumbres',
};

function Meter({
  label,
  value,
  target,
  unit,
  sublabel,
}: {
  label: string;
  value: number;
  target: number | null;
  unit: string;
  sublabel?: string;
}) {
  const ratio = target && target > 0 ? Math.min(1, value / target) : 0;
  const pct = target && target > 0 ? Math.round((value / target) * 100) : null;
  const isHigh = target && target > 0 && value / target > 1.1;
  const isLow = target && target > 0 && value / target < 0.6 && value > 0;
  return (
    <div className="meter-row">
      <div className="meter-head">
        <span>{label}</span>
        <span className="meter-nums">
          {value} {unit}
          {target !== null ? ` / ${target} ${unit}` : ''}
          {pct !== null ? ` (${pct} %)` : ''}
        </span>
      </div>
      <div className="meter-track">
        <div
          className={`meter-fill ${isHigh ? 'meter-fill-error' : isLow ? 'meter-fill-warn' : ''}`}
          style={{ transform: `scaleX(${ratio})` }}
        />
      </div>
      {sublabel && (
        <span style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>{sublabel}</span>
      )}
    </div>
  );
}

function RecipeBreakdownTable({
  recipe,
  foodMap,
  servings,
}: {
  recipe: Recipe;
  foodMap: Record<number, BedcaFood>;
  servings: number;
}) {
  const totals = calcRecipeTotals(recipe, foodMap, servings);
  return (
    <div className="stack-sm">
      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Ingrediente</th>
              <th className="num-col">g</th>
              <th className="num-col">kcal</th>
              <th className="num-col hide-mobile">P</th>
              <th className="num-col hide-mobile">C</th>
              <th className="num-col hide-mobile">G</th>
            </tr>
          </thead>
          <tbody>
            {totals.items.map((it) => (
              <tr key={it.foodId}>
                <td>{it.name}</td>
                <td className="num-col">{it.grams}</td>
                <td className="num-col">{it.kcal}</td>
                <td className="num-col hide-mobile">{it.prot} g</td>
                <td className="num-col hide-mobile">{it.cho} g</td>
                <td className="num-col hide-mobile">{it.fat} g</td>
              </tr>
            ))}
            <tr>
              <td>
                <strong>Total ({servings} {servings === 1 ? 'ración' : 'raciones'})</strong>
              </td>
              <td className="num-col">
                <strong>{totals.totalGrams}</strong>
              </td>
              <td className="num-col">
                <strong>{totals.kcal}</strong>
              </td>
              <td className="num-col hide-mobile">
                <strong>{totals.prot} g</strong>
              </td>
              <td className="num-col hide-mobile">
                <strong>{totals.cho} g</strong>
              </td>
              <td className="num-col hide-mobile">
                <strong>{totals.fat} g</strong>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <p className="result-meta">
        Macros totales: P {totals.prot} g, C {totals.cho} g, G {totals.fat} g, Fibra {totals.fibt} g
      </p>
    </div>
  );
}

export function NutritionView({
  catalog,
  profile,
  nutritionMode,
  formulaMode,
  customTargets,
  nutritionDays,
  recipes,
  bodyLogs,
  recentFoodIds,
  onUpdateProfile,
  onChangeMode,
  onChangeFormula,
  onUpdateCustomTargets,
  onUpdateDay,
  onSaveRecipe,
  onDeleteRecipe,
  onAddRecentFood,
  onGoToProgress,
}: Props) {
  const [innerTab, setInnerTab] = useState<NutritionTab>('registro');
  const [date, setDate] = useState(todayIso());
  const day = nutritionDays[date] ?? emptyNutritionDay(date);
  const recipeEntries = day.recipeEntries ?? [];

  // Registro controls
  const [addMode, setAddMode] = useState<AddMode>('bedca');
  const [foodQuery, setFoodQuery] = useState('');
  const [selectedFood, setSelectedFood] = useState<BedcaFood | null>(null);
  const [grams, setGrams] = useState('100');
  const [mealSlot, setMealSlot] = useState<MealSlot>('comida');
  const [detailFood, setDetailFood] = useState<BedcaFood | null>(null);
  const [showAllMicros, setShowAllMicros] = useState(false);

  // Recipes controls
  const [recipeDialogOpen, setRecipeDialogOpen] = useState(false);
  const [editingRecipe, setEditingRecipe] = useState<Recipe | null>(null);
  const [selectedRecipeId, setSelectedRecipeId] = useState<string | null>(null);
  const [servings, setServings] = useState('1');
  const [expandedLoggedRecipeId, setExpandedLoggedRecipeId] = useState<string | null>(null);

  // Manual macro entry controls
  const [manualLabel, setManualLabel] = useState('');
  const [manualKcal, setManualKcal] = useState('');
  const [manualProt, setManualProt] = useState('');
  const [manualCho, setManualCho] = useState('');
  const [manualFat, setManualFat] = useState('');

  // Objectives tab controls
  const [foodRuleQuery, setFoodRuleQuery] = useState('');
  const [platoOpen, setPlatoOpen] = useState(false);

  const latestBody = useMemo(() => getLatestBody(bodyLogs), [bodyLogs]);
  const recipeMap = useMemo(() => {
    const map: Record<string, Recipe> = {};
    for (const r of recipes) map[r.id] = r;
    return map;
  }, [recipes]);

  const targets = useMemo(
    () =>
      calcNutritionTargets(
        profile,
        latestBody,
        catalog.nutrition,
        formulaMode,
        day.dayType,
        customTargets,
      ),
    [profile, latestBody, catalog.nutrition, formulaMode, day.dayType, customTargets],
  );

  const expandedEntries = useMemo(
    () => expandDayFoodEntries(day.entries, recipeEntries, recipes),
    [day.entries, recipeEntries, recipes],
  );

  const agg = useMemo(
    () =>
      aggregateDayBedca(
        expandedEntries,
        day.manualEntries,
        catalog.foodMap,
        catalog.bedca.nutrients_meta,
        profile.sex,
      ),
    [expandedEntries, day.manualEntries, catalog.foodMap, catalog.bedca.nutrients_meta, profile.sex],
  );

  const searchResults = useMemo(() => {
    const q = normalizeText(foodQuery);
    if (!q) return [];
    const tokens = q.split(/\s+/).filter(Boolean);
    return catalog.bedca.foods
      .filter((f) => {
        const hay = normalizeText(`${f.name} ${f.en}`);
        return tokens.every((t) => hay.includes(t));
      })
      .slice(0, 25);
  }, [catalog.bedca.foods, foodQuery]);

  const recentFoods = useMemo(
    () => recentFoodIds.map((id) => catalog.foodMap[id]).filter((f): f is BedcaFood => Boolean(f)),
    [recentFoodIds, catalog.foodMap],
  );

  const habitList = catalog.nutrition.plan_r.daily_habits;
  const habitsDone = habitList.filter((h) => day.habits[h.id]).length;
  const adherencePct = Math.round((habitsDone / habitList.length) * 100);

  const filteredFoodGroups = useMemo(() => {
    const q = normalizeText(foodRuleQuery);
    return Object.entries(catalog.nutrition.food_groups)
      .map(([group, data]) => {
        if (!q) return { group, ...data };
        const match = (arr: string[]) => arr.filter((x) => normalizeText(x).includes(q));
        return {
          group,
          priorizar: match(data.priorizar),
          moderar: match(data.moderar),
          eliminar: match(data.eliminar),
          notes: data.notes,
        };
      })
      .filter((g) => g.priorizar.length + g.moderar.length + g.eliminar.length > 0);
  }, [catalog.nutrition.food_groups, foodRuleQuery]);

  const selectedRecipe = selectedRecipeId ? recipeMap[selectedRecipeId] ?? null : null;
  const displayedMicros = showAllMicros
    ? agg.micros
    : agg.micros.filter((m) => m.meta.sport_key);

  const autoTargets = useMemo(
    () => calcNutritionTargets(profile, latestBody, catalog.nutrition, formulaMode, day.dayType),
    [profile, latestBody, catalog.nutrition, formulaMode, day.dayType],
  );

  function handleAddBedcaEntry(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedFood) return;
    const g = Number(grams);
    if (!Number.isFinite(g) || g <= 0) return;
    onUpdateDay(date, {
      ...day,
      entries: [
        ...day.entries,
        { id: makeId('fd'), foodId: selectedFood.id, grams: Math.round(g), meal: mealSlot },
      ],
    });
    onAddRecentFood(selectedFood.id);
    setSelectedFood(null);
    setFoodQuery('');
    setGrams('100');
  }

  function handleAddRecipeToDay(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedRecipe) return;
    const srv = Number(servings);
    if (!Number.isFinite(srv) || srv <= 0) return;
    onUpdateDay(date, {
      ...day,
      recipeEntries: [
        ...recipeEntries,
        { id: makeId('re'), recipeId: selectedRecipe.id, servings: srv, meal: mealSlot },
      ],
    });
    setServings('1');
    setSelectedRecipeId(null);
  }

  function handleAddManualEntry(e: React.FormEvent) {
    e.preventDefault();
    const kcal = Number(manualKcal) || 0;
    const prot = Number(manualProt) || 0;
    const cho = Number(manualCho) || 0;
    const fat = Number(manualFat) || 0;
    if (kcal <= 0 && prot <= 0 && cho <= 0 && fat <= 0) return;
    onUpdateDay(date, {
      ...day,
      manualEntries: [
        ...day.manualEntries,
        {
          id: makeId('mn'),
          label: manualLabel.trim() || 'Entrada rápida',
          kcal: Math.round(kcal),
          prot: Math.round(prot * 10) / 10,
          cho: Math.round(cho * 10) / 10,
          fat: Math.round(fat * 10) / 10,
          fibt: 0,
        },
      ],
    });
    setManualLabel('');
    setManualKcal('');
    setManualProt('');
    setManualCho('');
    setManualFat('');
  }

  function toggleCustomTargets(enabled: boolean) {
    if (enabled) {
      onUpdateCustomTargets({
        enabled: true,
        kcal: customTargets?.kcal || autoTargets.targetKcal,
        protG: customTargets?.protG || autoTargets.protG,
        choG: customTargets?.choG || autoTargets.choG,
        fatG: customTargets?.fatG || autoTargets.fatG,
        fibtG: customTargets?.fibtG || autoTargets.fibtG,
      });
    } else {
      onUpdateCustomTargets({
        enabled: false,
        kcal: customTargets?.kcal || autoTargets.targetKcal,
        protG: customTargets?.protG || autoTargets.protG,
        choG: customTargets?.choG || autoTargets.choG,
        fatG: customTargets?.fatG || autoTargets.fatG,
        fibtG: customTargets?.fibtG || autoTargets.fibtG,
      });
    }
  }

  return (
    <div className="stack-md">
      <div className="view-header">
        <div>
          <h1>Nutrición</h1>
          <p className="view-subtitle">
            Registro diario con BEDCA y recetas propias, separado de la configuración de objetivos.
          </p>
        </div>

        <div className="row-wrap">
          <button
            type="button"
            className="icon-btn"
            aria-label="Día anterior"
            onClick={() => setDate((d) => shiftIsoDate(d, -1))}
          >
            <ChevronLeft size={18} />
          </button>
          <input
            type="date"
            className="input mono"
            style={{ width: 'auto' }}
            aria-label="Fecha de nutrición"
            value={date}
            onChange={(e) => e.target.value && setDate(e.target.value)}
          />
          <button
            type="button"
            className="icon-btn"
            aria-label="Día siguiente"
            onClick={() => setDate((d) => shiftIsoDate(d, 1))}
          >
            <ChevronRight size={18} />
          </button>
        </div>
      </div>

      {/* Inner Nutrition Tabs */}
      <div className="subtab-bar" role="tablist" aria-label="Secciones de nutrición">
        <button
          type="button"
          role="tab"
          className="subtab-btn"
          aria-selected={innerTab === 'registro'}
          onClick={() => setInnerTab('registro')}
        >
          Registro de alimentos
        </button>
        <button
          type="button"
          role="tab"
          className="subtab-btn"
          aria-selected={innerTab === 'objetivos'}
          onClick={() => setInnerTab('objetivos')}
        >
          Objetivos
        </button>
      </div>

      {innerTab === 'registro' ? (
        <div className="stack-md" role="tabpanel" aria-label="Registro de alimentos">
          {/* Compact Daily Summary */}
          <section className="panel panel-tight">
            <div className="row-between">
              <div>
                <h2>Resumen del día</h2>
                <p style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                  {nutritionMode === 'plan_r'
                    ? `Modo Plan R (${habitsDone}/7 hábitos)`
                    : `${targets.formulaLabel} (${targets.adjustmentLabel})`}
                </p>
              </div>
              <button
                type="button"
                className="btn btn-quiet btn-sm"
                onClick={() => setInnerTab('objetivos')}
              >
                Ajustar objetivos
              </button>
            </div>

            {nutritionMode === 'macros' && (
              <div className="meter-grid">
                <Meter label="Calorías" value={agg.kcal} target={targets.targetKcal} unit="kcal" />
                <Meter label="Proteína" value={agg.prot} target={targets.protG} unit="g" />
                <Meter label="Carbohidratos" value={agg.cho} target={targets.choG} unit="g" />
                <Meter label="Grasas" value={agg.fat} target={targets.fatG} unit="g" />
                <Meter label="Fibra" value={agg.fibt} target={targets.fibtG} unit="g" />
              </div>
            )}

            <div className="row-between">
              <div className="row-wrap">
                <span style={{ fontSize: 'var(--text-sm)', color: 'var(--color-ink-2)' }}>
                  Agua: <strong className="mono">{day.waterLiters.toFixed(1)} L</strong>
                </span>
                <button
                  type="button"
                  className="btn btn-quiet btn-sm"
                  onClick={() =>
                    onUpdateDay(date, {
                      ...day,
                      waterLiters: Math.round((day.waterLiters + 0.25) * 100) / 100,
                    })
                  }
                >
                  +250 ml
                </button>
                <button
                  type="button"
                  className="btn btn-quiet btn-sm"
                  onClick={() =>
                    onUpdateDay(date, {
                      ...day,
                      waterLiters: Math.max(0, Math.round((day.waterLiters - 0.25) * 100) / 100),
                    })
                  }
                >
                  −250 ml
                </button>
              </div>

              <label className="row-wrap" style={{ fontSize: 'var(--text-sm)', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={day.freeMealUsed}
                  onChange={(e) => onUpdateDay(date, { ...day, freeMealUsed: e.target.checked })}
                  style={{ width: '18px', height: '18px', accentColor: 'var(--color-accent)' }}
                />
                <span>Comida libre</span>
              </label>
            </div>
          </section>

          {/* Plan R habits live in Registro when active */}
          {nutritionMode === 'plan_r' && (
            <section className="panel">
              <div className="row-between">
                <div>
                  <h2>7 hábitos diarios (Plan R)</h2>
                  <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                    Objetivo mínimo: {catalog.nutrition.plan_r.adherence_target_percent} %.
                  </p>
                </div>
                <span
                  className={`chip ${
                    adherencePct >= catalog.nutrition.plan_r.adherence_target_percent
                      ? 'chip-ok'
                      : adherencePct >= 50
                        ? 'chip-warn'
                        : ''
                  }`}
                >
                  {habitsDone}/7 ({adherencePct} %)
                </span>
              </div>
              <div className="meter-track">
                <div
                  className={`meter-fill ${adherencePct < 80 ? 'meter-fill-warn' : ''}`}
                  style={{ transform: `scaleX(${habitsDone / habitList.length})` }}
                />
              </div>
              <div>
                {habitList.map((h) => (
                  <label key={h.id} className="habit-item">
                    <input
                      type="checkbox"
                      className="habit-checkbox"
                      checked={Boolean(day.habits[h.id])}
                      onChange={(e) =>
                        onUpdateDay(date, {
                          ...day,
                          habits: { ...day.habits, [h.id]: e.target.checked },
                        })
                      }
                    />
                    <div>
                      <strong>{h.name}</strong>
                      <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                        {h.description}
                      </p>
                    </div>
                  </label>
                ))}
              </div>
            </section>
          )}

          {/* Add food / recipe / manual */}
          <section className="panel">
            <div className="row-between">
              <h2>Añadir comida</h2>
              <div className="segmented" role="group" aria-label="Tipo de registro">
                <button
                  type="button"
                  className="seg-btn"
                  aria-pressed={addMode === 'bedca'}
                  onClick={() => setAddMode('bedca')}
                >
                  Alimento BEDCA
                </button>
                <button
                  type="button"
                  className="seg-btn"
                  aria-pressed={addMode === 'recetas'}
                  onClick={() => setAddMode('recetas')}
                >
                  Mis recetas ({recipes.length})
                </button>
                <button
                  type="button"
                  className="seg-btn"
                  aria-pressed={addMode === 'manual'}
                  onClick={() => setAddMode('manual')}
                >
                  Manual
                </button>
              </div>
            </div>

            {addMode === 'bedca' && (
              <div className="stack-sm">
                <div className="search-wrap">
                  <Search size={16} className="search-icon" aria-hidden="true" />
                  <input
                    type="search"
                    className="input search-input"
                    placeholder="Buscar en BEDCA (ej. pollo, arroz, huevo, salmón)…"
                    aria-label="Buscar alimento en BEDCA"
                    value={foodQuery}
                    onChange={(e) => {
                      setFoodQuery(e.target.value);
                      setSelectedFood(null);
                    }}
                  />
                </div>

                {!foodQuery && recentFoods.length > 0 && !selectedFood && (
                  <div className="row-wrap">
                    <span style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                      Recientes:
                    </span>
                    {recentFoods.slice(0, 6).map((f) => (
                      <button
                        key={f.id}
                        type="button"
                        className="btn btn-quiet btn-sm"
                        onClick={() => setSelectedFood(f)}
                      >
                        {f.name}
                      </button>
                    ))}
                  </div>
                )}

                {foodQuery && !selectedFood && (
                  <div className="results-list">
                    {searchResults.map((f) => (
                      <div key={f.id} className="result-item" role="group">
                        <button
                          type="button"
                          style={{
                            border: 0,
                            background: 'transparent',
                            textAlign: 'left',
                            flex: 1,
                            minWidth: 0,
                            cursor: 'pointer',
                            padding: '4px 0',
                            color: 'var(--color-ink)',
                          }}
                          onClick={() => setSelectedFood(f)}
                        >
                          <div>{f.name}</div>
                          <div className="result-meta">
                            {f.m.kcal ?? 'n/d'} kcal / P {f.m.prot ?? 'n/d'} g / C {f.m.cho ?? 'n/d'} g / G{' '}
                            {f.m.fat ?? 'n/d'} g
                          </div>
                        </button>
                        <button
                          type="button"
                          className="icon-btn"
                          aria-label={`Ver ficha BEDCA de ${f.name}`}
                          onClick={() => setDetailFood(f)}
                        >
                          <Info size={15} />
                        </button>
                      </div>
                    ))}
                    {searchResults.length === 0 && (
                      <p style={{ padding: '12px', fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                        No se encontraron alimentos para «{foodQuery}».
                      </p>
                    )}
                  </div>
                )}

                {selectedFood && (
                  <form className="well" onSubmit={handleAddBedcaEntry}>
                    <div className="row-between">
                      <div>
                        <h3>{selectedFood.name}</h3>
                        <p className="result-meta">
                          Por 100 g: {selectedFood.m.kcal ?? 0} kcal, P {selectedFood.m.prot ?? 0} g, C{' '}
                          {selectedFood.m.cho ?? 0} g, G {selectedFood.m.fat ?? 0} g
                        </p>
                      </div>
                      <div className="row-wrap">
                        <button
                          type="button"
                          className="btn btn-quiet btn-sm"
                          onClick={() => setDetailFood(selectedFood)}
                        >
                          <Info size={14} />
                          Ver ficha
                        </button>
                        <button
                          type="button"
                          className="btn btn-quiet btn-sm"
                          onClick={() => setSelectedFood(null)}
                        >
                          Cambiar
                        </button>
                      </div>
                    </div>

                    <div className="field-grid">
                      <div className="field">
                        <label htmlFor="fd-grams">Cantidad (g)</label>
                        <input
                          id="fd-grams"
                          type="number"
                          min="1"
                          max="3000"
                          className="input mono"
                          value={grams}
                          onChange={(e) => setGrams(e.target.value)}
                        />
                      </div>
                      <div className="field">
                        <label htmlFor="fd-meal">Momento</label>
                        <select
                          id="fd-meal"
                          className="select"
                          value={mealSlot}
                          onChange={(e) => setMealSlot(e.target.value as MealSlot)}
                        >
                          <option value="desayuno">Desayuno</option>
                          <option value="comida">Comida</option>
                          <option value="cena">Cena</option>
                          <option value="snack">Snack</option>
                        </select>
                      </div>
                      <div className="field" style={{ justifyContent: 'flex-end' }}>
                        <span className="result-meta">
                          Aporta:{' '}
                          {Math.round(((selectedFood.m.kcal ?? 0) * (Number(grams) || 0)) / 100)} kcal, P{' '}
                          {Math.round(((selectedFood.m.prot ?? 0) * (Number(grams) || 0)) / 10) / 10} g
                        </span>
                      </div>
                      <div className="field" style={{ justifyContent: 'flex-end' }}>
                        <button type="submit" className="btn">
                          <Plus size={16} />
                          Añadir
                        </button>
                      </div>
                    </div>
                    <div className="row-wrap">
                      {['50', '100', '150', '200'].map((preset) => (
                        <button
                          key={preset}
                          type="button"
                          className="btn btn-quiet btn-sm"
                          onClick={() => setGrams(preset)}
                        >
                          {preset} g
                        </button>
                      ))}
                    </div>
                  </form>
                )}
              </div>
            )}

            {addMode === 'recetas' && (
              <div className="stack-md">
                <div className="row-between">
                  <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                    Combina alimentos de BEDCA para registrar platos enteros y ver sus ingredientes.
                  </p>
                  <button
                    type="button"
                    className="btn btn-sm"
                    onClick={() => {
                      setEditingRecipe(null);
                      setRecipeDialogOpen(true);
                    }}
                  >
                    <Plus size={15} />
                    Nueva receta
                  </button>
                </div>

                {recipes.length === 0 ? (
                  <p className="notice">
                    Todavía no tienes recetas guardadas. Crea la primera combinando alimentos de BEDCA.
                  </p>
                ) : (
                  <div className="plan-grid">
                    {recipes.map((rcp) => {
                      const totals = calcRecipeTotals(rcp, catalog.foodMap, 1);
                      const isSelected = selectedRecipeId === rcp.id;
                      return (
                        <div
                          key={rcp.id}
                          className={`recipe-card ${isSelected ? 'recipe-card-selected' : ''}`}
                        >
                          <div className="row-between">
                            <strong>{rcp.name}</strong>
                            <span className="chip">{totals.kcal} kcal</span>
                          </div>
                          <p className="result-meta">
                            {rcp.ingredients.length} ingredientes, {totals.totalGrams} g, P {totals.prot} g, C{' '}
                            {totals.cho} g, G {totals.fat} g
                          </p>
                          <div className="row-wrap">
                            <button
                              type="button"
                              className={`btn btn-sm ${isSelected ? 'btn-soft' : 'btn-quiet'}`}
                              onClick={() => {
                                setSelectedRecipeId(isSelected ? null : rcp.id);
                                setServings('1');
                              }}
                            >
                              {isSelected ? 'Ocultar detalle' : 'Seleccionar plato'}
                            </button>
                            <button
                              type="button"
                              className="icon-btn"
                              aria-label={`Editar receta ${rcp.name}`}
                              onClick={() => {
                                setEditingRecipe(rcp);
                                setRecipeDialogOpen(true);
                              }}
                            >
                              <Pencil size={14} />
                            </button>
                            <button
                              type="button"
                              className="icon-btn"
                              aria-label={`Eliminar receta ${rcp.name}`}
                              onClick={() => {
                                if (selectedRecipeId === rcp.id) setSelectedRecipeId(null);
                                onDeleteRecipe(rcp.id);
                              }}
                            >
                              <Trash2 size={14} />
                            </button>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}

                {selectedRecipe && (
                  <form className="well" onSubmit={handleAddRecipeToDay}>
                    <div className="row-between">
                      <div>
                        <h3>{selectedRecipe.name}</h3>
                        {selectedRecipe.notes && (
                          <p style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                            {selectedRecipe.notes}
                          </p>
                        )}
                      </div>
                      <button
                        type="button"
                        className="btn btn-quiet btn-sm"
                        onClick={() => {
                          setEditingRecipe(selectedRecipe);
                          setRecipeDialogOpen(true);
                        }}
                      >
                        <Pencil size={14} />
                        Editar ingredientes
                      </button>
                    </div>

                    <RecipeBreakdownTable
                      recipe={selectedRecipe}
                      foodMap={catalog.foodMap}
                      servings={Number(servings) > 0 ? Number(servings) : 1}
                    />

                    <div className="field-grid">
                      <div className="field">
                        <label htmlFor="rcp-servings">Raciones</label>
                        <input
                          id="rcp-servings"
                          type="number"
                          step="0.25"
                          min="0.25"
                          max="10"
                          className="input mono"
                          value={servings}
                          onChange={(e) => setServings(e.target.value)}
                        />
                      </div>
                      <div className="field">
                        <label htmlFor="rcp-meal">Momento</label>
                        <select
                          id="rcp-meal"
                          className="select"
                          value={mealSlot}
                          onChange={(e) => setMealSlot(e.target.value as MealSlot)}
                        >
                          <option value="desayuno">Desayuno</option>
                          <option value="comida">Comida</option>
                          <option value="cena">Cena</option>
                          <option value="snack">Snack</option>
                        </select>
                      </div>
                      <div className="field" style={{ justifyContent: 'flex-end' }}>
                        <button type="submit" className="btn">
                          <Plus size={16} />
                          Añadir plato al día
                        </button>
                      </div>
                    </div>
                  </form>
                )}
              </div>
            )}

            {addMode === 'manual' && (
              <form className="well" onSubmit={handleAddManualEntry}>
                <div className="field-grid">
                  <div className="field">
                    <label htmlFor="man-label">Concepto</label>
                    <input
                      id="man-label"
                      type="text"
                      className="input"
                      placeholder="Ej. Comida fuera"
                      value={manualLabel}
                      onChange={(e) => setManualLabel(e.target.value)}
                    />
                  </div>
                  <div className="field">
                    <label htmlFor="man-kcal">kcal</label>
                    <input
                      id="man-kcal"
                      type="number"
                      className="input mono"
                      value={manualKcal}
                      onChange={(e) => setManualKcal(e.target.value)}
                    />
                  </div>
                  <div className="field">
                    <label htmlFor="man-p">Proteína (g)</label>
                    <input
                      id="man-p"
                      type="number"
                      step="0.1"
                      className="input mono"
                      value={manualProt}
                      onChange={(e) => setManualProt(e.target.value)}
                    />
                  </div>
                  <div className="field">
                    <label htmlFor="man-c">CH (g)</label>
                    <input
                      id="man-c"
                      type="number"
                      step="0.1"
                      className="input mono"
                      value={manualCho}
                      onChange={(e) => setManualCho(e.target.value)}
                    />
                  </div>
                  <div className="field">
                    <label htmlFor="man-g">Grasa (g)</label>
                    <input
                      id="man-g"
                      type="number"
                      step="0.1"
                      className="input mono"
                      value={manualFat}
                      onChange={(e) => setManualFat(e.target.value)}
                    />
                  </div>
                </div>
                <div>
                  <button type="submit" className="btn btn-sm">
                    <Plus size={14} />
                    Guardar entrada rápida
                  </button>
                </div>
              </form>
            )}
          </section>

          {/* Today's Logged Items (Foods, Recipes with expandable breakdown, Manual) */}
          <section className="panel">
            <h2>Registrado el {date}</h2>
            {day.entries.length === 0 && recipeEntries.length === 0 && day.manualEntries.length === 0 ? (
              <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                Aún no has registrado alimentos ni platos para esta fecha.
              </p>
            ) : (
              <div className="stack-sm">
                <div className="table-wrap">
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Alimento o plato</th>
                        <th className="hide-mobile">Momento</th>
                        <th className="num-col">Cantidad</th>
                        <th className="num-col">kcal</th>
                        <th className="num-col hide-mobile">P / C / G</th>
                        <th />
                      </tr>
                    </thead>
                    <tbody>
                      {recipeEntries.map((re) => {
                        const rcp = recipeMap[re.recipeId];
                        if (!rcp) return null;
                        const totals = calcRecipeTotals(rcp, catalog.foodMap, re.servings);
                        const isOpen = expandedLoggedRecipeId === re.id;
                        return (
                          <tr key={re.id}>
                            <td>
                              <button
                                type="button"
                                className="link-btn"
                                style={{ fontSize: 'var(--text-sm)' }}
                                onClick={() =>
                                  setExpandedLoggedRecipeId(isOpen ? null : re.id)
                                }
                              >
                                {rcp.name}
                              </button>
                              <div style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                                Receta ({rcp.ingredients.length} ingredientes)
                              </div>
                            </td>
                            <td className="hide-mobile">{MEAL_LABELS[re.meal]}</td>
                            <td className="num-col">{re.servings} rac.</td>
                            <td className="num-col">{totals.kcal}</td>
                            <td className="num-col hide-mobile">
                              {totals.prot} / {totals.cho} / {totals.fat}
                            </td>
                            <td style={{ textAlign: 'right' }}>
                              <button
                                type="button"
                                className="icon-btn"
                                aria-label={`Quitar plato ${rcp.name}`}
                                onClick={() =>
                                  onUpdateDay(date, {
                                    ...day,
                                    recipeEntries: recipeEntries.filter((it) => it.id !== re.id),
                                  })
                                }
                              >
                                <Trash2 size={14} />
                              </button>
                            </td>
                          </tr>
                        );
                      })}
                      {day.entries.map((entry) => {
                        const food = catalog.foodMap[entry.foodId];
                        if (!food) return null;
                        const f = entry.grams / 100;
                        const kcal = Math.round((food.m.kcal ?? 0) * f);
                        const p = Math.round((food.m.prot ?? 0) * f * 10) / 10;
                        const c = Math.round((food.m.cho ?? 0) * f * 10) / 10;
                        const g = Math.round((food.m.fat ?? 0) * f * 10) / 10;
                        return (
                          <tr key={entry.id}>
                            <td>
                              <button
                                type="button"
                                className="link-btn"
                                style={{ fontSize: 'var(--text-sm)' }}
                                onClick={() => setDetailFood(food)}
                              >
                                {food.name}
                              </button>
                            </td>
                            <td className="hide-mobile">{MEAL_LABELS[entry.meal]}</td>
                            <td className="num-col">
                              <input
                                type="number"
                                min="1"
                                className="input input-compact"
                                style={{ width: '74px', marginLeft: 'auto' }}
                                aria-label={`Gramos de ${food.name}`}
                                value={entry.grams}
                                onChange={(e) => {
                                  const nextG = Math.max(1, Number(e.target.value) || 1);
                                  onUpdateDay(date, {
                                    ...day,
                                    entries: day.entries.map((it) =>
                                      it.id === entry.id ? { ...it, grams: nextG } : it,
                                    ),
                                  });
                                }}
                              />
                            </td>
                            <td className="num-col">{kcal}</td>
                            <td className="num-col hide-mobile">
                              {p} / {c} / {g}
                            </td>
                            <td style={{ textAlign: 'right' }}>
                              <button
                                type="button"
                                className="icon-btn"
                                aria-label={`Quitar ${food.name}`}
                                onClick={() =>
                                  onUpdateDay(date, {
                                    ...day,
                                    entries: day.entries.filter((it) => it.id !== entry.id),
                                  })
                                }
                              >
                                <Trash2 size={14} />
                              </button>
                            </td>
                          </tr>
                        );
                      })}
                      {day.manualEntries.map((m) => (
                        <tr key={m.id}>
                          <td>{m.label}</td>
                          <td className="hide-mobile">Manual</td>
                          <td className="num-col">n/a</td>
                          <td className="num-col">{m.kcal}</td>
                          <td className="num-col hide-mobile">
                            {m.prot} / {m.cho} / {m.fat}
                          </td>
                          <td style={{ textAlign: 'right' }}>
                            <button
                              type="button"
                              className="icon-btn"
                              aria-label={`Quitar ${m.label}`}
                              onClick={() =>
                                onUpdateDay(date, {
                                  ...day,
                                  manualEntries: day.manualEntries.filter((it) => it.id !== m.id),
                                })
                              }
                            >
                              <Trash2 size={14} />
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {expandedLoggedRecipeId && (() => {
                  const re = recipeEntries.find((it) => it.id === expandedLoggedRecipeId);
                  const rcp = re ? recipeMap[re.recipeId] : null;
                  if (!re || !rcp) return null;
                  return (
                    <div className="well">
                      <div className="row-between">
                        <h3>Ingredientes de {rcp.name}</h3>
                        <button
                          type="button"
                          className="btn btn-quiet btn-sm"
                          onClick={() => setExpandedLoggedRecipeId(null)}
                        >
                          Cerrar detalle
                        </button>
                      </div>
                      <RecipeBreakdownTable
                        recipe={rcp}
                        foodMap={catalog.foodMap}
                        servings={re.servings}
                      />
                    </div>
                  );
                })()}
              </div>
            )}
          </section>

          {/* BEDCA Micronutrients Panel */}
          <section className="panel" aria-label="Micronutrientes diarios BEDCA">
            <div className="row-between">
              <div>
                <h2>Micronutrientes del día (BEDCA)</h2>
                <p style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                  Incluye los ingredientes de tus recetas. Referencia diaria para {profile.sex}.
                </p>
              </div>
              <button
                type="button"
                className="btn btn-quiet btn-sm"
                onClick={() => setShowAllMicros((v) => !v)}
              >
                {showAllMicros ? 'Ver 10 clave en deporte' : 'Ver los 19 micronutrientes'}
              </button>
            </div>

            {agg.totalFoodEntries === 0 ? (
              <p className="notice">
                Registra alimentos o recetas de BEDCA para calcular vitaminas y minerales del día.
              </p>
            ) : (
              <div className="micro-grid">
                {displayedMicros.map((m) => {
                  const missing = m.totalEntries - m.coveredCount;
                  const sub =
                    missing > 0
                      ? `Sin dato en ${missing} de ${m.totalEntries} ingrediente(s)`
                      : undefined;
                  return (
                    <Meter
                      key={m.meta.key}
                      label={m.meta.label}
                      value={m.value}
                      target={m.dri}
                      unit={m.meta.unit}
                      sublabel={sub}
                    />
                  );
                })}
              </div>
            )}
          </section>
        </div>
      ) : (
        <div className="stack-md" role="tabpanel" aria-label="Objetivos de nutrición">
          <section className="panel">
            <div className="row-between">
              <div>
                <h2>Enfoque nutricional</h2>
                <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                  Elige si quieres guiarte por hábitos diarios (Plan R) o por calorías y macros con BEDCA.
                </p>
              </div>
              <button type="button" className="btn btn-quiet btn-sm" onClick={onGoToProgress}>
                Ir a peso y progreso
              </button>
            </div>

            <div className="segmented" role="group" aria-label="Modo de nutrición">
              <button
                type="button"
                className="seg-btn"
                aria-pressed={nutritionMode === 'plan_r'}
                onClick={() => onChangeMode('plan_r')}
              >
                Plan R (7 hábitos)
              </button>
              <button
                type="button"
                className="seg-btn"
                aria-pressed={nutritionMode === 'macros'}
                onClick={() => onChangeMode('macros')}
              >
                Plan Rx y Barra Libre
              </button>
            </div>
          </section>

          <section className="panel">
            <h2>Cálculo de calorías y macronutrientes</h2>
            <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
              {latestBody
                ? `Calculado con tu último peso (${latestBody.weightKg} kg${
                    latestBody.bodyFatPct !== null ? `, ${latestBody.bodyFatPct} % grasa` : ''
                  }).`
                : 'Sin peso registrado: usando valor orientativo. Registra tu peso en la hoja Progreso.'}
            </p>

            <div className="field-grid">
              <div className="field">
                <label htmlFor="obj-formula">Fórmula</label>
                <select
                  id="obj-formula"
                  className="select"
                  value={formulaMode}
                  onChange={(e) => onChangeFormula(e.target.value as FormulaMode)}
                >
                  <option value="plan_rx">Plan Rx (Harris-Benedict)</option>
                  <option value="barra_libre">Barra Libre (Mifflin/Katch)</option>
                </select>
              </div>
              <div className="field">
                <label htmlFor="obj-goal">Objetivo</label>
                <select
                  id="obj-goal"
                  className="select"
                  value={profile.goal}
                  onChange={(e) =>
                    onUpdateProfile({ ...profile, goal: e.target.value as Goal })
                  }
                >
                  <option value="perdida_grasa">Pérdida de grasa</option>
                  <option value="mantenimiento">Mantenimiento</option>
                  <option value="volumen">Volumen limpio</option>
                  <option value="recomposicion">Recomposición</option>
                </select>
              </div>
              <div className="field">
                <label htmlFor="obj-activity">Actividad semanal</label>
                <select
                  id="obj-activity"
                  className="select"
                  value={profile.activityLevel}
                  onChange={(e) =>
                    onUpdateProfile({ ...profile, activityLevel: e.target.value as ActivityLevel })
                  }
                >
                  <option value="baja">Baja (1-3 días)</option>
                  <option value="moderada">Moderada (3-5 días)</option>
                  <option value="intensa">Intensa (más de 5 días)</option>
                </select>
              </div>
              <div className="field">
                <label htmlFor="obj-soma">Somatotipo (Plan Rx)</label>
                <select
                  id="obj-soma"
                  className="select"
                  value={profile.somatotype}
                  onChange={(e) =>
                    onUpdateProfile({ ...profile, somatotype: e.target.value as Somatotype })
                  }
                >
                  <option value="ectomorfo">Ectomorfo</option>
                  <option value="mesomorfo">Mesomorfo</option>
                  <option value="endomorfo">Endomorfo</option>
                </select>
              </div>
              <div className="field">
                <label htmlFor="obj-daytype">Tipo de día ({date})</label>
                <select
                  id="obj-daytype"
                  className="select"
                  value={day.dayType}
                  onChange={(e) =>
                    onUpdateDay(date, { ...day, dayType: e.target.value as DayType })
                  }
                >
                  <option value="training">Día de entreno</option>
                  <option value="rest">Día de descanso</option>
                  <option value="refeed">Recarga</option>
                  <option value="definicion_maxima">Definición máxima</option>
                </select>
              </div>
            </div>

            <div className="stat-row">
              <div className="stat-item">
                <span className="stat-label">TMB estimada</span>
                <span className="stat-value">
                  {targets.bmr}
                  <span className="stat-unit">kcal</span>
                </span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Mantenimiento</span>
                <span className="stat-value">
                  {targets.maintenance}
                  <span className="stat-unit">kcal</span>
                </span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Objetivo diario</span>
                <span className="stat-value">
                  {targets.targetKcal}
                  <span className="stat-unit">kcal</span>
                </span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Proteína / CH / Grasa</span>
                <span className="stat-value" style={{ fontSize: 'var(--text-base)' }}>
                  {targets.protG} / {targets.choG} / {targets.fatG}
                  <span className="stat-unit">g</span>
                </span>
              </div>
            </div>

            <div className="stack-sm">
              <label className="row-wrap" style={{ fontSize: 'var(--text-sm)', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={Boolean(customTargets?.enabled)}
                  onChange={(e) => toggleCustomTargets(e.target.checked)}
                  style={{ width: '18px', height: '18px', accentColor: 'var(--color-accent)' }}
                />
                <span>Usar objetivos manuales personalizados</span>
              </label>

              {customTargets?.enabled && (
                <div className="well">
                  <div className="field-grid">
                    <div className="field">
                      <label htmlFor="ct-kcal">Calorías (kcal)</label>
                      <input
                        id="ct-kcal"
                        type="number"
                        className="input mono"
                        value={customTargets.kcal}
                        onChange={(e) =>
                          onUpdateCustomTargets({
                            ...customTargets,
                            kcal: Math.max(0, Number(e.target.value) || 0),
                          })
                        }
                      />
                    </div>
                    <div className="field">
                      <label htmlFor="ct-p">Proteína (g)</label>
                      <input
                        id="ct-p"
                        type="number"
                        className="input mono"
                        value={customTargets.protG}
                        onChange={(e) =>
                          onUpdateCustomTargets({
                            ...customTargets,
                            protG: Math.max(0, Number(e.target.value) || 0),
                          })
                        }
                      />
                    </div>
                    <div className="field">
                      <label htmlFor="ct-c">Carbohidratos (g)</label>
                      <input
                        id="ct-c"
                        type="number"
                        className="input mono"
                        value={customTargets.choG}
                        onChange={(e) =>
                          onUpdateCustomTargets({
                            ...customTargets,
                            choG: Math.max(0, Number(e.target.value) || 0),
                          })
                        }
                      />
                    </div>
                    <div className="field">
                      <label htmlFor="ct-g">Grasas (g)</label>
                      <input
                        id="ct-g"
                        type="number"
                        className="input mono"
                        value={customTargets.fatG}
                        onChange={(e) =>
                          onUpdateCustomTargets({
                            ...customTargets,
                            fatG: Math.max(0, Number(e.target.value) || 0),
                          })
                        }
                      />
                    </div>
                    <div className="field">
                      <label htmlFor="ct-f">Fibra (g)</label>
                      <input
                        id="ct-f"
                        type="number"
                        className="input mono"
                        value={customTargets.fibtG}
                        onChange={(e) =>
                          onUpdateCustomTargets({
                            ...customTargets,
                            fibtG: Math.max(0, Number(e.target.value) || 0),
                          })
                        }
                      />
                    </div>
                  </div>
                </div>
              )}
            </div>
          </section>

          <section className="panel panel-tight">
            <button
              type="button"
              className="disclosure-trigger"
              aria-expanded={platoOpen}
              onClick={() => setPlatoOpen((v) => !v)}
            >
              <span>Guía del Plato R</span>
              <ChevronDown
                size={18}
                className={`disclosure-chevron ${platoOpen ? 'disclosure-chevron-open' : ''}`}
              />
            </button>
            <div className={`disclosure-body ${platoOpen ? 'disclosure-body-open' : ''}`}>
              <div className="disclosure-inner stack-md" style={{ paddingTop: '8px' }}>
                <div className="plan-grid">
                  <div className="well">
                    <h3>Comida normal</h3>
                    <p style={{ fontSize: 'var(--text-sm)' }}>
                      {catalog.nutrition.plan_r.portion_techniques.plato_r.regular}
                    </p>
                    <ul className="bullet-list">
                      {Object.entries(
                        catalog.nutrition.plan_r.portion_techniques.hand_guide.regular_meal,
                      ).map(([k, v]) => (
                        <li key={k}>
                          <strong>{k}:</strong> {v}
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div className="well">
                    <h3>Comida post-entreno</h3>
                    <p style={{ fontSize: 'var(--text-sm)' }}>
                      {catalog.nutrition.plan_r.portion_techniques.plato_r.post_workout}
                    </p>
                    <ul className="bullet-list">
                      {Object.entries(
                        catalog.nutrition.plan_r.portion_techniques.hand_guide.post_workout_meal,
                      ).map(([k, v]) => (
                        <li key={k}>
                          <strong>{k}:</strong> {v}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
                <div className="media-grid">
                  {catalog.nutrition.plan_r.portion_techniques.hand_guide.source_images.map((img) => (
                    <figure key={img} className="media-figure">
                      <img src={mediaUrl(img)} alt="Guía visual Plan R" loading="lazy" />
                    </figure>
                  ))}
                </div>
              </div>
            </div>
          </section>

          <section className="panel">
            <div className="row-between">
              <h2>Semáforo de alimentos</h2>
              <div className="search-wrap" style={{ maxWidth: '280px' }}>
                <Search size={16} className="search-icon" aria-hidden="true" />
                <input
                  type="search"
                  className="input search-input"
                  placeholder="Buscar alimento…"
                  aria-label="Buscar en semáforo de alimentos"
                  value={foodRuleQuery}
                  onChange={(e) => setFoodRuleQuery(e.target.value)}
                />
              </div>
            </div>

            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Grupo</th>
                    <th>Priorizar</th>
                    <th>Moderar</th>
                    <th>Eliminar</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredFoodGroups.map((g) => (
                    <tr key={g.group}>
                      <td>
                        <strong>{GROUP_LABELS[g.group] ?? g.group}</strong>
                      </td>
                      <td style={{ color: 'var(--color-ok)' }}>{g.priorizar.join(', ') || 'n/a'}</td>
                      <td style={{ color: 'var(--color-warn)' }}>{g.moderar.join(', ') || 'n/a'}</td>
                      <td style={{ color: 'var(--color-error)' }}>{g.eliminar.join(', ') || 'n/a'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      )}

      <FoodDetailDialog
        food={detailFood}
        nutrientsMeta={catalog.bedca.nutrients_meta}
        onClose={() => setDetailFood(null)}
      />

      <RecipeDialog
        open={recipeDialogOpen}
        editing={editingRecipe}
        foods={catalog.bedca.foods}
        foodMap={catalog.foodMap}
        onClose={() => {
          setRecipeDialogOpen(false);
          setEditingRecipe(null);
        }}
        onSave={(rcp) => {
          onSaveRecipe(rcp);
          setSelectedRecipeId(rcp.id);
        }}
      />
    </div>
  );
}
