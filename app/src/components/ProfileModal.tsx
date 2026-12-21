import { Download, Upload, X } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { exportStateJson, parseImportedState } from '../lib/storage';
import type { ActivityLevel, AppState, Goal, Sex, Somatotype, UserProfile } from '../types';

interface Props {
  open: boolean;
  state: AppState;
  onClose: () => void;
  onUpdateProfile: (profile: UserProfile) => void;
  onImportState: (state: AppState) => void;
}

export function ProfileModal({ open, state, onClose, onUpdateProfile, onImportState }: Props) {
  const ref = useRef<HTMLDialogElement>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const [draft, setDraft] = useState<UserProfile>(state.profile);
  const [feedback, setFeedback] = useState<string | null>(null);

  useEffect(() => {
    const dlg = ref.current;
    if (!dlg) return;
    if (open && !dlg.open) {
      setDraft(state.profile);
      setFeedback(null);
      dlg.showModal();
    } else if (!open && dlg.open) {
      dlg.close();
    }
  }, [open, state.profile]);

  function handleSave(e: React.FormEvent) {
    e.preventDefault();
    onUpdateProfile(draft);
    onClose();
  }

  async function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      const imported = parseImportedState(text);
      onImportState(imported);
      setFeedback('Copia importada correctamente.');
    } catch (err) {
      setFeedback(err instanceof Error ? err.message : 'No se pudo leer el archivo JSON.');
    }
    e.target.value = '';
  }

  return (
    <dialog
      ref={ref}
      className="app-dialog"
      aria-labelledby="profile-dialog-title"
      onCancel={(e) => {
        e.preventDefault();
        onClose();
      }}
      onClick={(e) => {
        if (e.target === ref.current) onClose();
      }}
    >
      <div className="dialog-head">
        <h2 id="profile-dialog-title">Perfil y copia de seguridad</h2>
        <button type="button" className="icon-btn" aria-label="Cerrar perfil" onClick={onClose}>
          <X size={18} />
        </button>
      </div>
      <div className="dialog-body">
        <form className="stack-md" onSubmit={handleSave}>
          <div className="field-grid">
            <div className="field">
              <label htmlFor="prof-sex">Sexo</label>
              <select
                id="prof-sex"
                className="select"
                value={draft.sex}
                onChange={(e) => setDraft({ ...draft, sex: e.target.value as Sex })}
              >
                <option value="hombre">Hombre</option>
                <option value="mujer">Mujer</option>
              </select>
            </div>
            <div className="field">
              <label htmlFor="prof-age">Edad (años)</label>
              <input
                id="prof-age"
                className="input mono"
                type="number"
                min={14}
                max={100}
                value={draft.age}
                onChange={(e) => setDraft({ ...draft, age: Number(e.target.value) || 30 })}
              />
            </div>
            <div className="field">
              <label htmlFor="prof-height">Altura (cm)</label>
              <input
                id="prof-height"
                className="input mono"
                type="number"
                min={120}
                max={230}
                value={draft.heightCm}
                onChange={(e) => setDraft({ ...draft, heightCm: Number(e.target.value) || 170 })}
              />
            </div>
          </div>

          <div className="field-grid">
            <div className="field">
              <label htmlFor="prof-soma">Somatotipo (Plan Rx)</label>
              <select
                id="prof-soma"
                className="select"
                value={draft.somatotype}
                onChange={(e) => setDraft({ ...draft, somatotype: e.target.value as Somatotype })}
              >
                <option value="ectomorfo">Ectomorfo</option>
                <option value="mesomorfo">Mesomorfo</option>
                <option value="endomorfo">Endomorfo</option>
              </select>
            </div>
            <div className="field">
              <label htmlFor="prof-act">Actividad semanal</label>
              <select
                id="prof-act"
                className="select"
                value={draft.activityLevel}
                onChange={(e) =>
                  setDraft({ ...draft, activityLevel: e.target.value as ActivityLevel })
                }
              >
                <option value="baja">Baja (1-3 días)</option>
                <option value="moderada">Moderada (3-5 días)</option>
                <option value="intensa">Intensa (más de 5 días)</option>
              </select>
            </div>
            <div className="field">
              <label htmlFor="prof-goal">Objetivo actual</label>
              <select
                id="prof-goal"
                className="select"
                value={draft.goal}
                onChange={(e) => setDraft({ ...draft, goal: e.target.value as Goal })}
              >
                <option value="perdida_grasa">Pérdida de grasa</option>
                <option value="mantenimiento">Mantenimiento</option>
                <option value="volumen">Volumen limpio</option>
                <option value="recomposicion">Recomposición</option>
              </select>
            </div>
          </div>

          <div className="row-between">
            <p style={{ fontSize: 'var(--text-xs)', color: 'var(--color-muted)' }}>
              Tus datos se guardan solo en este navegador.
            </p>
            <button type="submit" className="btn">
              Guardar perfil
            </button>
          </div>
        </form>

        <hr className="divider" />

        <div className="stack-sm">
          <h3>Copia de seguridad local</h3>
          <p style={{ fontSize: 'var(--text-sm)', color: 'var(--color-muted)' }}>
            Exporta un archivo JSON para guardar tus entrenamientos, comidas y peso o pasarlos entre móvil y ordenador.
          </p>
          <div className="row-wrap">
            <button type="button" className="btn btn-quiet" onClick={() => exportStateJson(state)}>
              <Download size={16} />
              Exportar JSON
            </button>
            <button
              type="button"
              className="btn btn-quiet"
              onClick={() => fileRef.current?.click()}
            >
              <Upload size={16} />
              Importar JSON
            </button>
            <input
              ref={fileRef}
              type="file"
              accept="application/json,.json"
              className="sr-only"
              onChange={handleFileChange}
            />
          </div>
          {feedback && <p className="notice">{feedback}</p>}
        </div>
      </div>
    </dialog>
  );
}
