import type {
  ActivePlan,
  AppCatalog,
  BarraLibrePhase,
  PlannedWorkout,
  ProgramItemRaw,
} from '../types';

const DAY_KEYS = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'] as const;
const DAY_LABELS: Record<string, string> = {
  mon: 'Lunes',
  tue: 'Martes',
  wed: 'Miércoles',
  thu: 'Jueves',
  fri: 'Viernes',
  sat: 'Sábado',
  sun: 'Domingo',
};

function parseRest(rest: number | number[] | undefined, fallback = 90): number {
  if (typeof rest === 'number') return rest;
  if (Array.isArray(rest) && rest.length > 0) return rest[0];
  return fallback;
}

function resolveBlItems(
  items: ProgramItemRaw[] | undefined,
  defaultRest: number,
): PlannedWorkout['exercises'] {
  if (!items) return [];
  return items.map((it) => ({
    exerciseId: it.exercise_id,
    sets: it.sets ?? 3,
    reps: it.reps !== undefined ? String(it.reps) : undefined,
    durationSeconds: it.duration_seconds,
    perSide: it.per_side,
    restSeconds: it.rest_seconds ?? defaultRest,
    note: it.load_rule || it.notes,
  }));
}

export interface BlScheduleSlot {
  dayKey: string;
  dayLabel: string;
  sessionCode: string;
}

export function getBlWeekSlots(phase: BarraLibrePhase, week: number): BlScheduleSlot[] {
  if (phase.schedule_8_weeks && phase.schedule_8_weeks.length > 0) {
    const idx = Math.max(0, Math.min(phase.schedule_8_weeks.length - 1, week - 1));
    const row = phase.schedule_8_weeks[idx];
    return DAY_KEYS.filter((k) => row[k]).map((k) => ({
      dayKey: k,
      dayLabel: DAY_LABELS[k],
      sessionCode: String(row[k]),
    }));
  }
  if (phase.schedule_4_weeks && phase.schedule_4_weeks.length > 0) {
    const idx = Math.max(0, Math.min(phase.schedule_4_weeks.length - 1, week - 1));
    const row = phase.schedule_4_weeks[idx];
    return DAY_KEYS.filter((k) => row[k]).map((k) => ({
      dayKey: k,
      dayLabel: DAY_LABELS[k],
      sessionCode: String(row[k]),
    }));
  }
  const base = phase.weekly_schedule_default ?? phase.weekly_schedule ?? {};
  return DAY_KEYS.filter((k) => base[k]).map((k) => ({
    dayKey: k,
    dayLabel: DAY_LABELS[k],
    sessionCode: String(base[k]),
  }));
}

export function resolvePlannedWorkout(
  plan: ActivePlan,
  catalog: AppCatalog,
): PlannedWorkout | null {
  if (plan.programId === 'efecto_kettlebell') {
    const kb = catalog.kettlebell;
    const weekIdx = Math.max(0, Math.min(kb.weeks.length - 1, plan.week - 1));
    const week = kb.weeks[weekIdx];
    const dayIdx = Math.max(0, Math.min(week.days.length - 1, plan.dayIndex));
    const day = week.days[dayIdx];
    const block = kb.blocks.find((b) => b.id === week.block);

    const warmupOpt = kb.session_components.warmup.options[0];
    const warmupItems = warmupOpt
      ? warmupOpt.items.map((it) => {
          if (typeof it === 'string') return it;
          const name = catalog.exerciseMap[it.exercise_id]?.name ?? it.exercise_id;
          const qty = it.duration_seconds ? `${it.duration_seconds} s` : `${it.reps ?? ''} reps`;
          return `${name}: ${qty}`.trim();
        })
      : [];

    const exercises: PlannedWorkout['exercises'] = day.items.map((it) => {
      const noteParts: string[] = [];
      if (it.notes) noteParts.push(it.notes);
      if (day.format && day.rounds) noteParts.push(`${day.rounds} rondas (${day.format})`);
      if (it.duration_minutes) {
        const dm = Array.isArray(it.duration_minutes)
          ? `${it.duration_minutes[0]}-${it.duration_minutes[1]} min`
          : `${it.duration_minutes} min`;
        noteParts.push(dm);
      }
      return {
        exerciseId: it.exercise_id,
        sets: it.sets ?? day.rounds ?? 1,
        reps: it.reps !== undefined ? String(it.reps) : undefined,
        durationSeconds: it.duration_seconds,
        perSide: it.per_side,
        restSeconds: day.rest_between_rounds_seconds ?? 60,
        note: noteParts.length > 0 ? noteParts.join('. ') : day.notes,
      };
    });

    return {
      title: `Efecto Kettlebell: Semana ${week.week}, ${day.name}`,
      subtitle: block ? block.name : week.block,
      warmupItems,
      exercises,
      planRef: { programId: 'efecto_kettlebell', week: week.week, dayIndex: dayIdx },
    };
  }

  // Barra Libre
  const bl = catalog.barraLibre;
  const phaseId = plan.phaseId ?? bl.phases[0].id;
  const warmupItems = bl.warmup_protocol.example_scheme.map(
    (w) => `${w.sets} × ${w.reps} (${w.load_note})`,
  );

  if (phaseId === bl.texas_method.id) {
    const dayKeys = Object.keys(bl.texas_method.days);
    const dayIdx = Math.max(0, Math.min(dayKeys.length - 1, plan.dayIndex));
    const sess = bl.texas_method.days[dayKeys[dayIdx]];
    return {
      title: `Método Texas: ${sess.name}`,
      subtitle: `Semana ${plan.week}`,
      warmupItems,
      exercises: resolveBlItems(sess.exercises, parseRest(sess.rest_seconds, 180)),
      planRef: { programId: 'barra_libre', phaseId, week: plan.week, dayIndex: dayIdx },
    };
  }

  const phase = bl.phases.find((p) => p.id === phaseId) ?? bl.phases[0];
  const slots = getBlWeekSlots(phase, plan.week);
  if (slots.length === 0) return null;
  const dayIdx = Math.max(0, Math.min(slots.length - 1, plan.dayIndex));
  const slot = slots[dayIdx];
  const code = slot.sessionCode;

  // Check regular sessions
  const regular = phase.sessions[code];
  if (regular) {
    const defaultRest = parseRest(regular.default_rest_seconds, 120);
    const items: PlannedWorkout['exercises'] = [];
    if (regular.exercises) {
      items.push(...resolveBlItems(regular.exercises, defaultRest));
    }
    if (regular.extra_exercises) {
      items.push(...resolveBlItems(regular.extra_exercises, 90));
    }
    if (regular.density_blocks) {
      for (const blk of regular.density_blocks) {
        const ids = blk.pair ?? blk.alternating_single_exercise ?? [];
        for (const eid of ids) {
          items.push({
            exerciseId: eid,
            sets: 3,
            reps: '5',
            restSeconds: 60,
            note: `Bloque densidad ${blk.duration_minutes} min. ${blk.notes ?? ''}`.trim(),
          });
        }
      }
    }
    return {
      title: `${phase.name}: ${regular.name}`,
      subtitle: `Semana ${plan.week}, ${slot.dayLabel}`,
      warmupItems,
      exercises: items,
      planRef: { programId: 'barra_libre', phaseId: phase.id, week: plan.week, dayIndex: dayIdx },
    };
  }

  // Check HIIT sessions
  const hiit = phase.hiit_sessions?.find((h) => h.id === code);
  if (hiit) {
    return {
      title: `${phase.name}: ${hiit.id}`,
      subtitle: `Semana ${plan.week}, ${slot.dayLabel} (${hiit.format})`,
      warmupItems,
      exercises: hiit.items.map((it) => ({
        exerciseId: it.exercise_id,
        sets: hiit.rounds ?? 1,
        reps: it.reps !== undefined ? String(it.reps) : undefined,
        durationSeconds: it.duration_seconds,
        restSeconds: 45,
        note: it.notes,
      })),
      planRef: { programId: 'barra_libre', phaseId: phase.id, week: plan.week, dayIndex: dayIdx },
    };
  }

  // Check complexes (Fase III)
  const complex = phase.barbell_complexes?.find((c) => c.id === code);
  if (complex) {
    return {
      title: `${phase.name}: Complejo ${complex.id}`,
      subtitle: `Semana ${plan.week}, ${slot.dayLabel} (${complex.rounds} rondas)`,
      warmupItems,
      exercises: complex.items.map((it) => ({
        exerciseId: it.exercise_id,
        sets: complex.rounds,
        reps: it.reps !== undefined ? String(it.reps) : undefined,
        restSeconds: complex.rest_between_rounds_seconds ?? 120,
        note: complex.load_rule,
      })),
      planRef: { programId: 'barra_libre', phaseId: phase.id, week: plan.week, dayIndex: dayIdx },
    };
  }

  // Check warrior sessions (Fase III)
  const warrior = phase.warrior_sessions?.find((w) => w.id === code);
  if (warrior) {
    const items = warrior.calisthenics_hiit
      ? warrior.calisthenics_hiit.items.map((it) => ({
          exerciseId: it.exercise_id,
          sets: warrior.calisthenics_hiit?.rounds ?? 4,
          reps: it.reps !== undefined ? String(it.reps) : undefined,
          durationSeconds: it.duration_seconds,
          restSeconds: 60,
          note: warrior.sequence.join(' / '),
        }))
      : [];
    return {
      title: `${phase.name}: Sesión ${warrior.id}`,
      subtitle: `Semana ${plan.week}, ${slot.dayLabel}`,
      warmupItems,
      exercises: items,
      planRef: { programId: 'barra_libre', phaseId: phase.id, week: plan.week, dayIndex: dayIdx },
    };
  }

  // Fallback for potencia_hiit slot in Fase II
  const fallbackSess = phase.sessions.potencia_hiit ?? Object.values(phase.sessions)[0];
  return {
    title: `${phase.name}: ${fallbackSess?.name ?? code}`,
    subtitle: `Semana ${plan.week}, ${slot.dayLabel}`,
    warmupItems,
    exercises: resolveBlItems(fallbackSess?.exercises, 90),
    planRef: { programId: 'barra_libre', phaseId: phase.id, week: plan.week, dayIndex: dayIdx },
  };
}

export function advancePlan(plan: ActivePlan, catalog: AppCatalog): ActivePlan {
  if (plan.programId === 'efecto_kettlebell') {
    const week = catalog.kettlebell.weeks[plan.week - 1];
    const maxDays = week?.days.length ?? 4;
    if (plan.dayIndex + 1 < maxDays) {
      return { ...plan, dayIndex: plan.dayIndex + 1 };
    }
    const nextWeek = plan.week < catalog.kettlebell.weeks.length ? plan.week + 1 : 1;
    return { ...plan, week: nextWeek, dayIndex: 0 };
  }

  const bl = catalog.barraLibre;
  const phaseId = plan.phaseId ?? bl.phases[0].id;
  if (phaseId === bl.texas_method.id) {
    const count = Object.keys(bl.texas_method.days).length;
    if (plan.dayIndex + 1 < count) return { ...plan, dayIndex: plan.dayIndex + 1 };
    return { ...plan, week: plan.week + 1, dayIndex: 0 };
  }

  const phase = bl.phases.find((p) => p.id === phaseId) ?? bl.phases[0];
  const slots = getBlWeekSlots(phase, plan.week);
  if (plan.dayIndex + 1 < slots.length) {
    return { ...plan, dayIndex: plan.dayIndex + 1 };
  }
  const maxWeeks =
    phase.schedule_8_weeks?.length ??
    phase.schedule_4_weeks?.length ??
    phase.duration_weeks_default ??
    8;
  const nextWeek = plan.week < maxWeeks ? plan.week + 1 : 1;
  return { ...plan, week: nextWeek, dayIndex: 0 };
}

export function getPhaseWeekCount(phase: BarraLibrePhase): number {
  return (
    phase.schedule_8_weeks?.length ??
    phase.schedule_4_weeks?.length ??
    phase.duration_weeks_default ??
    8
  );
}
