# Metodología de Entrenamiento (Barra Libre + Efecto Kettlebell)

> Fuentes: [Barra Libre](../raw/barra_libre/book.md) y [Efecto Kettlebell](../raw/efecto_kettlebell/book.md).
> Datos estructurados listos para la app: [exercises.json](../data/exercises.json), [barra_libre.json](../data/programs/barra_libre.json) y [efecto_kettlebell.json](../data/programs/efecto_kettlebell.json).

## 1. Decálogo de un buen programa (Barra Libre)

1. **Ejercicios naturales**: patrones humanos básicos (sentadilla, bisagra, empuje/tirón horizontal y vertical, acarreo).
2. **Movimientos compuestos**: multiarticulares como base; el aislamiento se reserva para fases avanzadas/retrasos.
3. **Progreso continuo**: sobrecarga progresiva (peso, repeticiones, velocidad o densidad).
4. **Empieza ligero y progresa despacio**: empezar conservador (ej. 5RM con -40%) para evitar estancamientos tempranos.
5. **Limita el fallo muscular**: parar en el fallo técnico, nunca deformar la técnica con barra cargada.
6. **Equilibrado**: empuje/tirón horizontal y vertical + unilaterales + fuerza/hipertrofia/potencia.
7. **Descanso adecuado**: volumen ~30–50 reps/grupo muscular/semana, ≥2 días entre mismo grupo, sueño 7–8 h.
8. **Variado, pero no más de lo necesario**: mantener los básicos para poder medir el progreso.
9. **Sesiones cortas**: ~60 min incluyendo calentamiento y movilidad (*estimular, no aniquilar*).
10. **Sesiones intensas**: intensidad progresiva con buena técnica.

## 2. Tipos de sesiones, tempo y periodización

| Variable | Fuerza | Hipertrofia (Volumen) | Potencia |
| --- | --- | --- | --- |
| Series × Reps | 3–5 × 3–5 | 4–6 × 8–10 (10–15 gemelos) | Bajas (3–5) explosivas |
| Descanso | 2–4 min | 1–2 min | Completo (técnica limpia) |
| Enfoque | Tensión mecánica alta (miofibrilar) | Tiempo bajo tensión / estrés metabólico (sarcoplásmica) | Velocidad máxima (fibras IIb) |

- **Notación de tempo**: 4 dígitos `excéntrica:pausa_abajo:concéntrica:pausa_arriba` (p. ej., `2:0:1:0`). Regla general: bajada controlada y subida tan rápida como sea posible (2–3 s/rep).
- **Periodización combinada en Barra Libre**:
  - **Fase I (Fuerza, lineal)**: full-body A/B (o Método Texas para intermedios) + 1 HIIT/semana.
  - **Fase II (Hipertrofia, ondulante)**: split Torso/Pierna separando días de Fuerza e Hipertrofia + día de Potencia (`barbell_clean`) y HIIT.
  - **Fase III (Definición Máxima, 4–6 sem)**: bajo volumen, alta intensidad para preservar músculo + complejos con barra y sesiones de guerrero en día de recarga.
  - **Fase IV (Ajustes, conjugada)**: entrenamiento de densidad (10 min / 5 min) + 2 zonas retrasadas según [Proporciones Divinas](../data/body_tracking.json).

## 3. Estándares de fuerza y 1RM

Para superar el nivel **novato** (respecto al peso corporal en 1RM):

| Movimiento | Ratio mínimo (1RM / peso corporal) | Ejemplo (70 kg) |
| --- | --- | --- |
| Sentadilla trasera (`barbell_squat`) | `1.5×` | 105 kg |
| Peso muerto (`barbell_deadlift`) | `1.8×` | 126 kg |
| Press de banca (`barbell_bench_press`) | `1.0×` | 70 kg |
| Press militar (`barbell_overhead_press`) | `0.75×` | 52.5 kg |

- **Fórmulas de estimación 1RM**:
  - Epley: `peso × repeticiones × 0.0333 + peso`
  - Brzycki: `peso / (1.0278 - 0.0278 × repeticiones)`
- **Protocolo de test 1RM**: `3×60%`, `2×70%`, `2×80%`, `1×90%`, `1×100%` (subir máx. 3–5% si sale; si falla, probar 95% o quedarse con 90%). Nunca en banca/sentadilla sin jaula o compañero.

## 4. Calentamiento, progresión, estancamiento y descarga

- **Calentamiento antes de series de trabajo (Barra Libre)**: `2×5` barra vacía → `1×5` (~40–50%) → `1×3` (~60–70%) → `1×2` (~80–85%) → series de trabajo.
- **Progresión Fase I (lineal por sesión)**:
  - Mes 1: `+5 kg` en sentadilla/peso muerto, `+2.5 kg` en banca/militar/clean.
  - Mes 2: `+2.5 kg` en sentadilla/peso muerto, `+1.25 kg` en banca/militar/clean.
- **Progresión Fase II (doble progresión)**: subir repeticiones dentro del rango (p. ej. `3,3,2 → ... → 5,5,5`); al completar todas las series en el tope, subir `+5%` peso.
- **Progresión Fase IV (densidad)**: volumen total en tiempo constante; al aumentar **+20%** las reps respecto a la sesión 1, subir **+5%** el peso.
- **Estancamiento (3 sesiones sin avanzar)**: (1) revisar calorías (±5%), (2) sueño 7–8 h y evitar cardio extra, (3) grabarse en video (técnica/movilidad), (4) descargar -10% e incrementos a la mitad, (5) semana de descarga al 60%, (6) pasar a Fase II / Método Texas.
- **Descarga entre fases**: 1 semana manteniendo sesiones al **50–60%** de carga (HIIT → cardio ligero 20–30 min) y calorías de mantenimiento. Descanso completo de 1 semana cada 4–6 meses.
- **Retorno tras parón**: `<2 sem` repetir última sesión; `2 sem – 2 meses` descarga 1 sem al 60–70% 1RM; `>2 meses` retomar Fase I si venías de Fase II+.

## 5. Fundamentos de Efecto Kettlebell

- **Hard-style vs Soft-style**: prioriza *hard-style* (tensión máxima, potencia explosiva, RKC) complementado con eficiencia *soft-style/Girevoy* en series largas (ej. snatch test).
- **Tipos de movimientos**:
  - **Grind** (fuerza/tensión continua): deadlift, squat, press, TGU, windmill. Van al principio de la sesión.
  - **Balísticos** (potencia/acondicionamiento): swing, clean, snatch, high-pull. Van después o en bloques finales.
- **Pesos recomendados de inicio**:
  - Hombre: `12 kg` (baja condición) / `16 kg` (normal) / `20 kg` (fuerte).
  - Mujer: `6 kg` (baja condición) / `8 kg` (normal) / `12 kg` (fuerte).
- **Estructura de cada sesión**: Calentamiento (5–10 min, Calentamiento 1 ó 2) → Entrenamiento principal (20–40 min) → Enfriamiento/movilidad (5–10 min).
- **5 niveles de escalado**: `Básico` (≥3 simplificaciones), `Básico/Intermedio` (1–2), `Intermedio` (estándar), `Intermedio/Avanzado` (≥2 ejercicios avanzados/doble KB), `Avanzado` (todos en versión avanzada/doble KB). La matriz completa está en [efecto_kettlebell.json](../data/programs/efecto_kettlebell.json).
- **4 bloques (10 semanas, 4 días/semana)**: Fundamentos (S1–2) → Fuerza (S3–4) → Potencia (S5–6) → Acondicionamiento y Quema de Grasa (S7–10: intervalos, rondas, Tabata, AMRAP, escaleras y pirámides) + 1 semana de descarga activa.
- **Pruebas de Fuego** (cada 4 semanas y al final):
  1. **Aprendiz**: 100 swings en 5 min (`≥16 kg` H / `≥8 kg` M).
  2. **Maestro**: 100 snatches en 5 min (tabla oficial por sexo/edad/peso en JSON).
  3. **Héroe**: 1 dominada estricta con KB oficial en el pie (H) o peso corporal (M) + 1 clean&press por lado con ~1/2 peso corporal (H) o ~1/4 (M).
