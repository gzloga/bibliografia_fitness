import { X } from 'lucide-react';
import { useEffect, useRef } from 'react';
import type { BedcaFood, NutrientMeta } from '../types';

interface Props {
  food: BedcaFood | null;
  nutrientsMeta: NutrientMeta[];
  onClose: () => void;
}

const MACRO_LABELS: Array<{ key: string; label: string; unit: string }> = [
  { key: 'kcal', label: 'Energía', unit: 'kcal' },
  { key: 'prot', label: 'Proteína', unit: 'g' },
  { key: 'cho', label: 'Carbohidratos', unit: 'g' },
  { key: 'sugar', label: 'Azúcares totales', unit: 'g' },
  { key: 'starch', label: 'Almidón', unit: 'g' },
  { key: 'fibt', label: 'Fibra', unit: 'g' },
  { key: 'fat', label: 'Grasa total', unit: 'g' },
  { key: 'fasat', label: 'Grasas saturadas', unit: 'g' },
  { key: 'fams', label: 'Grasas monoinsaturadas', unit: 'g' },
  { key: 'fapu', label: 'Grasas poliinsaturadas', unit: 'g' },
  { key: 'chorl', label: 'Colesterol', unit: 'mg' },
  { key: 'water', label: 'Agua', unit: 'g' },
  { key: 'alc', label: 'Alcohol', unit: 'g' },
];

export function FoodDetailDialog({ food, nutrientsMeta, onClose }: Props) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dlg = ref.current;
    if (!dlg) return;
    if (food && !dlg.open) dlg.showModal();
    else if (!food && dlg.open) dlg.close();
  }, [food]);

  const vitamins = nutrientsMeta.filter((n) => n.group === 'vitamina');
  const minerals = nutrientsMeta.filter((n) => n.group === 'mineral');
  const extras = nutrientsMeta.filter((n) => n.group === 'extra');

  return (
    <dialog
      ref={ref}
      className="app-dialog"
      aria-labelledby="food-dialog-title"
      onCancel={(e) => {
        e.preventDefault();
        onClose();
      }}
      onClick={(e) => {
        if (e.target === ref.current) onClose();
      }}
    >
      {food && (
        <>
          <div className="dialog-head">
            <div>
              <h2 id="food-dialog-title">{food.name}</h2>
              <p style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                Valores por 100 g de porción comestible (BEDCA #{food.id}, parte comestible {Math.round(food.ep * 100)} %)
              </p>
            </div>
            <button type="button" className="icon-btn" aria-label="Cerrar ficha de alimento" onClick={onClose}>
              <X size={18} />
            </button>
          </div>
          <div className="dialog-body">
            <div className="stack-sm">
              <h3>Macronutrientes y proximales</h3>
              <table className="data-table">
                <tbody>
                  {MACRO_LABELS.map((item) => {
                    const val = food.m[item.key];
                    return (
                      <tr key={item.key}>
                        <td>{item.label}</td>
                        <td className="num-col">
                          {val !== undefined ? `${val} ${item.unit}` : 'Sin dato'}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>

            <div className="stack-sm">
              <h3>Vitaminas</h3>
              <table className="data-table">
                <tbody>
                  {vitamins.map((v) => {
                    const val = food.v[v.key];
                    return (
                      <tr key={v.key}>
                        <td>{v.label}</td>
                        <td className="num-col">
                          {val !== undefined ? `${val} ${v.unit}` : 'Sin dato'}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>

            <div className="stack-sm">
              <h3>Minerales</h3>
              <table className="data-table">
                <tbody>
                  {minerals.map((m) => {
                    const val = food.min[m.key];
                    return (
                      <tr key={m.key}>
                        <td>{m.label}</td>
                        <td className="num-col">
                          {val !== undefined ? `${val} ${m.unit}` : 'Sin dato'}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>

            {food.extra && Object.keys(food.extra).length > 0 && (
              <div className="stack-sm">
                <h3>Ácidos grasos omega-3</h3>
                <table className="data-table">
                  <tbody>
                    {extras.map((ex) => {
                      const val = food.extra?.[ex.key];
                      if (val === undefined) return null;
                      return (
                        <tr key={ex.key}>
                          <td>{ex.label}</td>
                          <td className="num-col">
                            {val} {ex.unit}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}

            <p style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
              Fuente: AESAN/BEDCA Base de Datos Española de Composición de Alimentos v1.0 (2010).
            </p>
          </div>
        </>
      )}
    </dialog>
  );
}
