import { Pause, Play, RotateCcw, Timer } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';

type TimerMode = 'rest' | 'tabata';

function playBeep() {
  try {
    const AudioCtx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.value = 660;
    gain.gain.value = 0.08;
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + 0.18);
  } catch {
    // Ignore audio errors on locked devices
  }
}

function formatTime(sec: number): string {
  const s = Math.max(0, sec);
  const m = Math.floor(s / 60);
  const r = s % 60;
  return `${String(m).padStart(2, '0')}:${String(r).padStart(2, '0')}`;
}

export function RestTimer() {
  const [mode, setMode] = useState<TimerMode>('rest');
  const [presetSec, setPresetSec] = useState(90);
  const [remaining, setRemaining] = useState(90);
  const [running, setRunning] = useState(false);
  const [tabataRound, setTabataRound] = useState(1);
  const [tabataWork, setTabataWork] = useState(true);
  const endRef = useRef(0);

  useEffect(() => {
    if (!running) return;
    endRef.current = Date.now() + remaining * 1000;
    const id = window.setInterval(() => {
      const next = Math.ceil((endRef.current - Date.now()) / 1000);
      if (next <= 0) {
        playBeep();
        if (mode === 'tabata') {
          if (tabataWork) {
            setTabataWork(false);
            setRemaining(10);
            endRef.current = Date.now() + 10000;
          } else if (tabataRound < 8) {
            setTabataRound((r) => r + 1);
            setTabataWork(true);
            setRemaining(20);
            endRef.current = Date.now() + 20000;
          } else {
            setRunning(false);
            setRemaining(0);
          }
        } else {
          setRunning(false);
          setRemaining(0);
        }
      } else {
        setRemaining(next);
      }
    }, 250);
    return () => window.clearInterval(id);
  }, [running, mode, tabataWork, tabataRound]);

  function startRest(sec: number) {
    setMode('rest');
    setPresetSec(sec);
    setRemaining(sec);
    setRunning(true);
  }

  function startTabata() {
    setMode('tabata');
    setTabataRound(1);
    setTabataWork(true);
    setRemaining(20);
    setRunning(true);
  }

  function reset() {
    setRunning(false);
    if (mode === 'tabata') {
      setTabataRound(1);
      setTabataWork(true);
      setRemaining(20);
    } else {
      setRemaining(presetSec);
    }
  }

  return (
    <div className="timer-bar" aria-label="Temporizador de entrenamiento">
      <div className="row-wrap" style={{ gap: '12px' }}>
        <Timer size={20} aria-hidden="true" />
        <div>
          <div className="timer-display" role="timer" aria-live="off">
            {formatTime(remaining)}
          </div>
          <div className="timer-phase">
            {mode === 'tabata'
              ? `Tabata ronda ${tabataRound}/8 (${tabataWork ? 'Trabajo 20 s' : 'Descanso 10 s'})`
              : remaining === 0
                ? 'Descanso completado'
                : `Descanso ${presetSec} s`}
          </div>
        </div>
      </div>

      <div className="row-wrap">
        {[60, 90, 120, 180].map((sec) => (
          <button
            key={sec}
            type="button"
            className={`btn btn-sm ${mode === 'rest' && presetSec === sec ? 'btn-soft' : 'btn-quiet'}`}
            onClick={() => startRest(sec)}
          >
            {sec} s
          </button>
        ))}
        <button
          type="button"
          className={`btn btn-sm ${mode === 'tabata' ? 'btn-soft' : 'btn-quiet'}`}
          onClick={startTabata}
        >
          Tabata
        </button>
        <button
          type="button"
          className="icon-btn"
          aria-label={running ? 'Pausar temporizador' : 'Iniciar temporizador'}
          onClick={() => {
            if (remaining === 0) reset();
            setRunning((v) => !v);
          }}
        >
          {running ? <Pause size={16} /> : <Play size={16} />}
        </button>
        <button
          type="button"
          className="icon-btn"
          aria-label="Reiniciar temporizador"
          onClick={reset}
        >
          <RotateCcw size={16} />
        </button>
      </div>
    </div>
  );
}
