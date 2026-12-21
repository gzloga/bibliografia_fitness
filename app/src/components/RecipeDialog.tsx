import { Plus, Search, Trash2, X } from 'lucide-react';
import { useEffect, useMemo, useRef, useState } from 'react';
import { calcRecipeTotals } from '../lib/calculations';
import { normalizeText } from '../lib/dataLoader';
import { makeId } from '../lib/storage';
import type { BedcaFood, Recipe, RecipeIngredient } from '../types';

interface Props {
  open: boolean;
  editing: Recipe | null;
  foods: BedcaFood[];
  foodMap: Record<number, BedcaFood>;
  onClose: () => void;
  onSave: (recipe: Recipe) => void;
}

export function RecipeDialog({ open, editing, foods, foodMap, onClose, onSave }: Props) {
  const ref = useRef<HTMLDialogElement>(null);
  const [name, setName] = useState('');
  const [notes, setNotes] = useState('');
  const [ingredients, setIngredients] = useState<RecipeIngredient[]>([]);
  const [query, setQuery] = useState('');
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const dlg = ref.current;
    if (!dlg) return;
    if (open && !dlg.open) {
      setName(editing?.name ?? '');
      setNotes(editing?.notes ?? '');
      setIngredients(editing ? editing.ingredients.map((i) => ({ ...i })) : []);
      setQuery('');
      setError(null);
      dlg.showModal();
    } else if (!open && dlg.open) {
      dlg.close();
    }
  }, [open, editing]);

  const results = useMemo(() => {
    const q = normalizeText(query);
    if (!q) return [];
    const tokens = q.split(/\s+/).filter(Boolean);
    return foods
      .filter((f) => {
        const hay = normalizeText(`${f.name} ${f.en}`);
        return tokens.every((t) => hay.includes(t));
      })
      .slice(0, 20);
  }, [foods, query]);

  const preview = useMemo(
    () =>
      calcRecipeTotals(
        { id: editing?.id ?? 'preview', name, ingredients },
        foodMap,
        1,
      ),
    [editing?.id, name, ingredients, foodMap],
  );

  function addIngredient(food: BedcaFood) {
    setError(null);
    setIngredients((prev) => {
      const existing = prev.find((i) => i.foodId === food.id);
      if (existing) {
        return prev.map((i) =>
          i.foodId === food.id ? { ...i, grams: i.grams + 100 } : i,
        );
      }
      return [...prev, { foodId: food.id, grams: 100 }];
    });
    setQuery('');
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const trimmed = name.trim();
    if (!trimmed) {
      setError('Pon un nombre a la receta o plato.');
      return;
    }
    const valid = ingredients.filter((i) => i.grams > 0 && Boolean(foodMap[i.foodId]));
    if (valid.length === 0) {
      setError('Añade al menos un alimento de BEDCA.');
      return;
    }
    onSave({
      id: editing?.id ?? makeId('rcp'),
      name: trimmed,
      ingredients: valid,
      notes: notes.trim() || undefined,
    });
    onClose();
  }

  return (
    <dialog
      ref={ref}
      className="app-dialog"
      aria-labelledby="recipe-dialog-title"
      onCancel={(e) => {
        e.preventDefault();
        onClose();
      }}
      onClick={(e) => {
        if (e.target === ref.current) onClose();
      }}
    >
      <div className="dialog-head">
        <h2 id="recipe-dialog-title">{editing ? 'Editar receta' : 'Nueva receta'}</h2>
        <button type="button" className="icon-btn" aria-label="Cerrar receta" onClick={onClose}>
          <X size={18} />
        </button>
      </div>
      <form className="dialog-body" onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="rcp-name">Nombre del plato o receta</label>
          <input
            id="rcp-name"
            type="text"
            className="input"
            placeholder="Ej. Bol de pollo con arroz y brócoli"
            value={name}
            onChange={(e) => {
              setName(e.target.value);
              setError(null);
            }}
          />
        </div>

        <div className="stack-sm">
          <label htmlFor="rcp-search" style={{ fontSize: 'var(--text-xs)', fontWeight: 600, color: 'var(--color-ink-2)' }}>
            Añadir ingredientes desde BEDCA
          </label>
          <div className="search-wrap">
            <Search size={16} className="search-icon" aria-hidden="true" />
            <input
              id="rcp-search"
              type="search"
              className="input search-input"
              placeholder="Buscar ingrediente (ej. arroz, pollo, aceite)…"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
          {query && (
            <div className="results-list">
              {results.map((f) => (
                <button
                  key={f.id}
                  type="button"
                  className="result-item"
                  onClick={() => addIngredient(f)}
                >
                  <div style={{ minWidth: 0, flex: 1 }}>
                    <div>{f.name}</div>
                    <div className="result-meta">
                      {f.m.kcal ?? 'n/d'} kcal / P {f.m.prot ?? 'n/d'} g / C {f.m.cho ?? 'n/d'} g / G{' '}
                      {f.m.fat ?? 'n/d'} g
                    </div>
                  </div>
                  <Plus size={16} aria-hidden="true" />
                </button>
              ))}
              {results.length === 0 && (
                <p style={{ padding: '12px', fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
                  Sin resultados para «{query}».
                </p>
              )}
            </div>
          )}
        </div>

        <div className="stack-sm">
          <h3>Ingredientes ({preview.items.length})</h3>
          {preview.items.length === 0 ? (
            <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
              Aún no has añadido ingredientes a esta receta.
            </p>
          ) : (
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Ingrediente</th>
                    <th className="num-col">Gramos</th>
                    <th className="num-col">kcal</th>
                    <th className="num-col hide-mobile">P / C / G</th>
                    <th />
                  </tr>
                </thead>
                <tbody>
                  {preview.items.map((it) => (
                    <tr key={it.foodId}>
                      <td>{it.name}</td>
                      <td className="num-col">
                        <input
                          type="number"
                          min="1"
                          max="5000"
                          className="input input-compact"
                          style={{ width: '74px', marginLeft: 'auto' }}
                          aria-label={`Gramos de ${it.name}`}
                          value={it.grams}
                          onChange={(e) => {
                            const g = Math.max(1, Number(e.target.value) || 1);
                            setIngredients((prev) =>
                              prev.map((x) =>
                                x.foodId === it.foodId ? { ...x, grams: g } : x,
                              ),
                            );
                          }}
                        />
                      </td>
                      <td className="num-col">{it.kcal}</td>
                      <td className="num-col hide-mobile">
                        {it.prot} / {it.cho} / {it.fat}
                      </td>
                      <td style={{ textAlign: 'right' }}>
                        <button
                          type="button"
                          className="icon-btn"
                          aria-label={`Quitar ${it.name}`}
                          onClick={() =>
                            setIngredients((prev) => prev.filter((x) => x.foodId !== it.foodId))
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
          )}
        </div>

        <div className="well">
          <div className="stat-row" style={{ border: 0, padding: 0 }}>
            <div className="stat-item">
              <span className="stat-label">Peso total</span>
              <span className="stat-value">
                {preview.totalGrams}
                <span className="stat-unit">g</span>
              </span>
            </div>
            <div className="stat-item">
              <span className="stat-label">Energía</span>
              <span className="stat-value">
                {preview.kcal}
                <span className="stat-unit">kcal</span>
              </span>
            </div>
            <div className="stat-item">
              <span className="stat-label">Proteína</span>
              <span className="stat-value">
                {preview.prot}
                <span className="stat-unit">g</span>
              </span>
            </div>
            <div className="stat-item">
              <span className="stat-label">CH / Grasa</span>
              <span className="stat-value" style={{ fontSize: 'var(--text-base)' }}>
                {preview.cho} / {preview.fat}
                <span className="stat-unit">g</span>
              </span>
            </div>
          </div>
        </div>

        <div className="field">
          <label htmlFor="rcp-notes">Notas (opcional)</label>
          <input
            id="rcp-notes"
            type="text"
            className="input"
            placeholder="Ej. Sale 1 ración grande o 2 tuppers"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
          />
        </div>

        {error && (
          <p className="notice notice-error" role="alert">
            {error}
          </p>
        )}

        <div className="row-between">
          <button type="button" className="btn btn-quiet" onClick={onClose}>
            Cancelar
          </button>
          <button type="submit" className="btn">
            {editing ? 'Guardar cambios' : 'Guardar receta'}
          </button>
        </div>
      </form>
    </dialog>
  );
}
