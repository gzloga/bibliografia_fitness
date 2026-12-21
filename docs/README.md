# Base de Conocimiento — Fitness Revolucionario para App de Entrenamiento

Esta carpeta transforma los tres libros originales de Fitness Revolucionario (**Barra Libre**, **Efecto Kettlebell** y **El Plan Revolucionario**) en una base de conocimiento híbrida lista para diseñar y poblar una aplicación de **entrenamiento, planificación, nutrición y seguimiento corporal**.

> Los archivos originales (2 PDFs y 1 EPUB) permanecen intactos en la raíz del proyecto.

## Estructura del repositorio

```text
bibliografia_fitness/
├── data/                         # Capa 2: JSONs estructurados (seed DB / motor de reglas)
│   ├── exercises.json            # 114 ejercicios unificados + imágenes verificadas
│   ├── nutrition.json            # Grupos de alimentos, Plan R, Plan Rx, Volumen, R28, ciclos BL, ayuno, suplementos
│   ├── body_tracking.json        # Métricas, métodos % grasa, Proporciones Divinas, 7 esquemas de diarios
│   └── programs/
│       ├── barra_libre.json      # 4 fases, HIITs, Método Texas, estándares 1RM, calentamiento, Rito
│       └── efecto_kettlebell.json# 10 semanas (40 días), matriz de escalado, 3 Pruebas de Fuego
├── docs/                         # Capa 3: Documentación curada en Markdown
│   ├── README.md                 # Este índice
│   ├── domain_model.md           # Modelo ER (Mermaid), motores de cálculo y roadmap MVP
│   ├── methodology_training.md   # Metodología de entrenamiento Barra Libre + Efecto Kettlebell
│   ├── methodology_nutrition.md  # Metodología nutricional, hábitos, estancamientos y seguimiento
│   ├── exercises_barra_libre.md  # Manual técnico Barra Libre por exercise_id + imágenes
│   └── exercises_kettlebell.md   # Manual técnico Efecto Kettlebell por exercise_id + imágenes
├── raw/                          # Capa 1: Volcado fiel completo + imágenes deduplicadas
│   ├── barra_libre/              # book.md (286 págs.), manifest.json, images/ (104)
│   ├── efecto_kettlebell/        # book.md (292 págs.), manifest.json, images/ (243 únicas)
│   └── plan_revolucionario/      # book.md, chapters/ (38), manifest.json, images/ (63)
└── scripts/
    ├── extract_books.py          # Extracción PDF/EPUB -> raw/
    ├── build_exercises.py        # Generación de data/exercises.json y docs/exercises_*.md
    ├── build_programs.py         # Generación de data/programs/*.json
    ├── build_nutrition_tracking.py # Generación de data/nutrition.json y data/body_tracking.json
    └── validate_kb.py            # Validador de integridad (JSON, IDs, imágenes, enlaces, cobertura)
```

## Accesos rápidos

- **Para implementar el backend/BD y lógica**: empieza por [domain_model.md](domain_model.md) y los archivos de `data/`.
- **Entrenamiento**: [methodology_training.md](methodology_training.md), [exercises_barra_libre.md](exercises_barra_libre.md), [exercises_kettlebell.md](exercises_kettlebell.md).
- **Nutrición y seguimiento corporal**: [methodology_nutrition.md](methodology_nutrition.md), [nutrition.json](../data/nutrition.json), [body_tracking.json](../data/body_tracking.json).
- **Validación**: ejecuta `python scripts/validate_kb.py` tras cualquier edición.
