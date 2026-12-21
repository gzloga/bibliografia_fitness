import { Plus, X } from 'lucide-react';
import { useEffect, useRef } from 'react';
import { mediaUrl } from '../lib/dataLoader';
import type { AppCatalog, Exercise, KbScalingEntry } from '../types';

interface Props {
  exercise: Exercise | null;
  catalog: AppCatalog;
  onClose: () => void;
  onSelectVariant: (exerciseId: string) => void;
  onAddToToday: (exerciseId: string) => void;
  onReplaceInToday?: (exerciseId: string) => void;
}

export function ExerciseDetailDialog({
  exercise,
  catalog,
  onClose,
  onSelectVariant,
  onAddToToday,
  onReplaceInToday,
}: Props) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dlg = ref.current;
    if (!dlg) return;
    if (exercise && !dlg.open) {
      dlg.showModal();
    } else if (!exercise && dlg.open) {
      dlg.close();
    }
  }, [exercise]);

  const scaling: KbScalingEntry | undefined = exercise
    ? catalog.kettlebell.scaling_matrix.find((s) => s.exercise_id === exercise.id)
    : undefined;

  return (
    <dialog
      ref={ref}
      className="app-dialog"
      aria-labelledby="ex-dialog-title"
      onCancel={(e) => {
        e.preventDefault();
        onClose();
      }}
      onClick={(e) => {
        if (e.target === ref.current) onClose();
      }}
    >
      {exercise && (
        <>
          <div className="dialog-head">
            <h2 id="ex-dialog-title">{exercise.name}</h2>
            <button type="button" className="icon-btn" aria-label="Cerrar ficha" onClick={onClose}>
              <X size={18} />
            </button>
          </div>
          <div className="dialog-body">
            <div className="row-wrap">
              <span className="chip">{exercise.movement_pattern}</span>
              <span className="chip">{exercise.category}</span>
              <span className="chip">{exercise.difficulty}</span>
              {exercise.unilateral && <span className="chip chip-warn">Unilateral</span>}
              {exercise.equipment.map((eq) => (
                <span key={eq} className="chip">
                  {eq.replace(/_/g, ' ')}
                </span>
              ))}
            </div>

            {exercise.images.length > 0 && (
              <div className="media-grid">
                {exercise.images.slice(0, 4).map((img, idx) => (
                  <figure key={img} className="media-figure">
                    <img
                      src={mediaUrl(img)}
                      alt={`Ejecución de ${exercise.name}`}
                      loading={idx === 0 ? 'eager' : 'lazy'}
                    />
                  </figure>
                ))}
              </div>
            )}

            {exercise.primary_muscles.length > 0 && (
              <div className="stack-sm">
                <h3>Músculos principales</h3>
                <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-ink-2)' }}>
                  {exercise.primary_muscles.map((m) => m.replace(/_/g, ' ')).join(', ')}
                </p>
              </div>
            )}

            {exercise.cues.length > 0 && (
              <div className="stack-sm">
                <h3>Claves de ejecución</h3>
                <ul className="bullet-list">
                  {exercise.cues.map((c, idx) => (
                    <li key={idx}>{c}</li>
                  ))}
                </ul>
              </div>
            )}

            {exercise.common_mistakes.length > 0 && (
              <div className="stack-sm">
                <h3>Errores comunes</h3>
                <ul className="bullet-list">
                  {exercise.common_mistakes.map((m, idx) => (
                    <li key={idx}>{m}</li>
                  ))}
                </ul>
              </div>
            )}

            {scaling && (
              <div className="well">
                <h3>Escalado Efecto Kettlebell</h3>
                <div className="row-wrap">
                  {scaling.easier && catalog.exerciseMap[scaling.easier] && (
                    <button
                      type="button"
                      className="btn btn-quiet btn-sm"
                      onClick={() =>
                        onReplaceInToday
                          ? onReplaceInToday(scaling.easier!)
                          : onSelectVariant(scaling.easier!)
                      }
                    >
                      Más fácil: {catalog.exerciseMap[scaling.easier].name}
                    </button>
                  )}
                  {scaling.harder && catalog.exerciseMap[scaling.harder] && (
                    <button
                      type="button"
                      className="btn btn-quiet btn-sm"
                      onClick={() =>
                        onReplaceInToday
                          ? onReplaceInToday(scaling.harder!)
                          : onSelectVariant(scaling.harder!)
                      }
                    >
                      Más difícil: {catalog.exerciseMap[scaling.harder].name}
                    </button>
                  )}
                  {scaling.bodyweight && <span className="chip">Opción peso corporal</span>}
                  {scaling.double_kb && <span className="chip chip-ok">Admite doble kettlebell</span>}
                </div>
              </div>
            )}

            {exercise.variants && exercise.variants.length > 0 && (
              <div className="stack-sm">
                <h3>Variantes relacionadas</h3>
                <div className="row-wrap">
                  {exercise.variants.map((vid) => {
                    const target = catalog.exerciseMap[vid];
                    if (!target) return null;
                    return (
                      <button
                        key={vid}
                        type="button"
                        className="btn btn-quiet btn-sm"
                        onClick={() => onSelectVariant(vid)}
                      >
                        {target.name}
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            <hr className="divider" />
            <div className="row-between">
              <span style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
                Fuente: {exercise.sources.map((s) => (s === 'barra_libre' ? 'Barra Libre' : 'Efecto Kettlebell')).join(', ')}
              </span>
              <button
                type="button"
                className="btn"
                onClick={() => {
                  onAddToToday(exercise.id);
                  onClose();
                }}
              >
                <Plus size={16} />
                Añadir a hoy
              </button>
            </div>
          </div>
        </>
      )}
    </dialog>
  );
}
