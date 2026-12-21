# Modelo de Dominio y Especificación para la App

Este documento traduce la base de conocimiento ([data/](../data/)) a un diseño técnico listo para implementar la aplicación de **entrenamiento, planificación, nutrición y seguimiento corporal**.

## 1. Diagrama Entidad-Relación (Mermaid)

```mermaid
erDiagram
    USER_PROFILE ||--o{ PROGRAM_ENROLLMENT : starts
    USER_PROFILE ||--o{ WORKOUT_SESSION_LOG : logs
    USER_PROFILE ||--o{ NUTRITION_DAILY_LOG : logs
    USER_PROFILE ||--o{ DAILY_HABITS_LOG : tracks
    USER_PROFILE ||--o{ BODY_MEASUREMENT_LOG : records
    USER_PROFILE ||--o{ WEEKLY_CHECKIN_LOG : reviews
    USER_PROFILE ||--o{ FIRE_TEST_ATTEMPT_LOG : attempts

    PROGRAM ||--o{ PROGRAM_PHASE : contains
    PROGRAM ||--o{ PROGRAM_ENROLLMENT : instantiates
    PROGRAM_PHASE ||--o{ WORKOUT_TEMPLATE : defines
    WORKOUT_TEMPLATE ||--o{ WORKOUT_TEMPLATE_ITEM : includes
    EXERCISE ||--o{ WORKOUT_TEMPLATE_ITEM : referenced_by

    WORKOUT_SESSION_LOG ||--o{ WORKOUT_SET_LOG : contains
    EXERCISE ||--o{ WORKOUT_SET_LOG : performed_in
    WORKOUT_TEMPLATE ||--o{ WORKOUT_SESSION_LOG : instantiates

    USER_PROFILE {
        uuid id PK
        string sex "hombre | mujer"
        date birth_date
        float height_cm
        string somatotype "ectomorfo | mesomorfo | endomorfo"
        string activity_level "baja | moderada | intensa"
        string goal "perdida_grasa | volumen | mantenimiento | recomposicion"
        string kb_experience_level
    }

    EXERCISE {
        string id PK "ej. barbell_squat, kb_swing"
        string name
        string category
        string movement_pattern
        boolean unilateral
        string difficulty
        json equipment
        json cues
        json common_mistakes
        json images
    }

    PROGRAM {
        string id PK "barra_libre | efecto_kettlebell"
        string name
        int duration_weeks
        json metadata
    }

    PROGRAM_PHASE {
        string id PK
        string program_id FK
        int order_index
        string name
        string periodization
        json progression_rules
        json deload_rules
    }

    WORKOUT_TEMPLATE {
        string id PK
        string phase_id FK
        string name
        string session_type "fuerza | hipertrofia | potencia | hiit | densidad | intervalos | tabata"
        int week_number
        int day_number
        json scaling_notes
    }

    WORKOUT_TEMPLATE_ITEM {
        uuid id PK
        string template_id FK
        string exercise_id FK
        int order_index
        int sets
        string reps
        int duration_seconds
        boolean per_side
        int rest_seconds
        string load_rule
    }

    WORKOUT_SESSION_LOG {
        uuid id PK
        uuid user_id FK
        string template_id FK
        date performed_on
        int duration_minutes
        boolean completed
        string kb_level_achieved
        int hiit_time_seconds
        json custom_metrics
        string notes
    }

    WORKOUT_SET_LOG {
        uuid id PK
        uuid session_log_id FK
        string exercise_id FK
        string set_type "warmup | work | density_block | hiit_round"
        int set_number
        float weight_kg
        int reps_completed
        int duration_seconds
        string side "both | left | right"
        int rest_seconds
        boolean completed_cleanly
    }

    NUTRITION_DAILY_LOG {
        uuid id PK
        uuid user_id FK
        date log_date
        string plan_mode
        string day_type "training | rest | refeed | diet_break | fasting"
        int target_kcal
        int actual_kcal
        float protein_g
        float carbs_g
        float fat_g
        float post_workout_carbs_g
        float water_liters
        boolean free_meal_used
        float fasting_hours
    }

    DAILY_HABITS_LOG {
        uuid id PK
        uuid user_id FK
        date log_date
        boolean habit_1_eat_slow_80
        boolean habit_2_protein_every_meal
        boolean habit_3_veggies_every_meal
        boolean habit_4_healthy_fats_daily
        boolean habit_5_starches_post_workout
        boolean habit_6_exercise_30min
        boolean habit_7_sleep_7_8h
        float adherence_pct
    }

    BODY_MEASUREMENT_LOG {
        uuid id PK
        uuid user_id FK
        date measured_on
        float weight_kg
        float body_fat_pct
        string estimation_method
        float lean_mass_kg
        json circumferences_cm
        json photo_urls
    }

    WEEKLY_CHECKIN_LOG {
        uuid id PK
        uuid user_id FK
        date week_start_date
        float avg_habit_adherence_pct
        float delta_weight_kg
        float delta_fat_kg
        float delta_lean_mass_kg
        int energy_level
        int hunger_level
        int sleep_quality
        int stress_level
        string detected_outcome
        string recommended_action
    }

    FIRE_TEST_ATTEMPT_LOG {
        uuid id PK
        uuid user_id FK
        string test_id "test_aprendiz | test_maestro | test_heroe"
        date attempted_on
        float kb_weight_kg
        float result_value
        boolean passed
    }
```

## 2. Motores de cálculo y reglas de negocio

### A. Motor de Nutrición (`Plan Rx` y `Barra Libre`)
- **TMB Plan Rx (Harris-Benedict del libro)**:
  - Hombre: `66.473 + 13.751*kg + 5.0033*cm - 6.55*edad`
  - Mujer: `665.51 + 9.463*kg + 1.8*cm - 4.6756*edad`
  - Mantenimiento = `TMB * factor` (`1.375` / `1.55` / `1.725`).
- **TMB Barra Libre**: promedio de Mifflin-St Jeor (`10*kg + 6.25*cm - 5*edad + 5`) y Katch-McArdle (`370 + 21.6*lean_mass_kg`), multiplicado por `1.65`.
- **Objetivo calórico**:
  - `plan_rx`: `mantenimiento * (1 - deficit_pct)` con `deficit_pct ∈ [0.15, 0.20]` (Nivel 1) o `[0.20, 0.25]` (Nivel 2–3).
  - `lean_bulk` / `volumen`: `mantenimiento * [1.10, 1.15]`.
  - `definicion_maxima`: `peso_kg * 22` (±100 kcal).
  - `refeed`: `mantenimiento * [1.10, 1.20]` (Plan Rx) o `[1.10, 1.15]` (Barra Libre).
- **Conversión macros -> gramos**: `protein_g = kcal * P / 4`, `carbs_g = kcal * C / 4`, `fat_g = kcal * G / 9`.
- **Adherencia diaria de hábitos**: `adherence_pct = (true_count / 7) * 100`. Alerta si `< 80%`.

### B. Motor de Ajustes Semanales (Check-in)
```text
SI avg_habit_adherence_pct < 80%:
    recomendar "Reforzar hábitos antes de cambiar calorías"
SINO SI objetivo == perdida_grasa:
    SI delta_fat_kg >= 0 (gana grasa) -> recortar kcal -10%
    SINO SI delta_lean_mass_kg < delta_fat_kg (2 semanas) -> subir proteína si <2 g/kg, revisar sobreentreno, valorar +10% kcal o recarga
    SINO SI sin cambios (2 semanas) o ritmo < 0.3 kg/sem:
        SI primer_estancamiento -> recortar kcal -10% / +actividad
        SINO SI energia_y_hambre == bien -> recortar kcal -10% / +actividad
        SINO SI ya_hace_recargas -> aumentar frecuencia o diet break (1 sem mant.)
        SINO -> activar recargas según nivel de grasa
    SINO -> óptimo (mantener plan)
SINO SI objetivo == volumen:
    SI delta_lean_mass_kg > delta_fat_kg -> continuar hasta tope % grasa (18% H / 26% M)
    SINO SI delta_fat_kg > delta_lean_mass_kg -> reducir calorías ligeramente
    SINO -> subir calorías +10%
```

### C. Motor de Progresión de Entrenamiento
- **Lineal (Barra Libre Fase I)**: si `all_sets_completed && clean` → `+increment` (`+5/+2.5` mes 1, `+2.5/+1.25` mes 2); si `grind` → `+increment/2`; si `failed` → mantener. Si 3 fallos seguidos → `stall_protocol` (`-10%` e incrementos a la mitad).
- **Doble progresión (Fase II y III)**: mantener carga hasta alcanzar el tope superior del rango en todas las series (ej. `5,5,5`) → subir `+5%` carga.
- **Densidad (Fase IV)**: almacenar `baseline_volume` en sesión 1; si `current_volume >= baseline_volume * 1.20` → subir `+5%` carga.
- **Método Texas (Intermedios)**: Día 1 volumen (`90% 5RM`), Día 2 recuperación (`80% D1` sentadilla), Día 3 intensidad (nuevo `5RM` sentadilla; rotación `1RM/2RM/3RM` press banca/militar; `5×3` clean si ≥4 series limpias → subir).
- **Escalado Efecto Kettlebell**: para cada ejercicio consultar `scaling_matrix` (`easier`, `bodyweight`, `harder`, `double_kb`) y calcular `kb_level_achieved` al guardar la sesión.

### D. Motor de Composición Corporal y Estándares
- `lean_mass_kg = weight_kg * (1 - body_fat_pct / 100)`
- **Estándares Barra Libre**: evaluar `estimated_1rm(ex) / weight_kg` frente a `{ squat: 1.5, deadlift: 1.8, bench: 1.0, ohp: 0.75 }`.
- **Proporciones Divinas**: calcular cada ratio de `divine_proportions.ratios`, marcar desviación % y sugerir las 2 zonas más retrasadas para Fase IV.

## 3. Hoja de ruta MVP sugerida

1. **MVP 1 — Catálogo + Seed DB**: cargar `data/exercises.json`, `data/programs/*.json`, `data/nutrition.json` y `data/body_tracking.json` en la base de datos.
2. **MVP 2 — Entrenamiento activo + Diario**: calendario semanal, pantalla de sesión con temporizador (descanso, Tabata, intervalos, escaleras, bloques de densidad), registro de series/cargas, sugerencia automática del siguiente peso.
3. **MVP 3 — Seguimiento corporal + Hábitos**: check-in semanal (peso, % grasa, medidas, fotos), calculadora automática de masa magra, Proporciones Divinas, estándares 1RM y racha de los 7 hábitos (meta ≥80%).
4. **MVP 4 — Motor Nutricional Inteligente**: calculadora Plan Rx y Barra Libre, registro diario de macros/calorías (o modo visual Plan R), planificación de recargas/comidas libres/descansos y asistente automático de ajustes semanales.
5. **MVP 5 — Pruebas de Fuego y Progreso**: historial y gráficas de 1RM, evolución de grasa vs masa magra, tests Aprendiz/Maestro/Héroe y generación de planes personalizados.
