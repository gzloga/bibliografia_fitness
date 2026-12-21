"""Build data/programs/barra_libre.json and data/programs/efecto_kettlebell.json."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROG_DIR = ROOT / "data" / "programs"
PROG_DIR.mkdir(parents=True, exist_ok=True)


def build_barra_libre() -> dict:
    return {
        "schema_version": "1.0",
        "program_id": "barra_libre",
        "name": "Barra Libre",
        "source": "kupdf.net_338118235-barralibre-fitness-revolucionariopdf.pdf",
        "author": "Fitness Revolucionario (Marcos Vázquez)",
        "equipment_required": ["barra_olimpica", "discos", "rack_o_jaula", "banco", "barra_dominadas", "paralelas"],
        "equipment_optional": ["kettlebell", "cuerda", "magnesio", "cinturon", "correas", "mancuernas"],
        "strength_standards": {
            "description": "Criterios mínimos (1RM respecto al peso corporal) para considerar superado el nivel novato.",
            "novice_to_intermediate_1rm_ratios": {
                "barbell_squat": 1.5,
                "barbell_deadlift": 1.8,
                "barbell_bench_press": 1.0,
                "barbell_overhead_press": 0.75,
            },
            "example_bodyweight_kg": 70,
            "example_targets_kg": {
                "barbell_squat": 105.0,
                "barbell_deadlift": 126.0,
                "barbell_bench_press": 70.0,
                "barbell_overhead_press": 52.5,
            },
            "comparison_table": [
                {"variable": "Complejidad del programa", "novato": "Baja", "intermedio": "Media"},
                {"variable": "Velocidad de recuperación", "novato": "Rápida", "intermedio": "Media"},
                {"variable": "Periodización", "novato": "Lineal", "intermedio": "Conjugada/Ondulante"},
                {"variable": "Volumen necesario para progresar", "novato": "Bajo", "intermedio": "Medio"},
                {"variable": "Frecuencia necesaria para progresar", "novato": "Baja", "intermedio": "Media"},
            ],
            "source_pages": [65, 66, 67, 68, 69],
        },
        "one_rm_estimation": {
            "formulas": [
                {"name": "Epley", "expression": "peso * repeticiones * 0.0333 + peso"},
                {"name": "Brzycki", "expression": "peso / (1.0278 - (0.0278 * repeticiones))"},
            ],
            "test_protocol": [
                {"reps": 3, "percent_1rm": 60},
                {"reps": 2, "percent_1rm": 70},
                {"reps": 2, "percent_1rm": 80},
                {"reps": 1, "percent_1rm": 90},
                {"reps": 1, "percent_1rm": 100},
            ],
            "on_success": "Subir máximo 3-5% e intentar un levantamiento adicional.",
            "on_failure": "Si no tenías 1RM real previo, probar 95%; si falla, usar 90%.",
            "safety_note": "No probar 1RM en press de banca o sentadilla sin ayudante o jaula de potencia.",
            "source_pages": [198, 199],
        },
        "warmup_protocol": {
            "description": "Series de calentamiento antes de las series de trabajo (referencia diario Barra Libre, pág. 250 / img_087.png).",
            "example_scheme": [
                {"sets": 2, "reps": 5, "load_note": "barra vacía (20 kg)"},
                {"sets": 1, "reps": 5, "load_note": "~40-50% del peso de trabajo"},
                {"sets": 1, "reps": 3, "load_note": "~60-70% del peso de trabajo"},
                {"sets": 1, "reps": 2, "load_note": "~80-85% del peso de trabajo"},
            ],
            "source_pages": [131, 132, 250],
        },
        "training_rules": {
            "tempo_default": "Bajada controlada, subida tan rápida como sea posible (2-3 s/rep total). Notación 4 dígitos: excéntrica:pausa_abajo:concéntrica:pausa_arriba.",
            "weekly_volume_reps_per_muscle_group": "30-50",
            "min_rest_between_same_muscle_days": 2,
            "session_duration_target_min": 60,
            "deload_between_phases_percent": "50-60% de la semana anterior manteniendo mismas sesiones",
            "full_break_frequency": "1 semana de descanso completo cada 4-6 meses",
            "source_pages": [54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 70, 71],
        },
        "return_after_break_protocol": [
            {"absence": "< 2 semanas", "action": "Repetir el último entrenamiento."},
            {"absence": "2 semanas a 2 meses", "action": "1 semana de descarga al 60-70% del 1RM."},
            {"absence": "> 2 meses", "action": "Si estabas en Fase II+, retomar Fase I hasta recuperar niveles de fuerza."},
        ],
        "phases": [
            {
                "id": "bl_fase_1_fuerza",
                "order": 1,
                "name": "Fase I: Fuerza",
                "type": "estructural",
                "duration_weeks_default": 8,
                "duration_weeks_range": [8, 16],
                "structure": "full_body_alternating_ab",
                "periodization": "lineal",
                "intermediate_alternative": "texas_method",
                "source_pages": [193, 194, 195, 196, 197, 198, 199, 200, 201, 202, 203, 204, 211, 212],
                "schedule_8_weeks": [
                    {"week": 1, "mon": "A", "tue": None, "wed": "B", "thu": None, "fri": "A", "sat": "HIIT-1", "sun": None},
                    {"week": 2, "mon": "B", "tue": None, "wed": "A", "thu": None, "fri": "B", "sat": "HIIT-2", "sun": None},
                    {"week": 3, "mon": "A", "tue": None, "wed": "B", "thu": None, "fri": "A", "sat": "HIIT-3", "sun": None},
                    {"week": 4, "mon": "B", "tue": None, "wed": "A", "thu": None, "fri": "B", "sat": "HIIT-4", "sun": None},
                    {"week": 5, "mon": "A", "tue": None, "wed": "B", "thu": None, "fri": "A", "sat": "HIIT-1", "sun": None},
                    {"week": 6, "mon": "B", "tue": None, "wed": "A", "thu": None, "fri": "B", "sat": "HIIT-2", "sun": None},
                    {"week": 7, "mon": "A", "tue": None, "wed": "B", "thu": None, "fri": "A", "sat": "HIIT-3", "sun": None},
                    {"week": 8, "mon": "B", "tue": None, "wed": "A", "thu": None, "fri": "B", "sat": "HIIT-4", "sun": None},
                ],
                "sessions": {
                    "A": {
                        "name": "Sesión A",
                        "type": "fuerza",
                        "default_rest_seconds": [120, 180],
                        "exercises": [
                            {"exercise_id": "barbell_squat", "sets": 3, "reps": "5", "rest_seconds": 120},
                            {"exercise_id": "barbell_bench_press", "sets": 3, "reps": "5", "rest_seconds": 120},
                            {"exercise_id": "barbell_deadlift", "sets": 2, "reps": "5", "rest_seconds": 120, "notes": "Solo 2 series por alto estrés al SNC."},
                            {"exercise_id": "pull_up", "sets": 3, "reps": "F", "rest_seconds": 120, "notes": "Al fallo; si >12 reps añadir lastre para estar en 8-10."},
                            {"exercise_id": "plank", "sets": 2, "duration_seconds": 120, "rest_seconds": 90},
                        ],
                    },
                    "B": {
                        "name": "Sesión B",
                        "type": "fuerza",
                        "default_rest_seconds": [120, 180],
                        "exercises": [
                            {"exercise_id": "barbell_squat", "sets": 3, "reps": "5", "rest_seconds": 120},
                            {"exercise_id": "barbell_overhead_press", "sets": 3, "reps": "5", "rest_seconds": 120},
                            {"exercise_id": "barbell_clean", "sets": 5, "reps": "3", "rest_seconds": 120, "notes": "5x3 para mantener foco técnico."},
                            {"exercise_id": "chin_up", "sets": 3, "reps": "F", "rest_seconds": 120, "notes": "Agarre supino al fallo; si >12 reps añadir lastre."},
                            {"exercise_id": "side_plank", "sets": 2, "duration_seconds": 60, "per_side": True, "rest_seconds": 60},
                        ],
                    },
                },
                "hiit_sessions": [
                    {
                        "id": "HIIT-1",
                        "equipment": ["peso_corporal", "barra_dominadas", "cuerda"],
                        "format": "3 rondas por tiempo",
                        "rounds": 3,
                        "rest_between_rounds_seconds": 0,
                        "items": [
                            {"exercise_id": "pull_up", "reps": "10", "notes": "Si no salen seguidas, dividir en las menos tandas posibles."},
                            {"exercise_id": "push_up", "reps": "20"},
                            {"exercise_id": "air_squat", "reps": "30"},
                            {"exercise_id": "mountain_climber", "reps": "40", "notes": "20 por pierna"},
                            {"exercise_id": "jump_rope", "reps": "50", "notes": "Alternativa: 50 elevaciones de rodilla"},
                        ],
                    },
                    {
                        "id": "HIIT-2",
                        "equipment": ["peso_corporal"],
                        "format": "5 rondas por intervalo (1 min trabajo cada ejercicio)",
                        "rounds": 5,
                        "rest_between_rounds_seconds": 60,
                        "items": [
                            {"exercise_id": "air_squat", "duration_seconds": 60},
                            {"exercise_id": "push_up", "duration_seconds": 60},
                            {"exercise_id": "burpee", "duration_seconds": 60},
                        ],
                    },
                    {
                        "id": "HIIT-3",
                        "equipment": ["kettlebell", "peso_corporal"],
                        "format": "3 rondas con 1 min descanso entre rondas",
                        "rounds": 3,
                        "rest_between_rounds_seconds": 60,
                        "items": [
                            {"exercise_id": "kb_thruster", "reps": "10", "notes": "Con 1 KB hacer por cada lado."},
                            {"exercise_id": "kb_swing", "reps": "15"},
                            {"exercise_id": "push_up", "reps": "20"},
                            {"exercise_id": "air_squat", "reps": "30"},
                            {"exercise_id": "burpee", "reps": "15"},
                            {"exercise_id": "kb_snatch", "reps": "10", "notes": "Con 1 KB hacer por cada lado."},
                        ],
                    },
                    {
                        "id": "HIIT-4",
                        "equipment": ["kettlebell", "barra_dominadas", "paralelas"],
                        "format": "3 rondas con 1 min descanso entre rondas",
                        "rounds": 3,
                        "rest_between_rounds_seconds": 60,
                        "items": [
                            {"exercise_id": "kb_snatch", "reps": "5", "per_side": True},
                            {"exercise_id": "kb_thruster", "reps": "5", "per_side": True},
                            {"exercise_id": "push_up", "reps": "10"},
                            {"exercise_id": "kb_high_pull", "reps": "5", "per_side": True},
                            {"exercise_id": "pull_up", "reps": "10"},
                            {"exercise_id": "kb_rack_squat", "reps": "5", "per_side": True},
                            {"exercise_id": "kb_one_arm_swing", "reps": "5", "per_side": True},
                            {"exercise_id": "burpee", "reps": "10"},
                            {"exercise_id": "kb_clean_press", "reps": "5", "per_side": True},
                            {"exercise_id": "dip", "reps": "10"},
                        ],
                    },
                ],
                "starting_weight_rules": {
                    "complete_beginner": "Empezar con barra vacía y subir 10-20 kg (sentadilla/peso muerto) o 5-10 kg (press banca/militar) hasta que baje la velocidad de la barra.",
                    "with_experience": "Estimar 5RM, restar 40% (x0.6) e ir subiendo conservadoramente hasta notar pérdida leve de velocidad.",
                },
                "progression_rules": {
                    "model": "linear_per_session",
                    "increments_kg": {
                        "month_1": {"barbell_squat": 5.0, "barbell_deadlift": 5.0, "barbell_bench_press": 2.5, "barbell_overhead_press": 2.5, "barbell_clean": 2.5},
                        "month_2": {"barbell_squat": 2.5, "barbell_deadlift": 2.5, "barbell_bench_press": 1.25, "barbell_overhead_press": 1.25, "barbell_clean": 1.25},
                    },
                    "min_plate_increment_kg": 2.5,
                    "on_clean_completion": "Aumentar peso en la siguiente sesión según tabla.",
                    "on_slow_grind_completion": "Aumentar la mitad del incremento.",
                    "on_incomplete_reps": "Mantener el mismo peso en la siguiente sesión.",
                    "stall_trigger": "3 sesiones seguidas sin poder aumentar peso (sin completar todas las reps).",
                },
                "stall_protocol": [
                    "1. Verificar nutrición (±5% calorías objetivo; en definición subir ligeramente unos días).",
                    "2. Verificar descanso (7-8 h sueño y evitar cardio/WODs extra).",
                    "3. Revisar técnica (grabarse frontal y lateral) y movilidad.",
                    "4. Descargar 10% el peso de ese ejercicio y reducir incrementos a la mitad (en press, moverlo al inicio 1-2 sesiones).",
                    "5. Si llevas >2 meses continuos, hacer semana de descarga al 60% del 5RM.",
                    "6. Si ya descargaste y estás cerca de estándares intermedios, pasar a Fase II.",
                ],
                "deload_protocol": {
                    "when": "Tras al menos 2 meses y antes de pasar a Fase II.",
                    "duration_weeks": 1,
                    "strength_load_percent": 60,
                    "hiit_replacement": "Cardio ligero 20-30 min",
                    "nutrition": "Calorías de mantenimiento",
                },
                "nutrition_ref": "barra_libre_nutrition_cycles (dieta inversa si procede + ciclos volumen/definición)",
                "supplements": [
                    {"name": "Proteína de suero (whey)", "dose": "20-25 g (1 scoop)", "timing": "post-entreno (descanso solo si falta proteína)"},
                    {"name": "Monohidrato de creatina", "dose": "5 g", "timing": "días de entrenamiento con el batido (sin fase de carga)"},
                ],
            },
            {
                "id": "bl_fase_2_hipertrofia",
                "order": 2,
                "name": "Fase II: Hipertrofia",
                "type": "estructural",
                "duration_weeks_default": 8,
                "duration_weeks_range": [8, 16],
                "structure": "upper_lower_split",
                "periodization": "ondulante",
                "source_pages": [213, 214, 215, 216, 217, 218, 219, 220, 221],
                "weekly_schedule_default": {
                    "mon": "torso_fuerza", "tue": "pierna_fuerza", "wed": None,
                    "thu": "torso_hipertrofia", "fri": "pierna_hipertrofia", "sat": "potencia_hiit", "sun": None,
                },
                "weekly_schedule_alt": {
                    "mon": "torso_fuerza", "tue": "pierna_hipertrofia", "wed": None,
                    "thu": "torso_hipertrofia", "fri": "pierna_fuerza", "sat": "potencia_hiit", "sun": None,
                },
                "sessions": {
                    "torso_fuerza": {
                        "name": "Torso Fuerza",
                        "type": "fuerza",
                        "default_rest_seconds": [120, 180],
                        "exercises": [
                            {"exercise_id": "barbell_bench_press", "sets": 3, "reps": "3-5"},
                            {"exercise_id": "barbell_overhead_press", "sets": 3, "reps": "3-5"},
                            {"exercise_id": "barbell_row", "sets": 3, "reps": "3-5"},
                            {"exercise_id": "barbell_javelin_press", "sets": 3, "reps": "3-5", "per_side": True, "notes": "Alternativa: mancuerna o kettlebell."},
                            {"exercise_id": "chin_up", "sets": 3, "reps": "5-8", "notes": "Usar lastre si aplica."},
                            {"exercise_id": "dip", "sets": 3, "reps": "5-8", "notes": "Usar lastre si aplica."},
                        ],
                        "extra_exercise": {"exercise_id": "barbell_shrug", "sets": 2, "reps": "8-10", "condition": "Terminar sesión en <45 min con energía."},
                    },
                    "pierna_fuerza": {
                        "name": "Pierna Fuerza",
                        "type": "fuerza",
                        "default_rest_seconds": [120, 180],
                        "exercises": [
                            {"exercise_id": "barbell_squat", "sets": 3, "reps": "3-5"},
                            {"exercise_id": "barbell_deadlift", "sets": 3, "reps": "3-5"},
                            {"exercise_id": "hanging_leg_raise", "sets": 3, "reps": "8-10"},
                            {"exercise_id": "barbell_sit_up", "sets": 3, "reps": "5"},
                        ],
                        "extra_exercise": {"exercise_id": "single_leg_squat", "sets": 2, "reps": "5", "per_side": True, "condition": "Terminar sesión en <45 min con energía."},
                    },
                    "torso_hipertrofia": {
                        "name": "Torso Hipertrofia",
                        "type": "hipertrofia",
                        "default_rest_seconds": [60, 120],
                        "exercises": [
                            {"exercise_id": "barbell_overhead_press", "sets": 4, "reps": "8-10"},
                            {"exercise_id": "barbell_bench_press", "sets": 4, "reps": "8-10", "notes": "Si banco regulable, inclinar las 2 últimas series."},
                            {"exercise_id": "pull_up", "sets": 3, "reps": "F"},
                            {"exercise_id": "clap_push_up", "sets": 4, "reps": "15", "notes": "Si >15, añadir mochila con peso o elevar pies."},
                            {"exercise_id": "barbell_bicep_curl", "sets": 4, "reps": "10-12", "notes": "Alternativa: mancuernas (reps por lado)."},
                        ],
                        "extra_exercise": {"exercise_id": "barbell_reverse_curl", "sets": 2, "reps": "10-12", "condition": "Terminar sesión en <45 min con energía."},
                    },
                    "pierna_hipertrofia": {
                        "name": "Pierna Hipertrofia",
                        "type": "hipertrofia",
                        "default_rest_seconds": [60, 120],
                        "exercises": [
                            {"exercise_id": "barbell_front_squat", "sets": 4, "reps": "8-10"},
                            {"exercise_id": "barbell_romanian_deadlift", "sets": 4, "reps": "8-10"},
                            {"exercise_id": "barbell_lunge", "sets": 4, "reps": "8-10", "notes": "Total por serie (4-5 por pierna)."},
                            {"exercise_id": "barbell_calf_raise", "sets": 4, "reps": "10-15"},
                            {"exercise_id": "barbell_roll_out", "sets": 4, "reps": "10", "notes": "Alternativa: rueda abdominal."},
                        ],
                        "extra_exercise": {"exercise_id": "barbell_unilateral_deadlift", "sets": 2, "reps": "6-8", "per_side": True, "condition": "Terminar sesión en <45 min con energía."},
                    },
                    "potencia_hiit": {
                        "name": "Potencia + HIIT",
                        "type": "potencia_hiit",
                        "exercises": [
                            {"exercise_id": "barbell_clean", "sets": 5, "reps": "3", "rest_seconds": 180, "notes": "Nota texto pág. 218 menciona 3x5; tabla pág. 216 indica 5x3. Descansar 3-5 min antes del HIIT."},
                        ],
                        "hiit_rotation_ref": "hiit_sessions",
                    },
                },
                "hiit_sessions": [
                    {
                        "id": "F2-HIIT-1",
                        "equipment": ["cuerda", "peso_corporal", "barra_dominadas"],
                        "format": "2 rondas por tiempo",
                        "rounds": 2,
                        "items": [
                            {"exercise_id": "jump_rope", "reps": "100", "notes": "Alternativa: 100 zancadas o correr en el sitio"},
                            {"exercise_id": "air_squat", "reps": "40"},
                            {"exercise_id": "crunches", "reps": "30"},
                            {"exercise_id": "push_up", "reps": "20", "notes": "Pies elevados"},
                            {"exercise_id": "pull_up", "reps": "10"},
                        ],
                    },
                    {
                        "id": "F2-HIIT-2",
                        "equipment": ["peso_corporal"],
                        "format": "3 rondas por tiempo",
                        "rounds": 3,
                        "items": [
                            {"exercise_id": "bodyweight_lunge", "reps": "40", "notes": "20 por pierna"},
                            {"exercise_id": "push_up", "reps": "30"},
                            {"exercise_id": "air_squat", "reps": "30"},
                            {"exercise_id": "burpee", "reps": "30"},
                        ],
                    },
                    {
                        "id": "F2-HIIT-3",
                        "equipment": ["kettlebell", "barra_dominadas", "cuerda"],
                        "format": "4 rondas con 1 min descanso entre rondas",
                        "rounds": 4,
                        "rest_between_rounds_seconds": 60,
                        "items": [
                            {"exercise_id": "kb_swing", "reps": "10"},
                            {"exercise_id": "knees_to_chest", "reps": "15"},
                            {"exercise_id": "pull_up", "reps": "10"},
                            {"exercise_id": "jump_rope", "reps": "100"},
                            {"exercise_id": "kb_renegade_row", "reps": "5", "per_side": True},
                            {"exercise_id": "push_up", "reps": "20"},
                        ],
                    },
                    {
                        "id": "F2-HIIT-4",
                        "equipment": ["kettlebell", "peso_corporal"],
                        "format": "Repeticiones descendentes 15-9-6 por tiempo",
                        "rep_scheme": [15, 9, 6],
                        "items": [
                            {"exercise_id": "kb_thruster", "reps": "15/9/6"},
                            {"exercise_id": "push_up", "reps": "15/9/6"},
                            {"exercise_id": "kb_swing", "reps": "15/9/6"},
                            {"exercise_id": "burpee", "reps": "15/9/6"},
                        ],
                    },
                ],
                "progression_rules": {
                    "model": "double_progression",
                    "strength_start": "3RM aproximado (rango 3-5 reps)",
                    "hypertrophy_start": "8RM aproximado (rango 8-10 / 10-12 / 10-15)",
                    "rule": "Mantener peso hasta completar el tope superior en todas las series (ej. 5,5,5). Al lograrlo, subir peso un ~5%.",
                    "example_evolution": ["3,3,2", "3,3,3", "4,3,3", "4,4,4", "5,4,4", "5,5,4", "5,5,5 (+5% peso)"],
                    "fallback": "Si tras subir peso no alcanzas 3 reps en la primera serie (en fuerza), reducir ligeramente.",
                },
                "deload_protocol": {
                    "when": "Si llevas ~2 meses sin descargar antes de iniciar Fase III.",
                    "duration_weeks": 1,
                    "strength_load_percent": 60,
                    "nutrition": "Dieta inversa hasta calorías de mantenimiento si venías de definición.",
                },
                "supplements": [
                    {"name": "Proteína de suero (whey)", "dose": "20-25 g", "timing": "post-entreno"},
                    {"name": "Monohidrato de creatina", "dose": "5 g", "timing": "días de entrenamiento"},
                ],
            },
            {
                "id": "bl_fase_3_definicion_maxima",
                "order": 3,
                "name": "Fase III: Definición Máxima",
                "type": "escultural",
                "duration_weeks_default": 4,
                "duration_weeks_max": 6,
                "cooldown_months_between_runs": 10,
                "structure": "full_body_ab_plus_complexes",
                "source_pages": [222, 223, 224, 225, 226, 227, 228, 229, 230, 231, 232, 233, 234],
                "contraindications": [
                    "Preparación inmediata de competición deportiva de fuerza/rendimiento.",
                    "Nivel de masa muscular todavía insuficiente (alargar Fase II primero).",
                    "Metabolismo ralentizado tras dieta hipocalórica prolongada.",
                ],
                "schedule_4_weeks": [
                    {"week": 1, "mon": "A", "tue": None, "wed": "B", "thu": None, "fri": "A", "sat": "COM-1", "sun": None},
                    {"week": 2, "mon": "B", "tue": None, "wed": "A", "thu": None, "fri": "B", "sat": "GUERR-1", "sun": None},
                    {"week": 3, "mon": "A", "tue": None, "wed": "B", "thu": None, "fri": "A", "sat": "COM-2", "sun": None},
                    {"week": 4, "mon": "B", "tue": None, "wed": "A", "thu": None, "fri": "B", "sat": "GUERR-2", "sun": None},
                ],
                "sessions": {
                    "A": {
                        "name": "Sesión A (Definición)",
                        "type": "fuerza_mantenimiento",
                        "exercises": [
                            {"exercise_id": "barbell_deadlift", "sets": 3, "reps": "4-6"},
                            {"exercise_id": "barbell_bench_press", "sets": 3, "reps": "4-6", "notes": "Alternar orden con press militar cada sesión."},
                            {"exercise_id": "barbell_overhead_press", "sets": 3, "reps": "4-6"},
                            {"exercise_id": "pull_up", "sets": 4, "reps": "F", "notes": "Lastre si >10 reps; alternar prono y supino."},
                        ],
                        "extra_exercise": {"exercise_id": "barbell_sit_up", "sets": 3, "reps": "5", "condition": "Terminar en <40 min con energía."},
                    },
                    "B": {
                        "name": "Sesión B (Definición)",
                        "type": "fuerza_mantenimiento",
                        "exercises": [
                            {"exercise_id": "barbell_squat", "sets": 3, "reps": "4-6"},
                            {"exercise_id": "barbell_row", "sets": 3, "reps": "4-6"},
                            {"exercise_id": "barbell_front_squat", "sets": 3, "reps": "4-6"},
                            {"exercise_id": "dip", "sets": 4, "reps": "F", "notes": "Lastre si >10 reps."},
                        ],
                        "extra_exercise": {"exercise_id": "barbell_roll_out", "sets": 3, "reps": "10", "condition": "Terminar en <40 min con energía."},
                    },
                },
                "barbell_complexes": [
                    {
                        "id": "COM-1",
                        "rounds": 4,
                        "rest_between_rounds_seconds": 120,
                        "load_rule": "65-70% del 1RM del movimiento más débil (normalmente push press).",
                        "items": [
                            {"exercise_id": "barbell_row", "reps": "5"},
                            {"exercise_id": "barbell_clean", "reps": "5"},
                            {"exercise_id": "barbell_front_squat", "reps": "5"},
                            {"exercise_id": "barbell_push_press", "reps": "5"},
                            {"exercise_id": "barbell_squat", "reps": "5"},
                        ],
                    },
                    {
                        "id": "COM-2",
                        "rounds": 4,
                        "rest_between_rounds_seconds": 120,
                        "load_rule": "65-70% del 1RM del movimiento más débil (normalmente push press).",
                        "items": [
                            {"exercise_id": "barbell_romanian_deadlift", "reps": "6"},
                            {"exercise_id": "barbell_row", "reps": "6"},
                            {"exercise_id": "barbell_clean", "reps": "6"},
                            {"exercise_id": "barbell_push_press", "reps": "6"},
                            {"exercise_id": "barbell_lunge", "reps": "6", "notes": "3 por pierna"},
                        ],
                    },
                ],
                "warrior_sessions": [
                    {
                        "id": "GUERR-1",
                        "sequence": [
                            "COM-1",
                            "Descanso 3-5 min",
                            "light_cardio (20 min al 60% FCM)",
                            "Descanso 3-5 min",
                            "HIIT calistenia: 4 rondas",
                        ],
                        "calisthenics_hiit": {
                            "rounds": 4,
                            "items": [
                                {"exercise_id": "air_squat", "reps": "10"},
                                {"exercise_id": "push_up", "reps": "10"},
                                {"exercise_id": "bodyweight_lunge", "reps": "10", "notes": "5 por pierna"},
                            ],
                        },
                    },
                    {
                        "id": "GUERR-2",
                        "sequence": [
                            "COM-2",
                            "Descanso 3-5 min",
                            "light_cardio (20 min al 60% FCM)",
                            "Descanso 3-5 min",
                            "HIIT calistenia: 3 rondas",
                        ],
                        "calisthenics_hiit": {
                            "rounds": 3,
                            "items": [
                                {"exercise_id": "burpee", "reps": "10"},
                                {"exercise_id": "air_squat", "reps": "10"},
                                {"exercise_id": "dip", "reps": "10"},
                                {"exercise_id": "hanging_leg_raise", "reps": "10"},
                            ],
                        },
                    },
                ],
                "progression_rules": {
                    "model": "double_progression_maintenance",
                    "range": "3x4 hasta 3x6",
                    "note": "Mantener la fuerza durante el mes agresivo ya se considera éxito.",
                },
                "nutrition_summary": {
                    "daily_calories_formula": "peso_kg * 22",
                    "weekly_refeed_day": "sábado (coincidiendo con complejos/guerrero)",
                    "refeed_calories": "+10-15% sobre mantenimiento con altos carbohidratos",
                    "intermittent_fasting_option": "16/8 opcional para mejorar adherencia",
                },
                "supplements": [
                    {"name": "BCAA", "dose": "4-6 g", "timing": "30 min antes del entrenamiento (opcional)"},
                    {"name": "Cafeína", "dose": "200 mg", "timing": "30 min antes del entrenamiento"},
                    {"name": "Proteína de suero", "dose": "PAUSAR (solo en día de recarga si hace falta)", "timing": "recarga"},
                    {"name": "Creatina", "dose": "PAUSAR durante toda la Fase III", "timing": "pausa"},
                ],
            },
            {
                "id": "bl_fase_4_ajustes",
                "order": 4,
                "name": "Fase IV: Ajustes",
                "type": "escultural",
                "duration_weeks_default": 4,
                "duration_weeks_range": [4, 8],
                "structure": "density_plus_lagging_areas",
                "periodization": "conjugada",
                "source_pages": [235, 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247],
                "weekly_schedule": {
                    "mon": "A (Densidad A + Retraso 1)",
                    "tue": "B (Densidad B Peso muerto + Retraso 2)",
                    "wed": None,
                    "thu": "A (Densidad A + Retraso 1)",
                    "fri": "B (Densidad B Sentadilla + Retraso 2)",
                    "sat": "light_cardio (opcional)",
                    "sun": None,
                },
                "density_method": {
                    "definition": "densidad = volumen_total_repeticiones / tiempo_constante",
                    "starting_load": "8-10RM aproximado (~70-75% del 1RM)",
                    "rep_strategy": "Empezar con series de 5 reps e ir bajando a 4, 3, 2, 1 según fatiga; sin descanso entre pareja antagonista.",
                    "rest_between_blocks_seconds": [180, 300],
                    "progression_rule": "Cuando el volumen total del bloque aumente un +20% respecto a la primera sesión, subir el peso un +5%.",
                    "example": "60 reps -> 62 -> 65 -> 68 -> 70 -> 72 (+20%) => subir peso +5%.",
                },
                "sessions": {
                    "A": {
                        "name": "Sesión A (Densidad + Retraso Zona 1)",
                        "density_blocks": [
                            {"duration_minutes": 10, "pair": ["barbell_overhead_press", "pull_up"], "notes": "Empuje vertical + tirón vertical."},
                            {"duration_minutes": 10, "pair": ["barbell_bench_press", "inverted_row"], "notes": "Empuje horizontal + tirón horizontal (ideal remo con otra barra)."},
                        ],
                        "lagging_zone_template": {"zone_slot": 1, "exercises_count": "2-3", "sets": 4, "reps": "8-12"},
                    },
                    "B": {
                        "name": "Sesión B (Densidad + Retraso Zona 2)",
                        "density_blocks": [
                            {"duration_minutes": 5, "alternating_single_exercise": ["barbell_deadlift", "barbell_squat"], "notes": "Alternar peso muerto (martes) y sentadilla (viernes)."},
                            {"duration_minutes": 10, "pair": ["barbell_front_squat", "kb_swing"], "alt_second": "hanging_leg_raise"},
                        ],
                        "lagging_zone_template": {"zone_slot": 2, "exercises_count": "2-3", "sets": 4, "reps": "8-12"},
                    },
                },
                "lagging_zone_exercise_suggestions": {
                    "brazos_triceps": ["dumbbell_overhead_tricep_ext", "barbell_skull_crusher", "close_grip_bench_press", "dip"],
                    "brazos_biceps": ["chin_up", "barbell_bicep_curl"],
                    "antebrazos": ["barbell_reverse_curl", "kb_farmers_walk", "towel_pull_up", "barbell_unilateral_curl"],
                    "pecho": ["dumbbell_fly", "dip"],
                    "hombros": ["dumbbell_lateral_raise", "face_pull", "barbell_javelin_press", "kb_press"],
                    "cuello_trapecios": ["barbell_shrug"],
                    "muslos_isquios": ["barbell_squat", "barbell_front_squat", "barbell_lunge", "barbell_romanian_deadlift"],
                    "pantorrillas": ["barbell_calf_raise"],
                },
                "nutrition_summary": "10-15 días de dieta inversa si vienes de Fase III; luego superávit 10-15%.",
                "supplements": [
                    {"name": "Proteína de suero", "dose": "20-25 g", "timing": "post-entreno (+ descanso si falta)"},
                    {"name": "Monohidrato de creatina", "dose": "0.1 g/kg peso corporal", "timing": "diario incluyendo días de descanso (ej. 70 kg -> 7 g)"},
                ],
            },
        ],
        "texas_method": {
            "id": "bl_metodo_texas",
            "name": "Método Texas (Anexo I — Reemplazo Fase I para Intermedios)",
            "source_pages": [260, 261, 262, 263, 264, 265],
            "prerequisite": "Cumplir estándares de fuerza intermedios en todos los básicos; establecer 5RM inicial.",
            "days": {
                "day_1_volumen": {
                    "name": "Día 1 — Volumen (Alarma)",
                    "rest_seconds": 180,
                    "exercises": [
                        {"exercise_id": "barbell_squat", "sets": 5, "reps": "5", "load_rule": "90% del 5RM (si no completas, 80-85%)"},
                        {"exercise_id": "barbell_bench_press", "sets": 5, "reps": "5", "load_rule": "90% del 5RM", "alternates_weekly_with": "barbell_overhead_press"},
                        {"exercise_id": "barbell_deadlift", "sets": 1, "reps": "5", "load_rule": "90% del 5RM"},
                        {"exercise_id": "pull_up", "sets": 3, "reps": "F", "notes": "Lastre si >10 reps."},
                        {"exercise_id": "plank", "sets": 2, "duration_seconds": 120},
                    ],
                },
                "day_2_recuperacion": {
                    "name": "Día 2 — Recuperación",
                    "rest_seconds": 120,
                    "exercises": [
                        {"exercise_id": "barbell_squat", "sets": 2, "reps": "5", "load_rule": "80% del peso usado en Día 1"},
                        {"exercise_id": "barbell_overhead_press", "sets": 3, "reps": "5", "load_rule": "90% del peso usado la semana anterior", "alternates_weekly_with": "barbell_bench_press"},
                        {"exercise_id": "dip", "sets": 3, "reps": "10-12"},
                        {"exercise_id": "hanging_leg_raise", "sets": 3, "reps": "8-10"},
                    ],
                },
                "day_3_intensidad": {
                    "name": "Día 3 — Intensidad (Supercompensación)",
                    "rest_seconds": 180,
                    "exercises": [
                        {"exercise_id": "barbell_squat", "sets": 1, "reps": "5", "load_rule": "Buscar nuevo 5RM real"},
                        {"exercise_id": "barbell_bench_press", "sets": 1, "reps": "1/2/3 rotativo", "load_rule": "Alternar 1RM, 2RM, 3RM cada viernes", "alternates_weekly_with": "barbell_overhead_press"},
                        {"exercise_id": "barbell_clean", "sets": 5, "reps": "3", "load_rule": "Progresión lineal si completas al menos 4 series"},
                        {"exercise_id": "chin_up", "sets": 3, "reps": "F"},
                    ],
                },
            },
            "rotation_6_weeks": [
                {"week": 1, "d1_press": "barbell_bench_press 5x5", "d3_press": "barbell_bench_press 1x1"},
                {"week": 2, "d1_press": "barbell_overhead_press 5x5", "d3_press": "barbell_overhead_press 1x1"},
                {"week": 3, "d1_press": "barbell_bench_press 5x5", "d3_press": "barbell_bench_press 1x2"},
                {"week": 4, "d1_press": "barbell_overhead_press 5x5", "d3_press": "barbell_overhead_press 1x2"},
                {"week": 5, "d1_press": "barbell_bench_press 5x5", "d3_press": "barbell_bench_press 1x3"},
                {"week": 6, "d1_press": "barbell_overhead_press 5x5", "d3_press": "barbell_overhead_press 1x3"},
            ],
            "stall_and_adjustments": {
                "trigger": "2-3 viernes seguidos sin superar marcas.",
                "early_stall": "Aumentar ligeramente peso del Día 1 o añadir 1 serie extra.",
                "late_fatigue_stall": "Reducir ligeramente peso Día 1 o bajar a 4x5; en sentadilla viernes bajar de 5RM a 3RM.",
                "deadlift_swap": "Si el peso muerto se estanca tras 5x5 sentadilla, mover peso muerto 1x5 al Día 3 y clean 5x3 al Día 1 (o alternar viernes).",
            },
        },
        "rite_of_passage": {
            "source_pages": [256, 257],
            "pillars": {
                "comida": "Alimentos de verdad reconocibles por ancestros; evitar productos light y ultraprocesados; flexibilidad social sin culpa; disciplina en ciclos de déficit.",
                "entrenamiento": "Fuerza 3-4 días/semana enfocada en movimientos principales + explosividad/HIIT + calistenia (flexiones y dominadas).",
                "vida": "Confianza, autonomía, brújula interna, persistencia, disciplina y tolerancia al riesgo.",
            },
        },
    }


def build_efecto_kettlebell() -> dict:
    # Shared week 5-6 template
    week_5_6_days = [
        {
            "day": 1,
            "name": "Día 1 — Potencia A",
            "items": [
                {"exercise_id": "kb_one_arm_swing", "sets": 3, "reps": "10", "per_side": True},
                {"exercise_id": "kb_thruster", "sets": 3, "reps": "10"},
                {"exercise_id": "kb_dead_clean", "sets": 3, "reps": "8"},
                {"exercise_id": "kb_snatch", "sets": 3, "reps": "10"},
                {"exercise_id": "clap_push_up", "sets": 4, "reps": "10", "is_bodyweight_finisher": True},
            ],
        },
        {
            "day": 2,
            "name": "Día 2 — Potencia B",
            "items": [
                {"exercise_id": "kb_jump_squat", "sets": 4, "reps": "10"},
                {"exercise_id": "kb_deadlift_high_pull", "sets": 4, "reps": "10"},
                {"exercise_id": "kb_rack_squat", "sets": 3, "reps": "10"},
                {"exercise_id": "kb_lateral_lunge", "sets": 3, "reps": "10", "notes": "5 por lado"},
                {"exercise_id": "jump_lunge", "sets": 4, "reps": "20", "notes": "10 por pierna", "is_bodyweight_finisher": True},
            ],
        },
        {
            "day": 3,
            "name": "Día 3 — Potencia C",
            "items": [
                {"exercise_id": "kb_dead_clean", "sets": 3, "reps": "8", "per_side": True},
                {"exercise_id": "kb_push_press", "sets": 5, "reps": "5"},
                {"exercise_id": "kb_dead_snatch", "sets": 3, "reps": "5", "per_side": True},
                {"exercise_id": "kb_burpee_clean_press", "sets": 3, "reps": "8", "per_side": True},
                {"exercise_id": "clap_push_up", "sets": 4, "reps": "10", "is_bodyweight_finisher": True},
            ],
        },
        {
            "day": 4,
            "name": "Día 4 — Potencia D",
            "items": [
                {"exercise_id": "kb_power_swing", "sets": 4, "reps": "15"},
                {"exercise_id": "kb_russian_twist", "sets": 5, "reps": "12", "notes": "6 por lado"},
                {"exercise_id": "kb_clean_push_press", "sets": 5, "reps": "5"},
                {"exercise_id": "kb_thruster", "sets": 3, "reps": "10"},
                {"exercise_id": "jump_lunge", "sets": 4, "reps": "20", "notes": "10 por pierna", "is_bodyweight_finisher": True},
            ],
        },
    ]
    week_5_6_scaling = {
        "easier": [
            "General: practicar sin peso si no sale algún ejercicio; si los 4 ejercicios KB llevan >1h, omitir el corporal final.",
            "Día 1: sustituir snatch por high pull; flexión con palmada en rodillas o pared.",
            "Día 2: squat con salto sin kettlebell; squat en rack sujetando con ambas manos al pecho.",
            "Día 3: burpee&clean&press -> solo burpee.",
        ],
        "harder": [
            "General: añadir repeticiones extra si se completa fácil; usar 2 kettlebells iguales en los ejercicios aplicables.",
        ],
    }

    # Shared week 7-8 template
    week_7_8_days = [
        {
            "day": 1,
            "name": "Día 1 — Intervalos A",
            "format": "intervals",
            "items": [
                {"exercise_id": "kb_turkish_get_up", "duration_seconds": 300, "per_side": True, "notes": "5 min alternando lados tras cada rep; minimizar descansos."},
                {"rest_seconds": 60},
                {"exercise_id": "kb_rack_squat", "duration_seconds": 240, "work_seconds": 30, "rest_seconds": 30, "notes": "Cambiar de mano cada ciclo."},
                {"rest_seconds": 60},
                {"exercise_id": "kb_snatch", "duration_seconds": 240, "work_seconds": 30, "rest_seconds": 30, "notes": "Cambiar de mano cada ciclo."},
                {"rest_seconds": 60},
                {"exercise_id": "burpee", "duration_seconds": 240, "work_seconds": 30, "rest_seconds": 30, "track_metric": "total_reps_burpees"},
            ],
        },
        {
            "day": 2,
            "name": "Día 2 — Intervalos B",
            "format": "intervals",
            "items": [
                {"exercise_id": "kb_swing", "duration_seconds": 360, "work_seconds": 30, "rest_seconds": 30, "notes": "A dos manos."},
                {"rest_seconds": 60},
                {"exercise_id": "kb_thruster", "duration_seconds": 360, "work_seconds": 30, "rest_seconds": 30, "notes": "Cambiar de mano cada ciclo."},
                {"rest_seconds": 60},
                {"exercise_id": "kb_clean_press", "duration_seconds": 360, "work_seconds": 30, "rest_seconds": 30, "notes": "Cambiar de mano cada ciclo."},
            ],
        },
        {
            "day": 3,
            "name": "Día 3 — Rondas por tiempo",
            "format": "rounds_time",
            "rounds": 4,
            "rest_seconds_between_sides_or_rounds": 30,
            "notes": "Hacer todos los ejercicios por un lado sin soltar la KB; descansar 30 s entre cambios de mano y rondas.",
            "items": [
                {"exercise_id": "kb_high_pull", "duration_seconds": 30},
                {"exercise_id": "kb_clean_press", "duration_seconds": 30},
                {"exercise_id": "kb_rack_squat", "duration_seconds": 30},
                {"exercise_id": "kb_one_arm_swing", "duration_seconds": 30},
            ],
        },
        {
            "day": 4,
            "name": "Día 4 — Rondas por repeticiones",
            "format": "rounds_reps",
            "rounds": 4,
            "rest_seconds_between_sides_or_rounds": 30,
            "notes": "Completar reps sin posar la KB salvo al cambiar de mano. El TGU inicia desde arriba tras el clean&press (bajar y subir).",
            "items": [
                {"exercise_id": "kb_one_arm_swing", "reps": "5"},
                {"exercise_id": "kb_snatch", "reps": "5"},
                {"exercise_id": "kb_rack_squat", "reps": "5"},
                {"exercise_id": "kb_clean_press", "reps": "3"},
                {"exercise_id": "kb_turkish_get_up", "reps": "1"},
            ],
        },
    ]
    week_7_8_scaling = {
        "easier": [
            "Días 1 y 2: 20 s on / 40 s off.",
            "Día 3: 20 s por ejercicio con 10 s descanso entre ejercicios; 1 min entre rondas.",
            "Día 4: 10 s descanso entre ejercicios dentro de la ronda; 1 min entre rondas.",
        ],
        "harder": [
            "Días 1 y 2: 40 s on / 20 s off.",
            "Días 3 y 4: cambiar de mano sin posar la KB y descansar solo 30 s entre rondas completas.",
        ],
    }

    return {
        "schema_version": "1.0",
        "program_id": "efecto_kettlebell",
        "name": "Efecto*Kettlebell",
        "source": "ProgramaEfectoKettlebell-FitnessRevolucionario.pdf",
        "author": "Fitness Revolucionario (Marcos Vázquez)",
        "duration_weeks": 10,
        "days_per_week": 4,
        "recommended_schedule": "Lunes - Martes - Jueves - Viernes (descanso miércoles y fin de semana)",
        "recommended_weights_kg": {
            "hombre": {"baja_condicion": 12, "normal": 16, "fuerte": 20},
            "mujer": {"baja_condicion": 6, "normal": 8, "fuerte": 12},
            "progression_timeline": "Típicamente subir de peso cada 6-8 meses (o añadir bandas elásticas / doble KB).",
            "source_page": 26,
        },
        "session_components": {
            "warmup": {
                "duration_minutes": [5, 10],
                "options": [
                    {
                        "id": "warmup_1",
                        "name": "Calentamiento 1 (2 rondas)",
                        "rounds": 2,
                        "items": [
                            "10 giros de cuello (5 por sentido)",
                            "20 giros de brazos (10 por sentido)",
                            "20 giros de hombro (10 por sentido)",
                            "20 giros de muñeca (10 por sentido)",
                            {"exercise_id": "air_squat", "reps": "15"},
                            {"exercise_id": "hip_raise", "reps": "10"},
                            {"exercise_id": "jump_rope", "duration_seconds": 60, "notes": "O correr en el sitio"},
                        ],
                    },
                    {
                        "id": "warmup_2",
                        "name": "Calentamiento 2 (1 secuencia)",
                        "rounds": 1,
                        "items": [
                            {"exercise_id": "kb_around_the_world", "reps": "20"},
                            {"exercise_id": "kb_figure_eight", "reps": "10", "notes": "20 pases entre piernas"},
                            {"exercise_id": "jump_rope", "duration_seconds": 60},
                            {"exercise_id": "hip_raise", "reps": "10"},
                            {"exercise_id": "air_squat", "reps": "15"},
                            {"exercise_id": "kb_atw_figure_eight", "duration_seconds": 60},
                            {"exercise_id": "kb_halo", "reps": "5", "per_side": True},
                            {"exercise_id": "air_squat", "reps": "15"},
                            {"exercise_id": "kb_windmill_no_weight", "reps": "10", "notes": "5 por lado"},
                            {"exercise_id": "jump_rope", "duration_seconds": 60},
                        ],
                    },
                ],
            },
            "main_workout": {"duration_minutes": [20, 40]},
            "cooldown_mobility": {"duration_minutes": [5, 10]},
            "source_pages": [206, 207, 208, 209],
        },
        "levels": [
            {"id": "basico", "label": "Básico", "criteria": "3 o más simplificaciones/versiones 'más fácil' en la sesión."},
            {"id": "basico_intermedio", "label": "Básico/Intermedio", "criteria": "1-2 simplificaciones/versiones 'más fácil'."},
            {"id": "intermedio", "label": "Intermedio", "criteria": "Sin simplificaciones; estándar prescrito."},
            {"id": "intermedio_avanzado", "label": "Intermedio/Avanzado", "criteria": "Todo estándar + 2 o más ejercicios en versión avanzada / doble KB."},
            {"id": "avanzado", "label": "Avanzado", "criteria": "Todos los ejercicios en versión avanzada / doble KB y criterios de mayor dificultad."},
        ],
        "scaling_matrix": [
            {"exercise_id": "kb_deadlift", "easier": None, "bodyweight": False, "harder": None, "double_kb": True},
            {"exercise_id": "kb_suitcase_deadlift", "easier": "kb_deadlift", "bodyweight": False, "harder": None, "double_kb": True},
            {"exercise_id": "kb_sumo_deadlift", "easier": None, "bodyweight": False, "harder": None, "double_kb": True},
            {"exercise_id": "kb_single_leg_deadlift", "easier": None, "bodyweight": True, "harder": None, "double_kb": True},
            {"exercise_id": "kb_deadlift_high_pull", "easier": "kb_deadlift", "bodyweight": False, "harder": None, "double_kb": False},
            {"exercise_id": "kb_squat", "easier": None, "bodyweight": True, "harder": None, "double_kb": False},
            {"exercise_id": "kb_rack_squat", "easier": "kb_squat (apoyo mano opuesta)", "bodyweight": True, "harder": None, "double_kb": True},
            {"exercise_id": "kb_jump_squat", "easier": "Sin kettlebell", "bodyweight": True, "harder": None, "double_kb": False},
            {"exercise_id": "kb_pistol_squat", "easier": "Con apoyo", "bodyweight": True, "harder": "Con kettlebell", "double_kb": True},
            {"exercise_id": "kb_lunge", "easier": None, "bodyweight": True, "harder": None, "double_kb": True},
            {"exercise_id": "kb_lateral_lunge", "easier": "kb_lunge", "bodyweight": True, "harder": None, "double_kb": True},
            {"exercise_id": "kb_swing", "easier": None, "bodyweight": False, "harder": "kb_american_swing", "double_kb": True},
            {"exercise_id": "kb_one_arm_swing", "easier": "kb_swing", "bodyweight": False, "harder": None, "double_kb": True},
            {"exercise_id": "kb_power_swing", "easier": "kb_swing", "bodyweight": False, "harder": None, "double_kb": True},
            {"exercise_id": "kb_clean", "easier": "Clean falso (2 manos)", "bodyweight": False, "harder": "kb_dead_clean / kb_bottom_up_clean", "double_kb": True},
            {"exercise_id": "kb_dead_clean", "easier": "kb_clean", "bodyweight": False, "harder": None, "double_kb": True},
            {"exercise_id": "kb_clean_press", "easier": None, "bodyweight": False, "harder": None, "double_kb": True},
            {"exercise_id": "kb_press", "easier": "Usar ambas manos (1 KB)", "bodyweight": False, "harder": "kb_bottom_up_press / kb_alternating_press", "double_kb": True},
            {"exercise_id": "kb_floor_press", "easier": "push_up", "bodyweight": False, "harder": None, "double_kb": True},
            {"exercise_id": "kb_snatch", "easier": "kb_high_pull", "bodyweight": False, "harder": None, "double_kb": True},
            {"exercise_id": "kb_high_pull", "easier": None, "bodyweight": False, "harder": "kb_snatch", "double_kb": False},
            {"exercise_id": "kb_dead_snatch", "easier": "kb_snatch", "bodyweight": False, "harder": None, "double_kb": True},
            {"exercise_id": "kb_row", "easier": None, "bodyweight": False, "harder": None, "double_kb": True},
            {"exercise_id": "kb_renegade_row", "easier": "kb_row / renegade row 1 lado", "bodyweight": False, "harder": "kb_renegade_row_push_up", "double_kb": True},
            {"exercise_id": "kb_bottom_up_push_up", "easier": "Sobre cuerpo KB o con rodillas", "bodyweight": True, "harder": None, "double_kb": False},
            {"exercise_id": "kb_turkish_get_up", "easier": "kb_half_tgu", "bodyweight": True, "harder": "Parada 2-3 s en cada transición", "double_kb": True},
            {"exercise_id": "kb_high_windmill", "easier": "kb_low_windmill", "bodyweight": True, "harder": "kb_double_windmill", "double_kb": True},
            {"exercise_id": "kb_thruster", "easier": "kb_squat_press", "bodyweight": False, "harder": None, "double_kb": True},
            {"exercise_id": "kb_burpee_clean_press", "easier": "burpee", "bodyweight": False, "harder": None, "double_kb": True},
        ],
        "blocks": [
            {"id": "fundamentos", "name": "Bloque Fundamentos", "weeks": [1, 2], "focus": "Técnica básica, swings y levantamientos turcos (Yin y Yang). 3 días + 1 práctica."},
            {"id": "fuerza", "name": "Bloque Fuerza", "weeks": [3, 4], "focus": "Movimientos grind, fuerza y combinados + finalizador corporal."},
            {"id": "potencia", "name": "Bloque Potencia", "weeks": [5, 6], "focus": "Movimientos balísticos y pliométricos (potencia = masa x velocidad)."},
            {"id": "acondicionamiento", "name": "Bloque Acondicionamiento y Quema de Grasa", "weeks": [7, 8, 9, 10], "focus": "Intervalos, rondas, Tabata, AMRAP, escaleras y pirámides."},
        ],
        "weeks": [
            {
                "week": 1,
                "block": "fundamentos",
                "source_pages": [218, 219],
                "rest_notes": "~1 min orientativo entre series; prioridad técnica y concentración.",
                "days": [
                    {
                        "day": 1,
                        "name": "Día 1",
                        "items": [
                            {"exercise_id": "kb_squat", "sets": 4, "reps": "10"},
                            {"exercise_id": "kb_swing", "sets": 4, "reps": "10"},
                            {"exercise_id": "kb_turkish_get_up", "sets": 5, "reps": "1", "per_side": True},
                            {"exercise_id": "kb_swing", "sets": 1, "duration_seconds": 60, "track_metric": "max_reps_1min"},
                        ],
                    },
                    {
                        "day": 2,
                        "name": "Día 2",
                        "items": [
                            {"exercise_id": "kb_deadlift", "sets": 4, "reps": "10"},
                            {"exercise_id": "kb_swing", "sets": 4, "reps": "10"},
                            {"exercise_id": "kb_turkish_get_up", "sets": 5, "reps": "1", "per_side": True},
                            {"exercise_id": "kb_swing", "sets": 1, "duration_seconds": 60, "track_metric": "max_reps_1min"},
                        ],
                    },
                    {
                        "day": 3,
                        "name": "Día 3 — Práctica de técnica",
                        "format": "practice",
                        "notes": "5-10 min por ejercicio con foco en técnica (KB ligera si hay varias).",
                        "items": [
                            {"exercise_id": "kb_one_arm_swing", "duration_minutes": [5, 10]},
                            {"exercise_id": "kb_clean", "duration_minutes": [5, 10]},
                            {"exercise_id": "kb_press", "duration_minutes": [5, 10]},
                        ],
                    },
                    {
                        "day": 4,
                        "name": "Día 4",
                        "items": [
                            {"exercise_id": "kb_rack_squat", "sets": 3, "reps": "8", "notes": "8 por lado sin descanso si usas 1 KB."},
                            {"exercise_id": "kb_swing", "sets": 4, "reps": "10"},
                            {"exercise_id": "kb_turkish_get_up", "sets": 5, "reps": "1", "per_side": True},
                            {"exercise_id": "kb_swing", "sets": 1, "duration_seconds": 60, "track_metric": "max_reps_1min"},
                        ],
                    },
                ],
                "scaling": {
                    "easier": ["TGU -> medio levantamiento turco (o sin peso / vaso de agua).", "1 min de swings -> 2 rondas de 30 s."],
                    "harder": ["Doblar volumen: swings 4x20 y TGU 5x2 por lado."],
                },
            },
            {
                "week": 2,
                "block": "fundamentos",
                "source_pages": [220, 221],
                "rest_notes": "Misma estructura que semana 1 con más volumen en swings y TGU.",
                "days": [
                    {
                        "day": 1,
                        "name": "Día 1",
                        "items": [
                            {"exercise_id": "kb_suitcase_deadlift", "sets": 3, "reps": "8", "notes": "8 por lado sin descanso si usas 1 KB."},
                            {"exercise_id": "kb_swing", "sets": 4, "reps": "15"},
                            {"exercise_id": "kb_turkish_get_up", "sets": 5, "reps": "2", "per_side": True},
                            {"exercise_id": "kb_swing", "sets": 1, "duration_seconds": 60, "track_metric": "max_reps_1min"},
                        ],
                    },
                    {
                        "day": 2,
                        "name": "Día 2",
                        "items": [
                            {"exercise_id": "kb_squat", "sets": 4, "reps": "10"},
                            {"exercise_id": "kb_swing", "sets": 4, "reps": "15"},
                            {"exercise_id": "kb_turkish_get_up", "sets": 5, "reps": "2", "per_side": True},
                            {"exercise_id": "kb_swing", "sets": 1, "duration_seconds": 60, "track_metric": "max_reps_1min"},
                        ],
                    },
                    {
                        "day": 3,
                        "name": "Día 3 — Práctica de técnica",
                        "format": "practice",
                        "items": [
                            {"exercise_id": "kb_clean", "duration_minutes": [5, 10]},
                            {"exercise_id": "kb_press", "duration_minutes": [5, 10]},
                            {"exercise_id": "kb_snatch", "duration_minutes": [5, 10]},
                        ],
                    },
                    {
                        "day": 4,
                        "name": "Día 4",
                        "items": [
                            {"exercise_id": "kb_sumo_deadlift", "sets": 4, "reps": "10"},
                            {"exercise_id": "kb_swing", "sets": 4, "reps": "15"},
                            {"exercise_id": "kb_turkish_get_up", "sets": 5, "reps": "2", "per_side": True},
                            {"exercise_id": "kb_swing", "sets": 1, "duration_seconds": 60, "track_metric": "max_reps_1min"},
                        ],
                    },
                ],
                "scaling": {
                    "easier": ["TGU -> medio levantamiento turco (o sin peso).", "1 min swings -> 2x30 s."],
                    "harder": ["TGU muy lento con pausa de 2 s en cada transición.", "Doblar volumen: swings 4x30 y TGU 5x4 por lado."],
                },
            },
            {
                "week": 3,
                "block": "fuerza",
                "source_pages": [223, 224, 225, 226],
                "rest_notes": "1 min entre series del mismo ejercicio, 2 min entre ejercicios.",
                "days": [
                    {
                        "day": 1,
                        "name": "Día 1",
                        "items": [
                            {"exercise_id": "kb_clean_press", "sets": 5, "reps": "5"},
                            {"exercise_id": "kb_row", "sets": 5, "reps": "5"},
                            {"exercise_id": "kb_turkish_get_up", "sets": 3, "reps": "3", "per_side": True},
                            {"exercise_id": "kb_one_arm_swing", "sets": 4, "reps": "10", "per_side": True},
                            {"exercise_id": "kb_bottom_up_push_up", "sets": 3, "reps": "8-10", "is_bodyweight_finisher": True},
                        ],
                    },
                    {
                        "day": 2,
                        "name": "Día 2",
                        "items": [
                            {"exercise_id": "kb_squat", "sets": 5, "reps": "10"},
                            {"exercise_id": "kb_lunge", "sets": 5, "reps": "10", "notes": "5 por pierna; alternar agarres."},
                            {"exercise_id": "kb_rack_squat", "sets": 3, "reps": "8"},
                            {"exercise_id": "kb_swing", "sets": 4, "reps": "15"},
                            {"exercise_id": "kb_pistol_squat", "sets": 3, "reps": "2", "per_side": True, "is_bodyweight_finisher": True},
                        ],
                    },
                    {
                        "day": 3,
                        "name": "Día 3",
                        "items": [
                            {"exercise_id": "kb_floor_press", "sets": 5, "reps": "5"},
                            {"exercise_id": "kb_renegade_row", "sets": 4, "reps": "5", "per_side": True},
                            {"exercise_id": "kb_high_windmill", "sets": 4, "reps": "5", "per_side": True},
                            {"exercise_id": "kb_one_arm_swing", "sets": 4, "reps": "10", "per_side": True},
                            {"exercise_id": "pull_up", "sets": 4, "reps": "8-10", "notes": "2 prono + 2 supino; sin barra sustituir por kb_row.", "is_bodyweight_finisher": True},
                        ],
                    },
                    {
                        "day": 4,
                        "name": "Día 4",
                        "items": [
                            {"exercise_id": "kb_deadlift", "sets": 5, "reps": "10"},
                            {"exercise_id": "kb_rack_squat", "sets": 5, "reps": "5"},
                            {"exercise_id": "kb_single_leg_deadlift", "sets": 5, "reps": "5", "per_side": True},
                            {"exercise_id": "kb_turkish_get_up", "sets": 5, "reps": "3", "per_side": True},
                            {"exercise_id": "kb_lunge", "sets": 4, "reps": "10", "notes": "5 por lado", "is_bodyweight_finisher": True},
                        ],
                    },
                ],
                "scaling": {
                    "easier": [
                        "General: practicar sin peso; si >1h en los 4 ejercicios KB, omitir finalizador corporal.",
                        "D1: press/clean a 2 manos; TGU -> medio TGU; flexión sobre cuerpo KB o rodillas.",
                        "D2: apoyo mano opuesta en squat rack; pistol con apoyo en marco de puerta.",
                        "D3: renegade row -> row normal; windmill bajo o sin peso; dominada asistida con silla.",
                        "D4: deadlift 1 pierna sin peso.",
                    ],
                    "harder": [
                        "General: usar 2 KB iguales si haces >8-10 reps fácil; añadir banda elástica.",
                        "D2: al menos 1 serie de pistol con KB.",
                        "D3: al menos 1 serie de windmill doble; renegade row -> con flexión.",
                    ],
                },
            },
            {
                "week": 4,
                "block": "fuerza",
                "source_pages": [227],
                "rest_notes": "Mismas notas y reglas de escalado que Semana 3.",
                "days": [
                    {
                        "day": 1,
                        "name": "Día 1",
                        "items": [
                            {"exercise_id": "kb_high_windmill", "sets": 5, "reps": "5", "per_side": True},
                            {"exercise_id": "kb_row", "sets": 5, "reps": "5"},
                            {"exercise_id": "kb_russian_twist", "sets": 5, "reps": "12", "notes": "6 por lado"},
                            {"exercise_id": "kb_one_arm_swing", "sets": 4, "reps": "12", "per_side": True},
                            {"exercise_id": "kb_bottom_up_push_up", "sets": 3, "reps": "8-10", "is_bodyweight_finisher": True},
                        ],
                    },
                    {
                        "day": 2,
                        "name": "Día 2",
                        "items": [
                            {"exercise_id": "kb_turkish_get_up", "sets": 5, "reps": "2", "per_side": True},
                            {"exercise_id": "kb_lunge", "sets": 5, "reps": "10", "notes": "5 por pierna"},
                            {"exercise_id": "kb_rack_squat", "sets": 5, "reps": "10"},
                            {"exercise_id": "kb_russian_twist", "sets": 5, "reps": "12", "notes": "6 por lado"},
                            {"exercise_id": "kb_pistol_squat", "sets": 4, "reps": "2", "per_side": True, "is_bodyweight_finisher": True},
                        ],
                    },
                    {
                        "day": 3,
                        "name": "Día 3",
                        "items": [
                            {"exercise_id": "kb_floor_press", "sets": 5, "reps": "5"},
                            {"exercise_id": "kb_renegade_row", "sets": 5, "reps": "5", "per_side": True},
                            {"exercise_id": "kb_high_windmill", "sets": 5, "reps": "5", "per_side": True},
                            {"exercise_id": "kb_press", "sets": 5, "reps": "5", "per_side": True},
                            {"exercise_id": "pull_up", "sets": 4, "reps": "8-10", "is_bodyweight_finisher": True},
                        ],
                    },
                    {
                        "day": 4,
                        "name": "Día 4",
                        "items": [
                            {"exercise_id": "kb_sumo_deadlift", "sets": 5, "reps": "5"},
                            {"exercise_id": "kb_rack_squat", "sets": 5, "reps": "5"},
                            {"exercise_id": "kb_suitcase_deadlift", "sets": 5, "reps": "5"},
                            {"exercise_id": "kb_lateral_lunge", "sets": 3, "reps": "10", "notes": "5 por lado"},
                            {"exercise_id": "kb_pistol_squat", "sets": 4, "reps": "2", "per_side": True, "is_bodyweight_finisher": True},
                        ],
                    },
                ],
                "scaling": {
                    "easier": ["Aplican mismas simplificaciones que Semana 3."],
                    "harder": ["Aplican mismas progresiones (2 KB, bandas, pistol con KB, windmill doble, renegade row con flexión) que Semana 3."],
                },
            },
            {
                "week": 5, "block": "potencia", "source_pages": [229, 230],
                "rest_notes": "1 min entre series, 2 min entre ejercicios.",
                "days": week_5_6_days, "scaling": week_5_6_scaling,
            },
            {
                "week": 6, "block": "potencia", "source_pages": [229, 230],
                "rest_notes": "Misma plantilla que Semana 5; buscar más velocidad/repeticiones/peso.",
                "days": week_5_6_days, "scaling": week_5_6_scaling,
            },
            {
                "week": 7, "block": "acondicionamiento", "source_pages": [236, 237, 238],
                "days": week_7_8_days, "scaling": week_7_8_scaling,
            },
            {
                "week": 8, "block": "acondicionamiento", "source_pages": [236, 237, 238],
                "days": week_7_8_days, "scaling": week_7_8_scaling,
            },
            {
                "week": 9,
                "block": "acondicionamiento",
                "source_pages": [239, 240, 241],
                "days": [
                    {
                        "day": 1,
                        "name": "Día 1 — 3 Rondas por tiempo",
                        "format": "rounds_time",
                        "rounds": 3,
                        "rest_between_rounds_seconds": 60,
                        "notes": "Sin descanso entre ejercicios ni cambio de mano.",
                        "items": [
                            {"exercise_id": "kb_one_arm_swing", "duration_seconds": 30, "per_side": True},
                            {"exercise_id": "kb_rack_squat", "duration_seconds": 30, "per_side": True},
                            {"exercise_id": "kb_snatch", "duration_seconds": 30, "per_side": True},
                            {"exercise_id": "kb_one_arm_swing", "duration_seconds": 30, "per_side": True},
                            {"exercise_id": "kb_rack_squat", "duration_seconds": 30, "per_side": True},
                        ],
                    },
                    {
                        "day": 2,
                        "name": "Día 2 — 3 Rondas por tiempo",
                        "format": "rounds_time",
                        "rounds": 3,
                        "rest_between_rounds_seconds": 60,
                        "items": [
                            {"exercise_id": "kb_one_arm_swing", "duration_seconds": 30, "per_side": True},
                            {"exercise_id": "kb_push_press", "duration_seconds": 30, "per_side": True},
                            {"exercise_id": "burpee", "duration_seconds": 60, "track_metric": "total_reps_burpees_3rounds"},
                            {"exercise_id": "kb_rack_squat", "duration_seconds": 30, "per_side": True},
                            {"exercise_id": "kb_row", "duration_seconds": 30, "per_side": True},
                        ],
                    },
                    {
                        "day": 3,
                        "name": "Día 3 — 3 bloques AMRAP 5 min",
                        "format": "amrap_blocks",
                        "blocks": [
                            {"duration_minutes": 5, "track_metric": "rounds_block_1", "items": [{"exercise_id": "kb_clean_press", "reps": "5"}, {"exercise_id": "kb_row", "reps": "5"}]},
                            {"rest_seconds": 120},
                            {"duration_minutes": 5, "track_metric": "rounds_block_2", "items": [{"exercise_id": "kb_squat", "reps": "5"}, {"exercise_id": "kb_russian_twist", "reps": "5"}]},
                            {"rest_seconds": 120},
                            {"duration_minutes": 5, "track_metric": "rounds_block_3", "items": [{"exercise_id": "kb_renegade_row", "reps": "5", "per_side": True}, {"exercise_id": "kb_swing", "reps": "15"}]},
                        ],
                    },
                    {
                        "day": 4,
                        "name": "Día 4 — Tabata mixto + finisher",
                        "format": "tabata_plus",
                        "items": [
                            {
                                "type": "tabata",
                                "work_seconds": 20,
                                "rest_seconds": 10,
                                "rounds": [
                                    {"r": 1, "exercise_id": "kb_swing"},
                                    {"r": 2, "exercise_id": "kb_snatch", "side": "left"},
                                    {"r": 3, "exercise_id": "kb_swing"},
                                    {"r": 4, "exercise_id": "kb_snatch", "side": "right"},
                                    {"r": 5, "exercise_id": "kb_swing"},
                                    {"r": 6, "exercise_id": "kb_snatch", "side": "left"},
                                    {"r": 7, "exercise_id": "kb_swing"},
                                    {"r": 8, "exercise_id": "kb_snatch", "side": "right"},
                                ],
                            },
                            {"rest_seconds": 60},
                            {"exercise_id": "kb_thruster", "duration_seconds": 60, "notes": "30 s por lado"},
                            {"rest_seconds": 60},
                            {"exercise_id": "kb_single_leg_deadlift", "duration_seconds": 120, "notes": "1 min por pierna"},
                            {"rest_seconds": 60},
                            {"exercise_id": "kb_around_the_world", "duration_seconds": 120, "notes": "1 min por sentido"},
                        ],
                    },
                ],
                "scaling": {
                    "easier": ["General: añadir descansos dentro de rondas o ampliar descansos.", "D1-D2: 20 s por lado + 20 s descanso; snatch -> high pull; swing 1 mano -> 2 manos."],
                    "harder": ["General: reducir descansos a la mitad (excepto en Tabata)."],
                },
            },
            {
                "week": 10,
                "block": "acondicionamiento",
                "source_pages": [242, 243, 244, 245, 246, 247],
                "days": [
                    {
                        "day": 1,
                        "name": "Día 1 — Escalera Clean-Press-Squat + Tabata Power Swing",
                        "format": "ladder_plus_tabata",
                        "items": [
                            {
                                "type": "ladder",
                                "exercise_id": "kb_clean_press_squat",
                                "duration_minutes": 10,
                                "rest_seconds": 20,
                                "protocol": "Subir Clean (1-1-1, 2-1-1, 3-1-1...) hasta fallo técnico -> cambiar lado; luego subir Press (1-1-1, 1-2-1...); luego subir Squat (1-1-1, 1-1-2...). Repetir hasta 10 min.",
                            },
                            {"rest_seconds": 60},
                            {"type": "tabata", "exercise_id": "kb_power_swing", "work_seconds": 20, "rest_seconds": 10, "rounds": 8},
                        ],
                    },
                    {
                        "day": 2,
                        "name": "Día 2 — Complejos por rondas",
                        "format": "rounds_reps",
                        "items": [
                            {
                                "rounds": 5, "rest_between_rounds_seconds": 30,
                                "notes": "Con 1 KB hacer todos por un lado sin soltarla y luego por el otro = 1 ronda.",
                                "items": [
                                    {"exercise_id": "kb_clean", "reps": "4"},
                                    {"exercise_id": "kb_press", "reps": "2"},
                                    {"exercise_id": "kb_rack_squat", "reps": "6"},
                                ],
                            },
                            {"rest_seconds": 60},
                            {
                                "rounds": 3, "rest_between_rounds_seconds": 30,
                                "items": [
                                    {"exercise_id": "kb_thruster", "reps": "5"},
                                    {"exercise_id": "kb_suitcase_deadlift", "reps": "8"},
                                    {"exercise_id": "kb_renegade_row", "reps": "4"},
                                ],
                            },
                        ],
                    },
                    {
                        "day": 3,
                        "name": "Día 3 — Rondas + Pirámide Swing & Thruster",
                        "format": "rounds_plus_pyramid",
                        "items": [
                            {
                                "rounds": 3, "rest_between_rounds_seconds": 30,
                                "items": [
                                    {"exercise_id": "kb_burpee_clean_press", "reps": "5", "per_side": True},
                                    {"exercise_id": "kb_sumo_deadlift", "reps": "5"},
                                    {"exercise_id": "kb_atw_figure_eight", "duration_seconds": 60},
                                ],
                            },
                            {"rest_seconds": 60},
                            {
                                "type": "pyramid",
                                "duration_minutes": 5,
                                "exercises": ["kb_swing", "kb_thruster"],
                                "protocol": "Subir de 2 en 2 (2-2 desc 2s, 4-4 desc 4s, 6-6 desc 6s...) hasta máximo técnico y bajar de 2 en 2. Si sobra tiempo volver a subir.",
                            },
                        ],
                    },
                    {
                        "day": 4,
                        "name": "Día 4 — Tabata mixto + finisher",
                        "format": "tabata_plus",
                        "items": [
                            {
                                "type": "tabata", "work_seconds": 20, "rest_seconds": 10,
                                "rounds": [
                                    {"r": 1, "exercise_id": "kb_swing"},
                                    {"r": 2, "exercise_id": "kb_snatch", "side": "left"},
                                    {"r": 3, "exercise_id": "kb_swing"},
                                    {"r": 4, "exercise_id": "kb_snatch", "side": "right"},
                                    {"r": 5, "exercise_id": "kb_swing"},
                                    {"r": 6, "exercise_id": "kb_snatch", "side": "left"},
                                    {"r": 7, "exercise_id": "kb_swing"},
                                    {"r": 8, "exercise_id": "kb_snatch", "side": "right"},
                                ],
                            },
                            {"rest_seconds": 60},
                            {"exercise_id": "kb_thruster", "duration_seconds": 60, "notes": "30 s/lado; con 2 KB: 20 s on / 20 s off / 20 s on."},
                            {"rest_seconds": 60},
                            {"exercise_id": "kb_single_leg_deadlift", "duration_seconds": 120, "notes": "1 min por lado"},
                            {"rest_seconds": 60},
                            {"exercise_id": "kb_around_the_world", "duration_seconds": 120, "notes": "1 min por lado sin posar la KB"},
                        ],
                    },
                ],
                "scaling": {
                    "easier": [
                        "D1: descansar 10 s entre peldaños de escalera.",
                        "D2: descansar 30 s entre cambios de mano; apoyo mano opuesta en squat rack; renegade row -> row.",
                    ],
                    "harder": [
                        "D2: renegade row -> renegade row con flexión.",
                        "D3: swings y thrusters con 2 kettlebells.",
                    ],
                },
            },
        ],
        "deload": {
            "when": "Tras completar las 10 semanas.",
            "duration_weeks": 1,
            "protocol": "Descanso activo practicando movimientos difíciles sin fatiga ni tiempos/series obligatorios.",
            "source_pages": [248],
        },
        "fire_tests": [
            {
                "id": "test_aprendiz",
                "level": 1,
                "name": "Test de Aprendiz",
                "frequency": "Cada 4 semanas y al final del programa (solo repetir hasta superarlo).",
                "exercise_id": "kb_swing",
                "goal": "100 swings en 5 minutos (2 manos o alternando; se puede posar la KB y descansar).",
                "min_weight_kg": {"hombre": 16, "mujer": 8},
                "metric": "total_swings_in_5min",
                "source_pages": [275],
            },
            {
                "id": "test_maestro",
                "level": 2,
                "name": "Test de Maestro (base RKC)",
                "exercise_id": "kb_snatch",
                "goal": "100 snatches en 5 minutos (cambios de mano libres; se puede descansar y posar).",
                "criteria": [
                    "Bloquear completamente el codo arriba en cada repetición.",
                    "Pausa breve completamente detenido en posición final.",
                    "Impulso con la cadera (no terminar con press).",
                ],
                "recommended_style": "Descenso Girevoy para proteger las manos.",
                "official_weights_kg": {
                    "hombre": {
                        "hasta_50": {"<=68kg": 20, "69-75kg": 22, ">75kg": 24},
                        "mayor_50": {"<=68kg": 18, "69-75kg": 20, ">75kg": 22},
                    },
                    "mujer": {
                        "hasta_50": {"<=52kg": 12, "52-61kg": 14, ">61kg": 16},
                        "mayor_50": {"<=52kg": 10, "52-61kg": 12, ">61kg": 14},
                    },
                },
                "metric": "total_snatches_in_5min",
                "source_pages": [276, 277],
            },
            {
                "id": "test_heroe",
                "level": 3,
                "name": "Test de Héroe",
                "goal": "Superar AMBAS pruebas.",
                "parts": [
                    {
                        "part": 1,
                        "exercise_id": "pull_up",
                        "goal": "1 dominada prono estricta sin kipping (barbilla sobre barra) con la KB oficial del Test de Maestro colgada del pie (hombres) o peso corporal (mujeres).",
                    },
                    {
                        "part": 2,
                        "exercise_id": "kb_clean_press",
                        "goal": "1 clean&press por cada lado con ~1/2 del peso corporal (hombres) o ~1/4 (mujeres).",
                        "official_weights_kg": {
                            "hombre": {
                                "hasta_50": {"<=53kg": 24, "53-60kg": 28, "61-68kg": 31, "69-76kg": 36, "77-84kg": 40, "85-92kg": 44, ">94kg": 48},
                                "mayor_50": {"<=53kg": 20, "53-60kg": 24, "61-68kg": 28, "69-76kg": 31, "77-84kg": 31, "85-92kg": 36, ">94kg": 36},
                            },
                            "mujer": {
                                "hasta_50": {"<=53kg": 12, "53-71kg": 16, "72-88kg": 20, ">89kg": 24},
                                "mayor_50": {"<=53kg": 8, "53-71kg": 12, "72-88kg": 16, ">89kg": 20},
                            },
                        },
                    },
                ],
                "source_pages": [278, 279],
            },
        ],
    }


def main() -> None:
    bl = build_barra_libre()
    kb = build_efecto_kettlebell()
    (PROG_DIR / "barra_libre.json").write_text(json.dumps(bl, ensure_ascii=False, indent=2), encoding="utf-8")
    (PROG_DIR / "efecto_kettlebell.json").write_text(json.dumps(kb, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote barra_libre.json ({len(bl['phases'])} phases + texas_method)")
    print(f"Wrote efecto_kettlebell.json ({len(kb['weeks'])} weeks, {sum(len(w['days']) for w in kb['weeks'])} days, {len(kb['fire_tests'])} fire_tests)")


if __name__ == "__main__":
    main()
