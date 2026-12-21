"""Build data/nutrition.json and data/body_tracking.json from Plan Revolucionario + Barra Libre + Efecto Kettlebell."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)


def build_nutrition() -> dict:
    return {
        "schema_version": "1.0",
        "sources": ["plan_revolucionario", "barra_libre"],
        "category_rules": {
            "priorizar": ">=60% de los alimentos de cada grupo",
            "moderar": "30-40% de los alimentos de cada grupo (válidos incluso a diario en menor medida)",
            "eliminar": "Máximo 5-10% (reservar para comidas libres/ocasiones especiales)",
        },
        "food_groups": {
            "vegetales": {
                "priorizar": [
                    "Acelgas", "Ajo puerro", "Alcachofas", "Apios", "Berenjenas", "Brócoli",
                    "Canónigos", "Cebollino", "Champiñones", "Col rizada", "Coliflor",
                    "Endivias", "Espárragos", "Espinacas", "Repollo", "Rúcula", "Setas",
                ],
                "moderar": ["Calabaza", "Cebolla", "Guisantes frescos", "Remolachas", "Zanahorias", "Pimientos", "Tomates"],
                "eliminar": ["Vegetales enlatados"],
                "notes": "Los vegetales congelados son válidos; evitar enlatados y no abusar de conservas en agua.",
            },
            "frutas": {
                "priorizar": ["Arándanos", "Frambuesas", "Fresas", "Moras", "Limón", "Pomelos", "Mandarinas", "Coco", "Aguacate"],
                "moderar": ["Cerezas", "Ciruela", "Kiwi", "Manzanas", "Melocotón", "Melón", "Naranja", "Nectarina", "Papaya", "Pera", "Piña", "Uvas"],
                "eliminar": ["Fruta deshidratada (pasas, dátiles, ciruelas)", "Frutas en lata o almíbar", "Mermeladas", "Zumos/jugos"],
                "notes": "En volumen la separación priorizar/moderar es flexible.",
            },
            "almidones": {
                "priorizar": [
                    "Camote/Boniato/Batata", "Patata", "Yuca", "Plátano macho verde",
                    "Zanahoria", "Calabaza", "Remolacha", "Arroz (grano largo)",
                ],
                "moderar": ["Quínoa", "Lentejas", "Avena", "Guisantes", "Trigo sarraceno", "Mijo", "Castañas"],
                "eliminar": ["Trigo", "Maíz", "Espelta", "Centeno", "Harinas, pastas, panes y galletas de cereales con gluten"],
                "resistant_starch_tip": "Patata, yuca y arroz cocinados recuperan parte de almidón resistente al enfriar o congelar; plátano macho verde es rico en almidón resistente.",
            },
            "proteinas": {
                "priorizar": [
                    "Carne de caza", "Sardinas", "Salmón", "Gambas", "Bacalao", "Pollo",
                    "Pavo", "Ternera o vaca", "Huevos", "Trucha", "Merluza",
                ],
                "moderar": [
                    "Gelatina", "Órganos", "Atún", "Mariscos y moluscos", "Cerdo", "Algas",
                    "Mero", "Pez espada", "Lubina", "Caballa", "Proteína de suero", "Lentejas",
                    "Soja fermentada (nato, miso, tempeh)",
                ],
                "eliminar": ["Proteína de soja no fermentada", "Proteína de trigo (gluten)", "Embutidos industriales", "Carnes procesadas"],
                "notes": "La proteína de suero es complemento; nunca debe reemplazar la comida real.",
            },
            "grasas": {
                "priorizar": ["Aguacate", "Yema de huevo", "Aceitunas", "Aceite de coco", "Aceite de oliva EV", "Ghee", "Mantequilla"],
                "moderar": ["Chocolate (>85%)", "Macadamias", "Pecanas", "Almendras", "Anacardos", "Avellanas", "Nueces", "Piñones", "Pistachos"],
                "eliminar": ["Chocolates de baja calidad", "Margarina", "Grasas trans", "Aceites vegetales (girasol, canola, soja, maíz...)"],
                "cooking_fat_tip": "Cocinar a alta temperatura con grasas saturadas estables (aceite de coco, ghee, manteca); aceite de oliva EV preferiblemente en crudo o guisos suaves.",
            },
            "lacteos": {
                "priorizar": ["Yogurt natural", "Kéfir", "Queso de leche cruda", "Requesón", "Mantequilla", "Leche de cabra"],
                "moderar": ["Leche fresca", "Queso azul", "Otros quesos curados", "Leche fresca desnatada"],
                "eliminar": ["Leche UHT", "Leche condensada", "Leche en polvo", "Quesos procesados", "Helados"],
                "notes": "Opcionales; pueden eliminarse si no se toleran.",
            },
            "bebidas": {
                "priorizar": ["Agua", "Té verde", "Infusiones", "Café"],
                "moderar": ["Agua de coco", "Leche de coco", "Kombucha", "Leche de almendras", "Leche de cabra", "Leche de vaca", "Leche de arroz", "Leche de avena", "Zumo natural", "Leche de soja"],
                "eliminar": ["Bebidas alcohólicas", "Refrescos / Sodas", "Bebidas light", "Bebidas deportivas", "Bebidas energéticas", "Zumos/jugos envasados"],
                "notes": "Evitar estimulantes (café/té) después de las 16-17h para no perjudicar el descanso.",
            },
            "hierbas_aderezos_especias": {
                "priorizar": [
                    "Ajo", "Perejil", "Raíz de jengibre", "Cilantro", "Menta", "Yerbabuena",
                    "Romero", "Albahaca", "Orégano", "Eneldo", "Canela", "Cúrcuma", "Curry",
                    "Vinagre balsámico", "Vinagre de manzana", "Sal marina",
                ],
                "moderar": ["Pimienta negra", "Pimentón", "Azafrán", "Nuez moscada", "Mostaza", "Tabasco", "Salsa miso", "Salsa de soya", "Mayonesa"],
                "eliminar": ["Caldos industriales", "Salsas envasadas", "Glutamato monosódico", "Aderezos industriales"],
                "notes": "El ácido acético del vinagre reduce el pico glucémico y aumenta saciedad.",
            },
            "endulzantes": {
                "priorizar": [],
                "moderar": ["Miel", "Xilitol (y otros polialcoholes)", "Stevia"],
                "eliminar": ["Azúcar refinada", "Fructosa", "Sirope de agave", "Jarabe de maíz", "Aspartamo", "Sucralosa", "Sacarina"],
            },
        },
        "plan_r": {
            "source_chapters": ["11. EL PLAN R", "Cuánto comer"],
            "description": "Plan visual y sostenible basado en comida real sin contar calorías.",
            "meal_frequency": "3 comidas principales al día (snacks solo si hay hambre real).",
            "post_workout_window_hours": [0, 3],
            "portion_techniques": {
                "hand_guide": {
                    "regular_meal": {
                        "proteina": "1-2 palmas de la mano",
                        "vegetales": "2-3 puños (o ilimitado en bajos en CH)",
                        "grasas": "2-3 pulgares (o 1/2 puño mujer / 1 puño hombre en aguacate/frutos secos)",
                        "almidones": "0-1 puño",
                        "frutas": "0-1 puño (2 al día orientativo)",
                    },
                    "post_workout_meal": {
                        "proteina": "1-2 palmas de la mano",
                        "vegetales": "1-2 puños",
                        "grasas": "0-1 pulgar (reducir para no ralentizar digestión)",
                        "almidones": "1-2 puños",
                        "frutas": "1 puño",
                    },
                    "source_images": [
                        "raw/plan_revolucionario/images/image_30.png",
                        "raw/plan_revolucionario/images/image_31.png",
                        "raw/plan_revolucionario/images/image_32.png",
                        "raw/plan_revolucionario/images/image_33.png",
                    ],
                },
                "plato_r": {
                    "regular": "Mayoría vegetales + proteína + grasa saludable + agua/té.",
                    "post_workout": "Almidones + vegetales + proteína + mínima grasa + fruta + agua/té.",
                },
                "listen_to_body": "Hara hachi bu: comer despacio, sin distracciones, hasta ~80% de saciedad.",
            },
            "daily_habits": [
                {"id": "habit_1", "name": "Comer despacio hasta el 80%", "description": "Masticar bien, sin distracciones, parar antes de estar lleno."},
                {"id": "habit_2", "name": "Proteína en cada comida", "description": "1-2 palmas de proteína de calidad en cada comida principal."},
                {"id": "habit_3", "name": "Vegetales en cada comida", "description": "2-3 puños en comidas generales, variando colores/tipos."},
                {"id": "habit_4", "name": "Grasas buenas cada día", "description": "Grasas naturales saludables para saciedad y salud hormonal."},
                {"id": "habit_5", "name": "Almidones post-entreno", "description": "Priorizar almidones tras el entrenamiento (ganarse el derecho)."},
                {"id": "habit_6", "name": "30 min ejercicio / moverse cada día", "description": "10.000 pasos/día + >=3 h actividad intensa/semana."},
                {"id": "habit_7", "name": "Dormir 7-8 horas", "description": "Recuperación hormonal (leptina, grelina, cortisol)."},
            ],
            "adherence_target_percent": 80,
            "troubleshooting": {
                "hambre": "Subir proteína y vegetales; añadir fruta extra (hasta 3); priorizar alimentos muy saciantes (carne, patata cocida, aguacate, huevos, atún, salmón); agua 30 min antes; vinagre de manzana.",
                "poca_energia": "Si tras 2-3 semanas persiste fatiga ('quemador de azúcar'), aumentar ligeramente almidones.",
                "antojos": "Agua/infusión, paseo, más proteína/grasa, fruta o 1/2 cdta miel, revisar sueño, magnesio/zinc o picolinato de cromo.",
                "resultados_lentos": "Reducir almidones (no proteína/grasa), probar quitar lácteos 2 semanas, vigilar exceso en mantequilla/frutos secos, considerar ayuno 16/8 o recargas.",
            },
        },
        "plan_rx": {
            "source_chapters": [
                "12. PLAN Rx CONOCE TU CUERPO",
                "13. PLAN Rx CALORIAS Y MACROS",
                "14. PLAN Rx RECARGAS",
                "15. PLAN RX FLEXIBILIDAD",
                "16. PLAN RX GESTIONANDO ESTANCAMIENTOS",
                "17. SEGUIMIENTOY AJUSTES",
            ],
            "bmr_formulas_harris_benedict": {
                "hombre": "66.473 + (13.751 * peso_kg) + (5.0033 * estatura_cm) - (6.55 * edad)",
                "mujer": "665.51 + (9.463 * peso_kg) + (1.8 * estatura_cm) - (4.6756 * edad)",
                "estimated_error_percent": [10, 15],
            },
            "activity_multipliers": {
                "baja": {"label": "Poca actividad (sedentario o ejercicio ligero 1-3 días/sem)", "factor": 1.375},
                "moderada": {"label": "Moderada (3-5 días/sem)", "factor": 1.55},
                "intensa": {"label": "Intensa (>5 días/sem)", "factor": 1.725},
            },
            "body_fat_levels": {
                "bajo_nivel_1": {"hombre_max_excl": 16, "mujer_max_excl": 25, "label": "Bajo - Nivel 1"},
                "medio_nivel_2": {"hombre_range": [16, 25], "mujer_range": [25, 35], "label": "Medio - Nivel 2"},
                "alto_nivel_3": {"hombre_min_excl": 25, "mujer_min_excl": 35, "label": "Alto - Nivel 3"},
            },
            "recommended_deficit_percent": {
                "bajo_nivel_1": {"normal": 15, "rapida": 20, "range": [15, 20]},
                "medio_nivel_2": {"normal": 20, "rapida": 25, "range": [20, 25]},
                "alto_nivel_3": {"normal": 20, "rapida": 25, "range": [20, 25]},
                "max_recommended_percent": 25,
            },
            "expected_fat_loss_per_week_g": {"range": [400, 1000], "kcal_per_kg_fat_approx": 7500},
            "macro_distribution_percent": {
                "ectomorfo": {"baja_actividad": {"P": 25, "C": 40, "G": 35}, "alta_actividad": {"P": 25, "C": 45, "G": 30}},
                "mesomorfo": {"baja_actividad": {"P": 30, "C": 35, "G": 35}, "alta_actividad": {"P": 30, "C": 40, "G": 30}},
                "endomorfo": {"baja_actividad": {"P": 35, "C": 25, "G": 40}, "alta_actividad": {"P": 35, "C": 30, "G": 35}},
                "activity_threshold_hours_per_week": 4,
                "default_if_unsure": {"nivel_1": "mesomorfo", "nivel_2_or_3": "endomorfo"},
                "post_workout_carb_share_min_percent": 60,
            },
            "refeeds": {
                "calories_above_maintenance_percent": [10, 20],
                "carb_increase_above_current_percent": [50, 100],
                "protein_rule": "Mantener constante",
                "fat_rule": "Reducir para cuadrar calorías",
                "carb_source_priority": "Almidones (glucosa) > fruta (fructosa)",
                "post_workout_carb_share_percent": 60,
                "timing": "Hacer coincidir con el entrenamiento más duro de la semana; no pesarse al día siguiente (retención de agua 3-4 g/g glucógeno).",
                "frequency_days": {
                    "bajo_nivel_1": [7, 10],
                    "medio_nivel_2": [10, 14],
                    "alto_nivel_3": [14, 20],
                },
                "caution": "No obligatorias si se progresa bien sin síntomas. Endomorfos nivel 3: evitar el primer mes.",
            },
            "flexibility": {
                "free_meals_per_week": {
                    "bajo_nivel_1": 2,
                    "medio_nivel_2": "1-2",
                    "alto_nivel_3": 1,
                },
                "free_meal_tips": ["No más de 1/sem en primeros 28 días", "Preferiblemente cena y fuera de casa", "Incluir proteína", "No en días consecutivos"],
                "diet_breaks": {
                    "duration_weeks": 1,
                    "calories": "Mantenimiento (comer hasta ~80%)",
                    "min_carbs_g_per_day": {"mujer": [100, 120], "hombre": [120, 150]},
                    "max_free_meals": 2,
                    "frequency_weeks": {
                        "bajo_nivel_1": [6, 8],
                        "medio_nivel_2": [8, 12],
                        "alto_nivel_3": [12, 16],
                    },
                    "post_break_action": "Recalcular calorías de mantenimiento y macros.",
                },
            },
            "plateau_decision_tree": {
                "image_ref": "raw/plan_revolucionario/images/image_42.png",
                "prerequisite": "Confirmar adherencia >=80% antes de ajustar.",
                "nodes": [
                    {"step": 1, "condition": "¿Primer estancamiento?", "yes": "Reducir calorías 10% y/o aumentar ejercicio (si <5 h/sem).", "no": "Ir al paso 2."},
                    {"step": 2, "condition": "¿Nivel de hambre y energía?", "bien": "Reducir calorías 10% y/o aumentar ejercicio.", "mal": "Ir al paso 3."},
                    {"step": 3, "condition": "¿Ya haces recargas?", "no": "Incorporar recargas según nivel de grasa.", "si": "Aumentar frecuencia de recargas o planificar semana de descanso (diet break)."},
                ],
            },
            "weekly_adjustment_rules": [
                {"id": "result_1", "case": "Sin cambios en % grasa ni masa magra", "action": "Revisar adherencia. Si persiste 2 semanas (o <300 g grasa/sem), aplicar árbol de estancamientos."},
                {"id": "result_2", "case": "Baja % grasa y se mantiene masa magra", "action": "Óptimo: continuar igual. Si no hay hambre y ritmo <300 g/sem por 2 semanas, bajar calorías 10%."},
                {"id": "result_3", "case": "Pierde más masa magra que grasa (2 semanas seguidas)", "action": "Subir proteína si <2 g/kg; revisar estancamiento, sobreentrenamiento, descanso y estrés; valorar recarga o +10% kcal."},
                {"id": "result_4", "case": "Gana grasa (en objetivo pérdida)", "action": "Reducir calorías 10%, revisar registro y subir actividad; revisar sueño/estrés."},
            ],
        },
        "lean_bulk": {
            "source_chapter": "19. GANAR VOLUMEN",
            "body_fat_cycling_range_percent": {"hombre": [12, 18], "mujer": [20, 26]},
            "calories_surplus_percent": [10, 15],
            "macros": {
                "protein_g_per_kg": 2.0,
                "carbs_g_per_kg": [3.0, 4.0],
                "fat": "Resto de calorías",
                "approx_percent": {"P": 25, "C": 45, "G": 30},
            },
            "meal_frequency": "3 grandes comidas + 1-2 snacks + batido post-entreno.",
            "expected_muscle_gain_kg_per_month": {"novato": [2.0, 3.0], "intermedio": [0.5, 1.0]},
            "excess_fat_warning_kg_per_month": 1.5,
            "free_meals_per_week_max": 3,
            "maintenance_cycling": "Pequeño superávit en días de entrenamiento (batido + almidón post-entreno) y ligero déficit en días de descanso.",
            "tracking_adjustments": [
                {"case": "Gana más músculo que grasa", "action": "Continuar hasta llegar al tope de % grasa y cambiar a definición."},
                {"case": "Gana más grasa que músculo", "action": "Reducir calorías ligeramente y revisar calidad del entrenamiento de fuerza."},
                {"case": "No gana ni músculo ni grasa", "action": "Aumentar calorías +10%."},
            ],
        },
        "plan_r28": {
            "source_chapter": "20. PLAN R 28",
            "principles": ["Sencillo y económico", "Nutritivo y adaptable", "Rico y variado"],
            "duration_days": 28,
            "components": [
                "Lista de alimentos (subconjunto Priorizar/Moderar)",
                "5 listas de compra (1 despensa mensual + 4 frescos semanales)",
                "Menú semanal L-D con 1 comida libre (cena sábado orientativa)",
                "Ritual semanal (1-2 h batch cooking fin de semana) + ritual noche anterior",
                "Ideas para llevar / comer fuera",
                "Recetario (>100 recetas)",
            ],
            "weekly_superfoods": {
                "semana_1": "Fermentos",
                "semana_2": "Órganos y huesos",
                "semana_3": "Especias y algas",
                "semana_4": "Almidones resistentes",
            },
        },
        "barra_libre_nutrition_cycles": {
            "source_pages": [134, 146, 147, 148, 149, 152, 153, 154, 157, 158, 159, 160, 164, 165, 166, 167, 168, 169, 170, 171, 172],
            "bmr_formulas": {
                "mifflin_st_jeor_hombre": "(10 * peso_kg) + (6.25 * altura_cm) - (5 * edad) + 5",
                "katch_mcardle": "370 + (21.6 * masa_magra_kg)",
                "recommended_method": "Media de ambas si se conoce % grasa.",
            },
            "activity_factor_barra_libre": 1.65,
            "hydration_l_per_1000_kcal": [1.0, 1.5],
            "blocks": {
                "dieta_inversa": {
                    "when": "Si comes >100-200 kcal por debajo de tu objetivo o vienes de déficit prolongado.",
                    "increment_kcal": [100, 150],
                    "every_days": [3, 4],
                    "macro_priority": ["1. Asegurar >=2 g/kg proteína", "2. Asegurar >=30% grasa", "3. Subir carbohidratos"],
                },
                "volumen": {
                    "body_fat_range_percent": [12, 18],
                    "surplus_percent": [10, 15],
                    "protein_g_per_kg": 2.0,
                    "carbs_g_per_kg": [3.0, 5.0],
                    "approx_percent": {"P": [20, 25], "C": [40, 45], "G": [35, 40]},
                    "meals": "3 grandes comidas + snack + batido post-entreno.",
                },
                "definicion": {
                    "deficit_percent": [15, 20],
                    "protein_g_per_kg": [2.2, 2.5],
                    "carbs_g_per_kg": [2.0, 4.0],
                    "duration_weeks_max": [4, 6],
                    "refeed": "1 día semanal",
                },
                "definicion_maxima": {
                    "max_starting_body_fat_percent": [12, 13],
                    "target_body_fat_percent": [6, 9],
                    "calories_formula": "peso_kg * 22 (±100 kcal)",
                    "protein": "30-40% (2.2-2.5 g/kg, comida real)",
                    "carbs": "15-20% (<1 g/kg; 100-150 g patata/arroz + fruta solo post-entreno)",
                    "fat": "40-60%",
                    "duration_weeks_max": [4, 6],
                    "max_frequency": "1 vez al año (esperar 10-12 meses)",
                    "refeed": "1 día semanal (+10-15% sobre mantenimiento, 50-60% CH)",
                    "if_option": "16/8 opcional",
                    "post_block": "Dieta inversa 10-15 días.",
                },
                "mantenimiento": {
                    "calories": "mantenimiento",
                    "approx_percent": {"P": [20, 25], "C": [40, 45], "G": [30, 40]},
                },
                "recarga": {
                    "calories_above_maintenance_percent": [10, 15],
                    "carbs_percent_of_day": [50, 60],
                    "post_workout_carb_share_min_percent": 50,
                    "training_day": True,
                    "source_priority": "Almidones sobre fruta; proteína constante; grasa baja.",
                },
            },
        },
        "intermittent_fasting": {
            "source_chapter": "22. AYUNO INTERMITENTE",
            "safe_window_hours": [16, 24],
            "warning_catabolism_hours": [60, 70],
            "protocols": [
                {"id": "16_8", "name": "Ayuno 16/8", "fast_hours": 16, "eat_window_hours": 8, "notes": "Saltarse desayuno o cena; ideal terminar >=2 h antes de dormir."},
                {"id": "warrior_diet", "name": "Dieta del Guerrero", "notes": "Ayuno hasta primera tarde, undereating (fruta/vegetales/proteína ligera), overeating nocturno con almidones."},
                {"id": "periodic_24h", "name": "Ayuno periódico 24h", "frequency": "1-2 días/semana", "notes": "Ej. cena 20h a cena 20h del día siguiente."},
            ],
            "contraindications": ["Embarazo", "Fatiga adrenal / estrés elevado", "Historial de trastornos alimenticios", "Hipoglucemia"],
        },
        "supplements": {
            "general_health": [
                {"name": "Magnesio (citrato)", "notes": "Cofactor metabólico, sueño, salud ósea."},
                {"name": "Vitamina D3", "dose": "1.000-2.000 UI/día", "notes": "Priorizar exposición solar; útil en invierno."},
                {"name": "Omega 3 (EPA/DHA)", "dose": "2 g/día inicial", "notes": "Si baja ingesta de pescado azul; guardar en nevera."},
            ],
            "performance_and_muscle": [
                {"name": "Proteína de suero (aislado/whey)", "dose": "20-25 g post-entreno", "notes": "Complemento si no se llega con comida real."},
                {"name": "Monohidrato de creatina", "dose": "4-6 g/día (0.1 g/kg en Fase IV Barra Libre)", "notes": "Sin fase de carga; pausar en Fase III Barra Libre."},
                {"name": "BCAA", "dose": "4-6 g, 30 min pre-entreno", "notes": "Opcional en Fase III Barra Libre (restricción fuerte)."},
            ],
            "fat_loss": [
                {"name": "Cafeína", "dose": "200 mg (o café cargado), 30 min pre-entreno", "notes": "Hacer descansos semanales para mantener sensibilidad."},
                {"name": "Extracto de té verde (catequinas)", "dose": "300-600 mg, 30 min pre-entreno", "notes": "Empezar en rango bajo; sinergia con cafeína."},
                {"name": "Especias termogénicas", "notes": "Cayena, canela, pimienta, jengibre (efecto pequeño)."},
            ],
        },
        "special_cases": {
            "disclaimer": "Información general no sustitutiva del diagnóstico o tratamiento médico.",
            "digestive_issues": {
                "low_acid": "Hierbas amargas (diente de león, hinojo, jengibre, cardo), enzimas digestivas, considerar betaína HCL/pancreatina/bromelina (2-3 meses).",
                "bloating_sii": "Plan R28; si persiste, protocolo bajo FODMAP 30 días (sin cereales, legumbres, miel, polialcoholes, lácteos no fermentados; añadir caldo de huesos y fermentos). Probióticos/prebióticos/glutamina.",
                "image_ref": "raw/plan_revolucionario/images/image_51.png",
            },
            "diabetes_prediabetes": "CH <=25-30% de vegetales/frutas; almidones mínimos y post-entreno; desayuno rico en proteína y grasa; almidón resistente, suero y magnesio.",
            "hypothyroidism": "Reducir/cocinar goitrógenos, evitar soja no fermentada, asegurar yodo (algas, marisco), selenio (nueces de Brasil), evitar cetogénica (mínimo 20-25% CH), Vit D y zinc.",
            "autoimmune_aip": "Protocolo paleo autoinmune 30 días: eliminar alcohol, aceites vegetales, cereales, frutos secos, legumbres, lácteos (salvo ghee/mantequilla), huevos, chocolate y solanáceas. Reintroducir dejando >=2 días por alimento. Potenciar glutatión (glicina/caldo de huesos), cúrcuma, Omega 3 y Vit D.",
        },
    }


def build_body_tracking() -> dict:
    return {
        "schema_version": "1.0",
        "sources": ["plan_revolucionario", "barra_libre", "efecto_kettlebell"],
        "recommended_measurement_frequency": "Semanal (mismo día y hora, en ayunas, mismas condiciones). No fiarse de una sola semana; evaluar tendencia mensual.",
        "metrics": [
            {"id": "weight_kg", "label": "Peso corporal", "unit": "kg", "primary": False, "note": "Indicador complementario; fluctúa por agua/glucógeno y ciclo menstrual."},
            {"id": "body_fat_pct", "label": "Porcentaje de grasa corporal", "unit": "%", "primary": True, "note": "Indicador principal de composición corporal."},
            {"id": "lean_mass_kg", "label": "Masa magra", "unit": "kg", "calculated": True, "formula": "weight_kg - (weight_kg * (body_fat_pct / 100))"},
            {"id": "wrist_cm", "label": "Muñeca no dominante", "unit": "cm", "source": "barra_libre", "note": "Punto más delgado; base para Proporciones Divinas."},
            {"id": "neck_cm", "label": "Cuello", "unit": "cm", "source": "barra_libre"},
            {"id": "shoulders_cm", "label": "Hombros", "unit": "cm", "source": "barra_libre"},
            {"id": "chest_cm", "label": "Pecho", "unit": "cm", "source": "barra_libre"},
            {"id": "bicep_left_cm", "label": "Bíceps izquierdo (tensado)", "unit": "cm", "source": "both"},
            {"id": "bicep_right_cm", "label": "Bíceps derecho (tensado)", "unit": "cm", "source": "both"},
            {"id": "waist_cm", "label": "Cintura (a la altura del ombligo)", "unit": "cm", "source": "both"},
            {"id": "hip_cm", "label": "Cadera (zona más ancha)", "unit": "cm", "source": "plan_revolucionario"},
            {"id": "thigh_left_cm", "label": "Muslo izquierdo (punto medio, tensado)", "unit": "cm", "source": "both"},
            {"id": "thigh_right_cm", "label": "Muslo derecho (punto medio, tensado)", "unit": "cm", "source": "both"},
            {"id": "knee_cm", "label": "Rodilla", "unit": "cm", "source": "barra_libre"},
            {"id": "calf_cm", "label": "Pantorrilla (punto medio)", "unit": "cm", "source": "barra_libre"},
            {"id": "progress_photos", "label": "Fotos semanales de progreso", "type": "image[]", "note": "Misma luz, postura y distancia."},
        ],
        "body_fat_estimation_methods": [
            {
                "id": "impedance",
                "name": "Báscula de impedancia bioeléctrica",
                "pros": "Rápida y fácil.",
                "cons": "Muy variable según hidratación, comida y ciclo menstrual.",
                "recommendation": "No es la opción principal recomendada.",
            },
            {
                "id": "caliper",
                "name": "Plicómetro / Adipómetro (3 a 7 pliegues)",
                "pros": "Barato, baja variabilidad, muestra distribución de grasa por zonas.",
                "cons": "Requiere consistencia en técnica (vertical vs horizontal y punto exacto).",
                "recommendation": "Método doméstico recomendado por ambos libros.",
            },
            {
                "id": "visual",
                "name": "Estimación visual por comparación",
                "pros": "Gratis y complementaria.",
                "reference_images": {
                    "hombre_3_10": "raw/plan_revolucionario/images/image_2.jpeg",
                    "hombre_15_30": "raw/plan_revolucionario/images/image_3.jpeg",
                    "mujer_11_18": "raw/plan_revolucionario/images/image_4.jpeg",
                    "mujer_20_35": "raw/plan_revolucionario/images/image_5.jpeg",
                    "barra_libre_hombres_1": "raw/barra_libre/images/img_100.jpeg",
                    "barra_libre_hombres_2": "raw/barra_libre/images/img_101.jpeg",
                },
            },
            {
                "id": "advanced",
                "name": "DEXA / Peso hidrostático",
                "pros": "Máxima precisión en grasa y masa muscular.",
                "cons": "Coste y acceso clínico.",
            },
        ],
        "divine_proportions": {
            "source": "barra_libre",
            "source_pages": [236, 237, 238],
            "golden_ratio": 1.61,
            "when_to_measure": "Tras Fase III (bajo % grasa) para evitar distorsión en cintura/muslos.",
            "ratios": [
                {"target": "bicep_cm", "reference": "wrist_cm", "multiplier_range": [2.3, 2.5], "formula": "bicep_cm / wrist_cm"},
                {"target": "chest_cm", "reference": "wrist_cm", "multiplier_range": [6.0, 6.5], "formula": "chest_cm / wrist_cm"},
                {"target": "shoulders_cm", "reference": "waist_cm", "multiplier_range": [1.61, 1.61], "formula": "shoulders_cm / waist_cm"},
                {"target": "calf_cm", "reference": "bicep_cm", "multiplier_range": [1.0, 1.0], "formula": "calf_cm == bicep_cm"},
                {"target": "neck_cm", "reference": "calf_cm", "multiplier_range": [1.0, 1.0], "formula": "neck_cm == calf_cm"},
                {"target": "thigh_cm", "reference": "knee_cm", "multiplier_range": [1.61, 1.75], "formula": "thigh_cm / knee_cm"},
            ],
            "selection_rule": "Elegir máximo 2 zonas retrasadas para Fase IV combinando ratios con espejo.",
        },
        "diary_schemas": {
            "workout_session_log": {
                "fields": {
                    "id": "string (uuid)",
                    "user_id": "string",
                    "program_id": "barra_libre | efecto_kettlebell | custom",
                    "phase_or_week_id": "string",
                    "session_template_id": "string",
                    "date": "YYYY-MM-DD",
                    "duration_minutes": "number",
                    "completed": "boolean",
                    "kb_level_achieved": "basico | basico_intermedio | intermedio | intermedio_avanzado | avanzado | null",
                    "hiit_time_seconds": "number | null",
                    "custom_metrics": "Record<string, number> (ej. max_reps_1min, total_reps_burpees, rounds_block_1)",
                    "notes": "string (molestias, energía, descansos)",
                }
            },
            "workout_set_log": {
                "fields": {
                    "id": "string (uuid)",
                    "session_log_id": "string",
                    "exercise_id": "string (FK -> data/exercises.json)",
                    "set_type": "warmup | work | density_block | hiit_round",
                    "set_number": "number",
                    "weight_kg": "number | null",
                    "reps_completed": "number | null",
                    "duration_seconds": "number | null",
                    "side": "both | left | right | null",
                    "rest_seconds": "number | null",
                    "tempo_or_rpe_note": "string | null",
                    "completed_cleanly": "boolean",
                }
            },
            "nutrition_daily_log": {
                "fields": {
                    "id": "string (uuid)",
                    "user_id": "string",
                    "date": "YYYY-MM-DD",
                    "plan_mode": "plan_r | plan_rx | lean_bulk | mantenimiento | dieta_inversa | definicion_maxima",
                    "day_type": "training | rest | refeed | diet_break | fasting",
                    "target_kcal": "number | null",
                    "actual_kcal": "number | null",
                    "protein_g": "number | null",
                    "carbs_g": "number | null",
                    "fat_g": "number | null",
                    "post_workout_carbs_g": "number | null",
                    "water_liters": "number | null",
                    "free_meal_used": "boolean",
                    "fasting_hours": "number | null",
                    "notes": "string | null",
                }
            },
            "daily_habits_log": {
                "fields": {
                    "id": "string (uuid)",
                    "user_id": "string",
                    "date": "YYYY-MM-DD",
                    "habit_1_eat_slow_80": "boolean",
                    "habit_2_protein_every_meal": "boolean",
                    "habit_3_veggies_every_meal": "boolean",
                    "habit_4_healthy_fats_daily": "boolean",
                    "habit_5_starches_post_workout": "boolean",
                    "habit_6_exercise_30min": "boolean",
                    "habit_7_sleep_7_8h": "boolean",
                    "adherence_pct": "number (calculado: trues / 7 * 100; objetivo >=80%)",
                }
            },
            "body_measurement_log": {
                "fields": {
                    "id": "string (uuid)",
                    "user_id": "string",
                    "date": "YYYY-MM-DD",
                    "weight_kg": "number",
                    "body_fat_pct": "number",
                    "estimation_method": "caliper | impedance | visual | dexa | hydrostatic",
                    "lean_mass_kg": "number (calculado)",
                    "wrist_cm": "number | null",
                    "neck_cm": "number | null",
                    "shoulders_cm": "number | null",
                    "chest_cm": "number | null",
                    "bicep_left_cm": "number | null",
                    "bicep_right_cm": "number | null",
                    "waist_cm": "number | null",
                    "hip_cm": "number | null",
                    "thigh_left_cm": "number | null",
                    "thigh_right_cm": "number | null",
                    "knee_cm": "number | null",
                    "calf_cm": "number | null",
                    "photo_urls": "string[]",
                }
            },
            "weekly_checkin_log": {
                "fields": {
                    "id": "string (uuid)",
                    "user_id": "string",
                    "week_start_date": "YYYY-MM-DD",
                    "avg_habit_adherence_pct": "number",
                    "delta_weight_kg": "number | null",
                    "delta_fat_kg": "number | null",
                    "delta_lean_mass_kg": "number | null",
                    "energy_level": "1..5",
                    "hunger_level": "1..5",
                    "sleep_quality": "1..5",
                    "stress_level": "1..5",
                    "detected_outcome": "result_1 | result_2 | result_3 | result_4 | bulk_optimal | bulk_too_much_fat | bulk_stalled",
                    "recommended_action": "string",
                }
            },
            "fire_test_attempt_log": {
                "fields": {
                    "id": "string (uuid)",
                    "user_id": "string",
                    "test_id": "test_aprendiz | test_maestro | test_heroe",
                    "date": "YYYY-MM-DD",
                    "kb_weight_kg": "number",
                    "result_value": "number (reps en 5 min o 1RM/completado)",
                    "passed": "boolean",
                    "notes": "string | null",
                }
            },
        },
    }


def main() -> None:
    nutrition = build_nutrition()
    tracking = build_body_tracking()
    (DATA / "nutrition.json").write_text(json.dumps(nutrition, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "body_tracking.json").write_text(json.dumps(tracking, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote data/nutrition.json ({len(nutrition['food_groups'])} food groups)")
    print(f"Wrote data/body_tracking.json ({len(tracking['metrics'])} metrics, {len(tracking['diary_schemas'])} diary schemas)")


if __name__ == "__main__":
    main()
