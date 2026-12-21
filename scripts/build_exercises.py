"""Build data/exercises.json and docs/exercises_*.md from extracted raw/ books."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
DATA = ROOT / "data"
DOCS = ROOT / "docs"

DATA.mkdir(exist_ok=True)
DOCS.mkdir(exist_ok=True)


def load_manifest(book: str) -> dict[str, Any]:
    return json.loads((RAW / book / "manifest.json").read_text(encoding="utf-8"))


def load_pages(book: str) -> dict[int, str]:
    text = (RAW / book / "book.md").read_text(encoding="utf-8")
    pages: dict[int, str] = {}
    for chunk in re.split(r"(?=<!-- PAGE \d+ -->)", text):
        m = re.match(r"<!-- PAGE (\d+) -->", chunk)
        if m:
            pages[int(m.group(1))] = chunk
    return pages


def get_real_images(book: str, man: dict[str, Any], page_nums: list[int]) -> list[str]:
    out: list[str] = []
    for p in page_nums:
        for fname in man["pages"].get(str(p), []):
            meta = man["images"].get(fname, {})
            if meta.get("width", 0) >= 120 and meta.get("height", 0) >= 100 and len(meta.get("pages", [])) <= 3:
                rel = f"raw/{book}/images/{fname}"
                if rel not in out:
                    out.append(rel)
    return out


def clean_page_text(chunk: str, book_header_tokens: tuple[str, ...]) -> str:
    lines = []
    for line in chunk.splitlines():
        s = line.strip()
        if not s:
            lines.append("")
            continue
        if s.startswith(("<!--", "### Página", "---")):
            continue
        if any(s.startswith(tok) for tok in book_header_tokens):
            continue
        if re.fullmatch(r"\d{1,3}", s):
            continue
        if s.lower() in {"ver video", "ver vídeo"}:
            continue
        lines.append(line.rstrip())
    txt = "\n".join(lines)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    return txt


def ex(
    eid: str,
    name: str,
    sources: list[str],
    equipment: list[str],
    category: str,
    pattern: str,
    unilateral: bool,
    difficulty: str,
    muscles: list[str],
    cues: list[str],
    mistakes: list[str],
    variants: list[str] | None = None,
    aliases: list[str] | None = None,
    bl_pages: list[int] | None = None,
    kb_pages: list[int] | None = None,
    kb_img_pages: list[int] | None = None,
    bl_img_pages: list[int] | None = None,
) -> dict[str, Any]:
    sp: dict[str, list[int]] = {}
    if bl_pages:
        sp["barra_libre"] = bl_pages
    if kb_pages:
        sp["efecto_kettlebell"] = kb_pages
    item: dict[str, Any] = {
        "id": eid,
        "name": name,
        "aliases": aliases or [],
        "sources": sources,
        "equipment": equipment,
        "category": category,
        "movement_pattern": pattern,
        "unilateral": unilateral,
        "difficulty": difficulty,
        "primary_muscles": muscles,
        "cues": cues,
        "common_mistakes": mistakes,
        "variants": variants or [],
        "source_pages": sp,
        "images": [],
    }
    item["_bl_img_pages"] = bl_img_pages if bl_img_pages is not None else (bl_pages or [])
    item["_kb_img_pages"] = kb_img_pages if kb_img_pages is not None else (kb_pages or [])
    return item


EXERCISES: list[dict[str, Any]] = [
    # ==================== BARRA LIBRE: BÁSICOS ====================
    ex(
        "barbell_squat", "Sentadilla trasera con barra", ["barra_libre"],
        ["barra", "rack"], "basico", "squat", False, "intermedio",
        ["cuadriceps", "gluteos", "isquiotibiales", "core", "espalda_alta"],
        [
            "Barra sobre trapecios (nunca en el cuello), escápulas retraídas, agarre lo más cerrado posible.",
            "Pies a la anchura de hombros o ligeramente más, puntas ~30° hacia afuera.",
            "Iniciar movimiento llevando la cadera atrás; rodillas alineadas sobre los pies.",
            "Peso en talones, trayectoria vertical, bajar al menos hasta paralelo (cadera bajo rodilla si hay movilidad).",
            "Inhalar antes de bajar (maniobra Valsalva) y mantener tensión lumbar; mirada fija 2-3 m al frente.",
        ],
        ["Colapsar rodillas hacia adentro", "Butt-wink / perder curva lumbar", "Mirar al espejo rompiendo cuello neutral", "Subir cadera más rápido que el torso"],
        ["barbell_front_squat", "air_squat", "kb_squat"], ["sentadilla", "back squat"],
        bl_pages=[75, 76, 77, 78], bl_img_pages=[75, 76, 77],
    ),
    ex(
        "barbell_deadlift", "Peso muerto con barra", ["barra_libre"],
        ["barra", "discos"], "basico", "hinge", False, "intermedio",
        ["isquiotibiales", "gluteos", "erectores_espinales", "dorsal", "trapecio", "agarre"],
        [
            "Barra a mitad de espinilla, pies bajo cadera a ~5 cm de la barra.",
            "Espalda neutra/recta con curva lumbar natural, pecho alto, retracción escapular.",
            "Barra pegada a las piernas durante todo el recorrido en línea vertical.",
            "Primero extender rodillas elevando torso; al pasar rodillas extender cadera completamente.",
            "Peso en talones; no tirar con los brazos, solo sujetar. Bajar de forma controlada.",
        ],
        ["Encorvar la espalda lumbar", "Alejar la barra del cuerpo", "Soltar el peso desde arriba", "Usar calzado con suela blanda o cámara de aire"],
        ["barbell_romanian_deadlift", "barbell_unilateral_deadlift", "kb_deadlift"], ["peso muerto"],
        bl_pages=[78, 79, 80, 81, 82], bl_img_pages=[79, 80, 81, 82],
    ),
    ex(
        "barbell_bench_press", "Press de banca", ["barra_libre"],
        ["barra", "banco", "rack"], "basico", "push_horizontal", False, "basico",
        ["pectoral", "deltoides_anterior", "triceps"],
        [
            "Escápulas retraídas y abajo contra el banco; curvatura lumbar natural sin hiperarquear.",
            "Pies firmemente apoyados en el suelo; pulgares rodeando la barra.",
            "Agarre intermedio (55-70 cm entre índices); antebrazos verticales bajo la barra.",
            "Ángulo de codos ~45° respecto al torso; pensar en 'partir la barra'.",
            "Tocar ligeramente el pecho (entre mitad y base del esternón) y subir explosivo hasta bloquear codos mirando un punto fijo en el techo.",
        ],
        ["Agarre suicida sin pulgar", "Abrir demasiado los codos (90°)", "Media repetición sin bajar al pecho", "Empujar con la cabeza o levantar los pies"],
        ["close_grip_bench_press", "kb_floor_press", "push_up"], ["press banca"],
        bl_pages=[83, 84, 85, 86, 87, 88], bl_img_pages=[84, 85, 87],
    ),
    ex(
        "barbell_overhead_press", "Press militar con barra", ["barra_libre"],
        ["barra", "rack"], "basico", "push_vertical", False, "intermedio",
        ["deltoides", "triceps", "trapecio", "core"],
        [
            "Barra en clavículas apoyada en deltoides anteriores y talón de la mano.",
            "Codos ligeramente adelantados, antebrazos perpendiculares al suelo.",
            "Pies a anchura de cadera; glúteos y abdomen tensos; mirada fija al frente.",
            "Inclinar ligeramente atrás el torso (no hiperextender) para dejar pasar la barra recta cerca de la cara.",
            "Al pasar la cabeza, meterse debajo de la barra con codos bloqueados y 'hombros activos' (encogimiento).",
        ],
        ["Rodear la cabeza con la barra", "Hiperextender la zona lumbar", "Apoyar la barra en los dedos/muñecas dobladas"],
        ["barbell_push_press", "barbell_javelin_press", "kb_press"], ["press militar", "press de hombros"],
        bl_pages=[88, 89, 90], bl_img_pages=[90],
    ),
    ex(
        "barbell_clean", "Power Clean con barra", ["barra_libre"],
        ["barra", "discos"], "basico", "full_body", False, "avanzado",
        ["gluteos", "isquiotibiales", "cuadriceps", "trapecio", "espalda", "core"],
        [
            "Aprender de arriba abajo: posición de rack (codos altos, húmeros paralelos al suelo) -> hang/jumping position -> suelo.",
            "Primera fase como peso muerto hasta mitad de muslo manteniendo brazos completamente rectos.",
            "Extensión explosiva de cadera (salto) antes de encoger trapecios y tirar con brazos.",
            "Rotar codos rápido para recibir en rack con rodillas semiflexionadas.",
            "Descender pasando por posición de salto amortiguando con trapecios antes de bajar al suelo.",
        ],
        ["Doblar los brazos antes de extender la cadera", "No activar los trapecios", "Separar la barra del cuerpo", "Recibir con codos bajos apuntando al suelo"],
        ["kb_clean"], ["clean", "power clean"],
        bl_pages=[91, 92, 93, 94, 95, 96], bl_img_pages=[92, 94, 95],
    ),

    # ==================== BARRA LIBRE: ACCESORIOS ====================
    ex(
        "barbell_front_squat", "Sentadilla frontal con barra", ["barra_libre"],
        ["barra", "rack"], "accesorio", "squat", False, "intermedio",
        ["cuadriceps", "core", "espalda_alta", "gluteos"],
        [
            "Barra en posición de rack (sobre deltoides anteriores), codos altos y húmeros paralelos al suelo.",
            "Si falta flexibilidad, sujetar con dedos índice y medio.",
            "Torso lo más vertical posible; rodillas hacia afuera y adelante sobre los pies.",
            "Bajar al menos hasta paralelo manteniendo presión intraabdominal.",
        ],
        ["Dejar caer los codos", "Inclinar el torso hacia adelante", "Sostener la barra con las muñecas en vez de hombros"],
        ["barbell_squat", "kb_rack_squat"], ["sentadilla frontal", "front squat"],
        bl_pages=[97, 98, 99], bl_img_pages=[99],
    ),
    ex(
        "barbell_row", "Remo con barra (Pendlay)", ["barra_libre"],
        ["barra", "discos"], "accesorio", "pull", False, "intermedio",
        ["dorsal", "espalda_alta", "romboides", "biceps", "core"],
        [
            "Barra parte y termina en el suelo en cada repetición.",
            "Torso casi paralelo al suelo con hombros más altos que la cadera y curva lumbar protegida.",
            "Tirar de la barra hasta tocar las costillas inferiores.",
            "Bajar la barra al suelo, soltar aire y reiniciar sin mantenerla colgada.",
        ],
        ["Usar demasiado peso y balancear el torso", "Bajar el torso para acortar el recorrido", "Perder la curva lumbar"],
        ["kb_row", "inverted_row"], ["remo", "remo con barra", "row"],
        bl_pages=[99, 100, 101], bl_img_pages=[99, 100],
    ),
    ex(
        "barbell_romanian_deadlift", "Peso muerto rumano", ["barra_libre"],
        ["barra", "discos"], "accesorio", "hinge", False, "intermedio",
        ["isquiotibiales", "gluteos", "erectores_espinales"],
        [
            "Empieza de pie (desde rack o tras peso muerto) en fase excéntrica.",
            "Rodillas ligeramente flexionadas con ángulo fijo durante todo el movimiento.",
            "Llevar cadera atrás deslizando la barra pegada a las piernas; activar dorsales.",
            "Bajar hasta justo antes de perder integridad lumbar y revertir.",
        ],
        ["Adelantar las rodillas transfiriendo carga a cuádriceps", "Separar la barra de las piernas", "Redondear la espalda baja"],
        ["barbell_deadlift", "kb_single_leg_deadlift"], ["peso muerto rumano", "peso muerto piernas rectas"],
        bl_pages=[101, 102], bl_img_pages=[102],
    ),
    ex(
        "barbell_push_press", "Push press con barra", ["barra_libre"],
        ["barra", "rack"], "accesorio", "push_vertical", False, "intermedio",
        ["deltoides", "triceps", "cuadriceps", "gluteos", "core"],
        [
            "Barra apoyada en hombros/clavículas, no en manos.",
            "Rápida flexión de cadera y rodillas (1/4 sentadilla) con torso vertical.",
            "Extender violentamente desde los talones y completar el empuje con brazos.",
            "Permite levantar un 20-30% más que el press militar estricto.",
        ],
        ["Inclinar torso hacia adelante en la flexión", "Empujar desde puntas en vez de talones", "Fuga de potencia por barra en las manos"],
        ["barbell_overhead_press", "kb_push_press"], ["push press"],
        bl_pages=[102, 103], bl_img_pages=[103],
    ),
    ex(
        "barbell_sit_up", "Sit-up con barra", ["barra_libre"],
        ["barra"], "core", "core", False, "intermedio",
        ["abdomen", "flexores_cadera", "hombros"],
        [
            "Tumbado boca arriba, piernas estiradas, barra sobre brazos extendidos como en final de press banca.",
            "Contraer abdominales para elevar el torso hasta quedar sentado en ángulo recto con la barra sobre la cabeza.",
        ],
        ["No controlar el descenso", "Usar peso excesivo sin control"],
        ["hanging_leg_raise", "plank"], ["sit-up con barra"],
        bl_pages=[104], bl_img_pages=[105],
    ),
    ex(
        "barbell_roll_out", "Roll-out con barra", ["barra_libre"],
        ["barra", "discos"], "core", "core", False, "intermedio",
        ["abdomen", "core", "dorsal", "hombros"],
        [
            "Usar barra cargada con discos redondos (o rueda abdominal).",
            "De rodillas, rodar la barra hacia adelante manteniendo espalda neutra y abdomen tenso, y regresar.",
        ],
        ["Arquear la zona lumbar al extenderse"],
        ["plank"], ["roll-out", "roll-out con barra"],
        bl_pages=[105], bl_img_pages=[105],
    ),
    ex(
        "barbell_lunge", "Desplante / zancada con barra", ["barra_libre"],
        ["barra", "rack"], "accesorio", "squat", True, "intermedio",
        ["cuadriceps", "gluteos", "isquiotibiales", "core"],
        [
            "Barra en espalda igual que en sentadilla; pies cerca con puntas casi al frente.",
            "Zancada controlada hasta ~90° en ambas rodillas sin golpear el suelo con la rodilla trasera.",
            "Empujar desde el talón de la pierna adelantada para volver; torso cercano a la vertical.",
            "Si molestan las rodillas, hacer zancada hacia atrás.",
        ],
        ["Dejar caer la rodilla trasera contra el suelo", "Empujar desde la punta del pie"],
        ["kb_lunge", "bodyweight_lunge"], ["desplantes con barra", "zancada con barra"],
        bl_pages=[107, 108], bl_img_pages=[108],
    ),
    ex(
        "barbell_javelin_press", "Press unilateral jabalina con barra", ["barra_libre"],
        ["barra"], "accesorio", "push_vertical", True, "avanzado",
        ["deltoides", "antebrazo", "core", "triceps"],
        [
            "Agarrar la barra por el centro con una sola mano y empujar verticalmente manteniendo el equilibrio.",
            "Si no es posible equilibrar la barra vacía, sustituir por mancuerna o kettlebell.",
        ],
        ["Perder alineación de la muñeca o estabilidad del torso"],
        ["kb_press", "barbell_overhead_press"], ["press jabalina", "press unilateral"],
        bl_pages=[108, 109], bl_img_pages=[109],
    ),
    ex(
        "barbell_unilateral_curl", "Curl unilateral con barra", ["barra_libre"],
        ["barra"], "aislamiento", "isolation", True, "avanzado",
        ["biceps", "antebrazo", "agarre"],
        [
            "Agarrar barra por el centro con una mano y realizar curl controlando el equilibrio lateral.",
        ],
        ["Usar inercia o balanceo"],
        ["barbell_bicep_curl"], ["curl unilateral"],
        bl_pages=[109], bl_img_pages=[109],
    ),
    ex(
        "barbell_unilateral_deadlift", "Peso muerto unilateral con barra", ["barra_libre"],
        ["barra", "discos"], "accesorio", "hinge", True, "intermedio",
        ["oblicuos", "agarre", "gluteos", "isquiotibiales", "core"],
        [
            "Barra colocada a un lado del cuerpo; técnica idéntica al peso muerto pero agarrando con una mano.",
            "Mantener torso sin inclinación lateral; empezar con poco peso.",
        ],
        ["Inclinar el torso hacia el lado de la barra", "Encorvar la espalda"],
        ["kb_suitcase_deadlift"], ["peso muerto unilateral"],
        bl_pages=[109, 110], bl_img_pages=[110],
    ),

    # ==================== BARRA LIBRE: AISLAMIENTO ====================
    ex(
        "barbell_bicep_curl", "Curl de bíceps con barra", ["barra_libre"],
        ["barra"], "aislamiento", "isolation", False, "basico",
        ["biceps", "antebrazo"],
        [
            "Agarre supino a anchura de hombros, codos cerca del cuerpo, muñecas rectas.",
            "Flexionar codos controladamente sin balancear la cadera; mantener leve tensión abajo sin bloquear del todo.",
        ],
        ["Balancear cadera o espalda", "Usar carga excesiva en aislamiento"],
        ["barbell_reverse_curl", "chin_up", "kb_towel_bicep_curl"], ["curl con barra", "curl de bíceps"],
        bl_pages=[111, 112], bl_img_pages=[112],
    ),
    ex(
        "barbell_reverse_curl", "Curl de bíceps invertido con barra", ["barra_libre"],
        ["barra"], "aislamiento", "isolation", False, "basico",
        ["antebrazo", "braquiorradial", "biceps"],
        [
            "Agarre prono (palmas hacia abajo/ti), codos cerca del cuerpo, muñecas rectas.",
            "Aguantar 1 segundo arriba y bajar controlado; no usar mucho peso.",
        ],
        ["Doblar las muñecas", "Usar demasiado peso"],
        ["barbell_bicep_curl"], ["curl invertido", "curl de bíceps invertido"],
        bl_pages=[112, 113], bl_img_pages=[113],
    ),
    ex(
        "barbell_shrug", "Encogimiento de hombros con barra", ["barra_libre"],
        ["barra", "discos"], "aislamiento", "isolation", False, "basico",
        ["trapecio", "agarre"],
        [
            "De pie como en posición final de peso muerto, brazos rectos.",
            "Elevar hombros directamente hacia las orejas sin rotarlos; aguantar 2 segundos arriba y bajar.",
        ],
        ["Rodar los hombros en círculos"],
        [], ["encogimientos", "encogimiento con barra", "shrugs"],
        bl_pages=[113, 114], bl_img_pages=[114],
    ),
    ex(
        "barbell_calf_raise", "Elevación de talones con barra", ["barra_libre"],
        ["barra", "rack"], "aislamiento", "isolation", False, "basico",
        ["gemelos", "pantorrillas"],
        [
            "Barra en espalda como en sentadilla; apoyar parte delantera del pie sobre superficie elevada (discos).",
            "Subir al máximo de puntillas, aguantar 2 segundos y bajar controlado sin rebotar.",
            "Trabajar en jaula de potencia por seguridad; 10-15 repeticiones (predominio fibras lentas).",
        ],
        ["Rebotar en la parte baja", "Perder tensión del torso"],
        [], ["elevacion de talones", "elevaciones de talón"],
        bl_pages=[114, 115], bl_img_pages=[115],
    ),

    # ==================== EFECTO KETTLEBELL: DEADLIFT ====================
    ex(
        "kb_deadlift", "Deadlift básico con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "hinge", False, "basico",
        ["gluteos", "isquiotibiales", "espalda_baja", "core"],
        [
            "Pies algo más abiertos que hombros, kettlebell entre los pies.",
            "Bisagra de cadera, pecho alto, hombros atrás (retracción escapular), cuello neutral mirando 2-3 m al frente.",
            "Practicar a pocos centímetros de una pared para asegurar buena postura.",
        ],
        ["Encorvar la espalda", "Sobreextender el cuello", "Adelantar o soltar los hombros"],
        ["kb_suitcase_deadlift", "kb_sumo_deadlift", "barbell_deadlift"], ["deadlift"],
        kb_pages=[55, 56, 57, 58, 59, 60, 61], kb_img_pages=[57, 58, 59, 60, 61],
    ),
    ex(
        "kb_suitcase_deadlift", "Deadlift maleta con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "hinge", True, "basico",
        ["gluteos", "isquiotibiales", "oblicuos", "core", "agarre"],
        ["Levantar kettlebell por un lado del cuerpo como un maletín evitando inclinación lateral."],
        ["Dejar caer el hombro hacia el lado cargado"],
        ["kb_deadlift", "barbell_unilateral_deadlift"], ["deadlift maleta"],
        kb_pages=[62], kb_img_pages=[62],
    ),
    ex(
        "kb_sumo_deadlift", "Deadlift sumo con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "hinge", False, "basico",
        ["aductores", "gluteos", "isquiotibiales", "cuadriceps"],
        ["Piernas más abiertas con puntas hacia afuera; kettlebell sube verticalmente entre las piernas."],
        ["Colapsar rodillas hacia adentro"],
        ["kb_deadlift"], ["deadlift sumo"],
        kb_pages=[63], kb_img_pages=[63],
    ),
    ex(
        "kb_deadlift_high_pull", "Deadlift high pull con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "pull", False, "intermedio",
        ["gluteos", "isquiotibiales", "trapecio", "hombros"],
        ["Extensión rápida de cadera seguida de tirón vertical hasta altura de barbilla/pecho."],
        ["Tirar antes de extender la cadera"],
        ["kb_high_pull"], ["deadlift high pull"],
        kb_pages=[64], kb_img_pages=[64],
    ),
    ex(
        "kb_single_leg_deadlift", "Deadlift con una pierna", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "hinge", True, "intermedio",
        ["isquiotibiales", "gluteos", "core", "estabilizadores_cadera"],
        ["Mantener espalda recta y cadera cuadrada mientras una pierna se extiende atrás buscando equilibrio."],
        ["Rotar la cadera abriendo la pelvis"],
        ["kb_deadlift"], ["deadlift con 1 pierna", "deadlift 1 pierna"],
        kb_pages=[65, 66, 67], kb_img_pages=[65, 66, 67],
    ),

    # ==================== EFECTO KETTLEBELL: SQUAT ====================
    ex(
        "kb_squat", "Squat básico con kettlebell (Goblet)", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "squat", False, "basico",
        ["cuadriceps", "gluteos", "core"],
        ["Kettlebell al pecho con ambas manos; inspirar al bajar y espirar al subir; talones pegados al suelo."],
        ["Despegar talones del suelo", "Dejar caer el torso hacia adelante"],
        ["kb_rack_squat", "barbell_squat"], ["squat", "goblet squat"],
        kb_pages=[68, 69, 70, 71, 72], kb_img_pages=[70, 71, 72],
    ),
    ex(
        "kb_rack_squat", "Squat en rack", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "squat", True, "intermedio",
        ["cuadriceps", "gluteos", "core", "hombros"],
        ["Sujetar kettlebell en posición de rack (un lado); torso vertical y abdomen tenso."],
        ["Dejar caer el codo o inclinar el torso"],
        ["kb_double_rack_squat", "kb_squat"], ["squat en rack"],
        kb_pages=[73, 74], kb_img_pages=[73, 74],
    ),
    ex(
        "kb_double_rack_squat", "Squat en rack doble", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "squat", False, "avanzado",
        ["cuadriceps", "gluteos", "core", "espalda_alta"],
        ["Dos kettlebells en rack doble; escápulas retraídas y torso lo más recto posible."],
        ["Doblar el torso hacia adelante por la carga"],
        ["kb_rack_squat", "barbell_front_squat"], ["squat en rack doble"],
        kb_pages=[75, 76], kb_img_pages=[75, 76],
    ),
    ex(
        "kb_lunge", "Desplante con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "squat", True, "basico",
        ["cuadriceps", "gluteos", "isquiotibiales", "core"],
        ["Alternar agarres (lado, rack o pecho); rodilla adelantada sobre tobillo, torso erguido."],
        ["Inclinar torso excesivamente o golpear rodilla trasera"],
        ["kb_lateral_lunge", "barbell_lunge"], ["desplante", "desplantes"],
        kb_pages=[77, 78, 79], kb_img_pages=[77, 78, 79],
    ),
    ex(
        "kb_lateral_lunge", "Desplante lateral con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "squat", True, "intermedio",
        ["aductores", "abductores", "gluteos", "cuadriceps"],
        ["Paso lateral amplio manteniendo pierna contraria extendida y ambos pies apoyados."],
        ["Despegar talón del pie flexionado"],
        ["kb_lunge"], ["desplante lateral"],
        kb_pages=[80], kb_img_pages=[80],
    ),
    ex(
        "kb_pistol_squat", "Pistol squat", ["efecto_kettlebell"],
        ["kettlebell", "peso_corporal"], "grind", "squat", True, "avanzado",
        ["cuadriceps", "gluteos", "core", "movilidad_tobillo"],
        ["Sentadilla a una pierna; usar apoyo en marco de puerta en progresión básica; añadir KB como contrapeso en avanzado."],
        ["Perder equilibrio o despegar talón"],
        ["single_leg_squat"], ["pistol", "pistol squat"],
        kb_pages=[81, 82], kb_img_pages=[81, 82],
    ),
    ex(
        "kb_jump_squat", "Squat con salto con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "squat", False, "avanzado",
        ["cuadriceps", "gluteos", "gemelos", "potencia"],
        ["Sujetar kettlebell pegada delante del pecho o espalda (si no golpea); aterrizar suavemente flexionando rodillas."],
        ["Aterrizar con piernas rígidas", "Dejar que la kettlebell golpee el cuerpo"],
        ["air_squat"], ["squat con salto"],
        kb_pages=[83, 84], kb_img_pages=[83],
    ),

    # ==================== EFECTO KETTLEBELL: SWING ====================
    ex(
        "kb_swing", "Swing a dos manos (hard-style)", ["efecto_kettlebell", "barra_libre"],
        ["kettlebell"], "balistico", "hinge", False, "basico",
        ["gluteos", "isquiotibiales", "core", "espalda", "hombros", "agarre"],
        [
            "Inicio con kettlebell algo adelantada; bisagra de cadera, no sentadilla.",
            "Pies apoyados, peso en talones, punteras <30°; brazos actúan como cuerdas.",
            "Extensión explosiva de cadera proyecta la kettlebell hasta altura del pecho.",
            "Inspirar al bajar y espirar fuerte en la subida; no bajar la guardia en la última repetición.",
        ],
        ["Hacer sentadilla en lugar de bisagra de cadera", "Hiperextender espalda lumbar arriba", "Apertura incompleta de cadera", "Bajar la guardia en la última repetición"],
        ["kb_one_arm_swing", "kb_power_swing", "kb_double_swing", "kb_american_swing"], ["swing", "kettlebell swing"],
        kb_pages=[85, 86, 87, 88, 89, 90, 91, 92, 93, 94], kb_img_pages=[87, 88, 91, 92, 93],
    ),
    ex(
        "kb_power_swing", "Power swing", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "hinge", False, "intermedio",
        ["gluteos", "isquiotibiales", "core", "agarre"],
        ["Igual que el swing hard-style pero frenando y devolviendo activamente la kettlebell hacia abajo con máxima tensión."],
        ["No apretar el agarre al final de la subida"],
        ["kb_swing"], ["power swing"],
        kb_pages=[95, 96, 97], kb_img_pages=[96, 97],
    ),
    ex(
        "kb_one_arm_swing", "Swing a una mano", ["efecto_kettlebell", "barra_libre"],
        ["kettlebell"], "balistico", "hinge", True, "intermedio",
        ["gluteos", "isquiotibiales", "core", "oblicuos", "agarre"],
        ["Evitar rotación del torso (anti-rotación); empezar siempre con el lado débil para igualar repeticiones."],
        ["Rotar excesivamente el torso", "Demasiado swing descendente bajando la espalda"],
        ["kb_swing", "kb_double_swing"], ["swing una mano", "swing 1 mano"],
        kb_pages=[98, 99, 100, 101], kb_img_pages=[99, 100, 101],
    ),
    ex(
        "kb_double_swing", "Swing doble", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "hinge", False, "avanzado",
        ["gluteos", "isquiotibiales", "core", "agarre"],
        ["Dos kettlebells; base de pies más amplia para dejar paso a los antebrazos."],
        ["Perder extensión de cadera o estabilidad lumbar"],
        ["kb_swing"], ["swing doble"],
        kb_pages=[102, 103], kb_img_pages=[102],
    ),
    ex(
        "kb_american_swing", "Swing americano", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "hinge", False, "avanzado",
        ["gluteos", "isquiotibiales", "hombros", "core"],
        ["Solo si se tiene buena movilidad torácica/hombro sin despegar lumbares; llevar KB sobre la cabeza."],
        ["No extender completamente los brazos arriba", "Hiperextender lumbares por falta de movilidad de hombro"],
        ["kb_swing"], ["swing americano"],
        kb_pages=[104, 105, 106, 107, 108], kb_img_pages=[104, 106, 107, 108],
    ),

    # ==================== EFECTO KETTLEBELL: CLEAN ====================
    ex(
        "kb_clean", "Clean con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "pull", True, "intermedio",
        ["gluteos", "isquiotibiales", "espalda", "biceps", "core", "agarre"],
        [
            "Swing inicial pegado al cuerpo; 'domar el arco' llevando el codo pegado a las costillas.",
            "Introducir la mano en el asa antes del impacto para aterrizar suave en posición de rack (muñeca recta).",
        ],
        ["Separar mucho el codo del cuerpo", "Dejar que la KB golpee fuerte el antebrazo", "Abrir arco lateralmente"],
        ["kb_double_clean", "kb_dead_clean", "kb_bottom_up_clean", "barbell_clean"], ["clean"],
        kb_pages=[109, 110, 111, 112, 113, 114], kb_img_pages=[110, 111, 112, 113, 114],
    ),
    ex(
        "kb_double_clean", "Clean doble", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "pull", False, "avanzado",
        ["gluteos", "isquiotibiales", "core", "espalda", "agarre"],
        ["Dos kettlebells simultáneas a posición de rack doble; mujeres pueden usar rack algo más abierto."],
        ["Separar codos o perder tensión abdominal"],
        ["kb_clean"], ["clean doble"],
        kb_pages=[115, 116], kb_img_pages=[115, 116],
    ),
    ex(
        "kb_dead_clean", "Dead clean", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "pull", True, "avanzado",
        ["gluteos", "isquiotibiales", "potencia", "core"],
        ["Parte del suelo sin balanceo previo; requiere máxima aceleración de cadera."],
        ["Tirar solo con el brazo"],
        ["kb_clean"], ["dead clean"],
        kb_pages=[117, 118, 119], kb_img_pages=[117, 118, 119],
    ),
    ex(
        "kb_alternating_clean", "Clean alternado", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "pull", False, "avanzado",
        ["gluteos", "isquiotibiales", "core", "coordinacion"],
        ["Dos kettlebells en fases contrarias: una sube a rack mientras la otra desciende."],
        ["Perder coordinación o tensión del core"],
        ["kb_double_clean"], ["clean alternado"],
        kb_pages=[120], kb_img_pages=[120],
    ),
    ex(
        "kb_bottom_up_clean", "Clean bottom-up", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "pull", True, "avanzado",
        ["agarre", "antebrazo", "core", "hombro"],
        ["Terminar con la base de la kettlebell mirando hacia arriba; apretar agarre al máximo."],
        ["Doblar muñeca"],
        ["kb_clean", "kb_bottom_up_press"], ["clean bottom up"],
        kb_pages=[121, 122], kb_img_pages=[121],
    ),

    # ==================== EFECTO KETTLEBELL: PRESS ====================
    ex(
        "kb_press", "Press de hombro con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "push_vertical", True, "intermedio",
        ["deltoides", "triceps", "core", "gluteos"],
        [
            "Desde posición de rack, tensar glúteos y abdomen, rodillas bloqueadas.",
            "Empujar vertical hasta bloquear codo con bíceps cerca de la oreja y muñeca alineada.",
        ],
        ["Separar demasiado el brazo de la oreja", "Doblar la muñeca hacia atrás", "Inclinar o arquear en exceso la espalda"],
        ["kb_double_press", "kb_push_press", "kb_bottom_up_press", "barbell_overhead_press"], ["press"],
        kb_pages=[123, 124, 125, 126, 127], kb_img_pages=[124, 125, 126, 127],
    ),
    ex(
        "kb_double_press", "Press doble con kettlebells", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "push_vertical", False, "avanzado",
        ["deltoides", "triceps", "core"],
        ["Desde rack doble, subir ambas kettlebells a la misma velocidad."],
        ["Desincronizar lados o arquear espalda baja"],
        ["kb_press"], ["press doble"],
        kb_pages=[128], kb_img_pages=[128],
    ),
    ex(
        "kb_alternating_press", "Press alternado con kettlebells", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "push_vertical", False, "avanzado",
        ["deltoides", "triceps", "core", "coordinacion"],
        ["Dos variantes: una sube mientras la otra espera en rack, o fases opuestas simultáneas."],
        ["Perder tensión lumbar"],
        ["kb_double_press"], ["press alternado"],
        kb_pages=[129], kb_img_pages=[129],
    ),
    ex(
        "kb_push_press", "Push press con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "push_vertical", True, "intermedio",
        ["deltoides", "triceps", "cuadriceps", "gluteos"],
        ["Ligera flexión y extensión explosiva de cadera/rodillas; permite 20-30% más peso que el press estricto."],
        ["No usar la cadera y hacer un press lento"],
        ["kb_press", "kb_push_jerk", "barbell_push_press"], ["push press"],
        kb_pages=[130, 131, 132], kb_img_pages=[130, 131, 132],
    ),
    ex(
        "kb_push_jerk", "Push jerk con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "push_vertical", True, "avanzado",
        ["deltoides", "triceps", "cuadriceps", "gluteos", "potencia"],
        ["Doble flexión de cadera: impulso inicial -> segunda flexión rápida para meterse bajo la KB bloqueada."],
        ["No bloquear el codo al recibir abajo"],
        ["kb_push_press"], ["push jerk"],
        kb_pages=[133, 134, 135], kb_img_pages=[133, 134, 135],
    ),
    ex(
        "kb_bottom_up_press", "Press bottom-up", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "push_vertical", True, "avanzado",
        ["deltoides", "agarre", "antebrazo", "manguito_rotador", "core"],
        ["Empujar con la bola invertida hacia arriba; máxima tensión en agarre y estabilizadores de hombro."],
        ["Relajar el agarre"],
        ["kb_press"], ["press bottom up"],
        kb_pages=[136], kb_img_pages=[136],
    ),
    ex(
        "kb_floor_press", "Press en el suelo con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "push_horizontal", True, "basico",
        ["pectoral", "triceps", "deltoides_anterior"],
        ["Coger y soltar KB rodando de costado para proteger el hombro; retracción escapular y codo cerca del cuerpo."],
        ["Forzar el hombro al coger o soltar la kettlebell"],
        ["kb_double_floor_press", "barbell_bench_press"], ["press en el suelo", "floor press"],
        kb_pages=[137, 138, 139], kb_img_pages=[137, 138, 139],
    ),
    ex(
        "kb_double_floor_press", "Press en el suelo doble", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "push_horizontal", False, "intermedio",
        ["pectoral", "triceps", "deltoides_anterior"],
        ["Dos kettlebells subiendo y bajando simultáneamente hasta tocar ligeramente codos en el suelo."],
        ["Forzar hombro en la entrada/salida"],
        ["kb_floor_press"], ["press en el suelo doble"],
        kb_pages=[140, 141], kb_img_pages=[140, 141],
    ),

    # ==================== EFECTO KETTLEBELL: SNATCH ====================
    ex(
        "kb_high_pull", "High-pull con kettlebell", ["efecto_kettlebell", "barra_libre"],
        ["kettlebell"], "balistico", "pull", True, "intermedio",
        ["gluteos", "isquiotibiales", "trapecio", "deltoides", "espalda"],
        ["Paso previo al snatch; trayectoria más vertical cerca del cuerpo impulsada por cadera."],
        ["Separar la KB del cuerpo"],
        ["kb_snatch"], ["high pull", "high-pull"],
        kb_pages=[142, 143, 144], kb_img_pages=[143, 144],
    ),
    ex(
        "kb_snatch", "Snatch con kettlebell", ["efecto_kettlebell", "barra_libre"],
        ["kettlebell"], "balistico", "full_body", True, "avanzado",
        ["gluteos", "isquiotibiales", "hombros", "trapecio", "espalda", "core", "agarre"],
        [
            "Impulso vertical de cadera llevando la KB en un solo movimiento fluido hasta sobre la cabeza.",
            "Introducir mano a través del asa antes del bloqueo para evitar golpes en el antebrazo.",
            "Usar descenso tipo Girevoy en series largas para cuidar las manos.",
        ],
        ["Convertir la parte final en press", "Golpear el antebrazo en la transición", "Alejar la KB del cuerpo"],
        ["kb_high_pull", "kb_double_snatch", "kb_dead_snatch"], ["snatch"],
        kb_pages=[145, 146, 147, 148, 149, 150], kb_img_pages=[146, 148, 149, 150],
    ),
    ex(
        "kb_double_snatch", "Snatch doble", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "full_body", False, "avanzado",
        ["gluteos", "isquiotibiales", "hombros", "core", "espalda"],
        ["Dos kettlebells simultáneamente desde swing hasta bloqueo superior."],
        ["Falta de estabilidad lumbar o de hombro"],
        ["kb_snatch"], ["snatch doble"],
        kb_pages=[151], kb_img_pages=[151],
    ),
    ex(
        "kb_dead_snatch", "Dead snatch", ["efecto_kettlebell"],
        ["kettlebell"], "balistico", "full_body", True, "avanzado",
        ["gluteos", "isquiotibiales", "hombros", "potencia"],
        ["Desde el suelo sin swing previo hasta posición superior bloqueada en un tirón explosivo."],
        ["Hacer un press final por falta de aceleración"],
        ["kb_snatch"], ["dead snatch"],
        kb_pages=[152, 153], kb_img_pages=[152, 153],
    ),

    # ==================== EFECTO KETTLEBELL: ROW ====================
    ex(
        "kb_row", "Row (remo) con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "pull", True, "basico",
        ["dorsal", "espalda_alta", "biceps", "core"],
        ["Torso inclinado casi paralelo, espalda neutra, tirar con codo pegado al costado retrayendo escápula."],
        ["Encorvar la espalda o rotar el torso"],
        ["kb_double_row", "barbell_row"], ["row", "remo kb"],
        kb_pages=[154, 155], kb_img_pages=[155],
    ),
    ex(
        "kb_double_row", "Row doble (bent-over row)", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "pull", False, "intermedio",
        ["dorsal", "espalda_alta", "erectores_espinales", "core"],
        ["Dos kettlebells; mantener hombros atrás juntando omóplatos."],
        ["Dejar caer los hombros al frente"],
        ["kb_row"], ["row doble", "bent over row"],
        kb_pages=[156, 157], kb_img_pages=[156, 157],
    ),
    ex(
        "kb_renegade_row", "Renegade row", ["efecto_kettlebell", "barra_libre"],
        ["kettlebell"], "grind", "pull", True, "avanzado",
        ["core", "dorsal", "hombros", "pectoral", "estabilizadores"],
        ["Posición de plancha con pies separados; remar sin rotar la cadera. Con 1 KB, apoyar la mano libre en superficie elevada."],
        ["Rotar excesivamente la cadera", "Usar KB de base inestable"],
        ["kb_renegade_row_push_up", "kb_row"], ["renegade row"],
        kb_pages=[158, 159], kb_img_pages=[158, 159],
    ),

    # ==================== EFECTO KETTLEBELL: TGU & WINDMILL ====================
    ex(
        "kb_half_tgu", "Medio levantamiento turco", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "full_body", True, "basico",
        ["core", "hombros", "estabilizadores", "gluteos"],
        ["Primera parte del TGU hasta apoyar mano y sentarse completamente erguido manteniendo vista en la KB."],
        ["Doblar el codo del brazo cargado", "Apartar la vista de la KB"],
        ["kb_turkish_get_up"], ["medio levantamiento turco"],
        kb_pages=[160, 161, 162], kb_img_pages=[161, 162],
    ),
    ex(
        "kb_turkish_get_up", "Levantamiento turco (Turkish Get-Up)", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "full_body", True, "intermedio",
        ["core", "hombros", "gluteos", "piernas", "estabilizadores"],
        [
            "Secuencia lenta y controlada desde tumbado boca arriba hasta bipedestación y regreso inverso.",
            "Muñeca recta, brazo completamente extendido durante todo el movimiento; mirar la KB.",
            "Bajar hombro del brazo libre (empaquetado) y entrar/salir en posición fetal con ambas manos.",
        ],
        ["Doblar el brazo cargado", "Levantar el hombro libre hacia la oreja", "Hacerlo demasiado rápido"],
        ["kb_half_tgu"], ["levantamiento turco", "tgu", "turkish get-up"],
        kb_pages=[163, 164, 165, 166, 167], kb_img_pages=[163, 164, 165, 166],
    ),
    ex(
        "kb_low_windmill", "Windmill bajo", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "core", True, "basico",
        ["oblicuos", "isquiotibiales", "core", "movilidad_cadera"],
        ["Pies rotados ~45° hacia afuera del lado cargado; desplazar cadera lateralmente manteniendo espalda recta."],
        ["Flexionar lateralmente la columna en vez de bisagra de cadera"],
        ["kb_high_windmill", "kb_double_windmill"], ["windmill bajo"],
        kb_pages=[168, 169], kb_img_pages=[168, 169],
    ),
    ex(
        "kb_high_windmill", "Windmill alto (molino de viento)", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "core", True, "intermedio",
        ["oblicuos", "hombros", "core", "isquiotibiales", "movilidad_cadera"],
        ["KB arriba bloqueada, mirar la KB; desplazar cadera hacia el lado cargado tocando el suelo con mano libre."],
        ["Perder bloqueo del brazo superior", "Apartar la mirada de la KB"],
        ["kb_low_windmill", "kb_double_windmill"], ["windmill", "windmill alto", "molino de viento"],
        kb_pages=[170, 171], kb_img_pages=[170],
    ),
    ex(
        "kb_double_windmill", "Windmill doble", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "core", True, "avanzado",
        ["oblicuos", "hombros", "core", "isquiotibiales"],
        ["Combina windmill bajo y alto simultáneamente con una KB en cada mano."],
        ["Doblar el codo superior"],
        ["kb_high_windmill"], ["windmill doble"],
        kb_pages=[172], kb_img_pages=[172],
    ),

    # ==================== EFECTO KETTLEBELL: OTROS ====================
    ex(
        "kb_russian_twist", "Russian twist con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "core", "core", False, "basico",
        ["oblicuos", "abdomen", "core"],
        ["Rotación en región torácica limitando movimiento lumbar; pies elevados en versión difícil."],
        ["Girar solo brazos sin rotar torso"],
        [], ["russian twist", "giro ruso"],
        kb_pages=[174], kb_img_pages=[174],
    ),
    ex(
        "kb_around_the_world", "Around the world", ["efecto_kettlebell"],
        ["kettlebell"], "core", "core", False, "basico",
        ["core", "hombros", "agarre", "coordinacion"],
        ["Pasar la KB alrededor de la cintura cambiando de mano delante y detrás; mismo número de giros en ambos sentidos."],
        ["Balancear excesivamente la cadera"],
        ["kb_atw_figure_eight"], ["around the world", "alrededor del mundo"],
        kb_pages=[175, 176], kb_img_pages=[175],
    ),
    ex(
        "kb_figure_eight", "El Ocho", ["efecto_kettlebell"],
        ["kettlebell"], "core", "hinge", False, "basico",
        ["piernas", "core", "agarre", "coordinacion"],
        ["Pasar la KB dibujando un ocho entre las piernas en posición de media sentadilla."],
        ["Encorvar la espalda"],
        ["kb_atw_figure_eight"], ["el ocho", "ocho"],
        kb_pages=[177], kb_img_pages=[177],
    ),
    ex(
        "kb_halo", "Halo con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "core", "core", False, "basico",
        ["hombros", "movilidad_toracica", "core"],
        ["Usar KB ligera; rodear la cabeza pegando la KB con glúteos y abdomen tensos; ambos sentidos."],
        ["Arquear la espalda baja al pasar por detrás"],
        [], ["halo"],
        kb_pages=[178, 179], kb_img_pages=[178],
    ),
    ex(
        "kb_farmers_walk", "Paseo del granjero", ["efecto_kettlebell", "barra_libre"],
        ["kettlebell"], "grind", "carry", False, "basico",
        ["agarre", "trapecio", "core", "hombros"],
        ["Caminar erguido con hombros atrás y abajo sujetando cargas pesadas."],
        ["Encorvar hombros o inclinar torso"],
        [], ["paseo del granjero", "farmers walk"],
        kb_pages=[180], kb_img_pages=[180],
    ),
    ex(
        "kb_bottom_up_push_up", "Flexión bottom-up sobre kettlebells", ["efecto_kettlebell"],
        ["kettlebell"], "grind", "push_horizontal", False, "avanzado",
        ["pectoral", "triceps", "hombros", "core", "agarre"],
        ["Solo si las KB tienen base ancha y estable; si no, apoyar manos sobre el cuerpo tumbado de lado o usar rodillas."],
        ["Usar KB inestables que puedan girar y lesionar la muñeca"],
        ["push_up"], ["flexion bottom-up", "flexiones bottom up"],
        kb_pages=[181, 182], kb_img_pages=[181, 182],
    ),

    # ==================== EFECTO KETTLEBELL: COMBINACIONES ====================
    ex(
        "kb_squat_press", "Squat & Press", ["efecto_kettlebell"],
        ["kettlebell"], "combinacion", "full_body", True, "intermedio",
        ["cuadriceps", "gluteos", "deltoides", "triceps", "core"],
        ["Secuencia con pequeña pausa entre sentadilla y press (a diferencia del thruster que es fluido)."],
        ["Perder tensión lumbar al hacer press"],
        ["kb_thruster"], ["squat&press"],
        kb_pages=[184], kb_img_pages=[184],
    ),
    ex(
        "kb_thruster", "Thruster con kettlebell", ["efecto_kettlebell", "barra_libre"],
        ["kettlebell"], "combinacion", "full_body", True, "intermedio",
        ["cuadriceps", "gluteos", "deltoides", "triceps", "core"],
        ["Fusión continua y explosiva de squat en rack y push press aprovechando el impulso de la subida."],
        ["Detenerse arriba de la sentadilla perdiendo inercia"],
        ["kb_squat_press"], ["thruster", "thrusters"],
        kb_pages=[185, 186], kb_img_pages=[185, 186],
    ),
    ex(
        "kb_clean_press", "Clean & Press con kettlebell", ["efecto_kettlebell", "barra_libre"],
        ["kettlebell"], "combinacion", "full_body", True, "intermedio",
        ["gluteos", "isquiotibiales", "espalda", "deltoides", "triceps", "core"],
        ["Secuenciar un clean limpio a rack seguido de un press estricto."],
        ["Usar el impulso de las piernas cuando toca press estricto"],
        ["kb_clean_push_press", "kb_clean_press_squat"], ["clean&press", "clean & press"],
        kb_pages=[187, 188], kb_img_pages=[187],
    ),
    ex(
        "kb_clean_push_press", "Clean & Push Press", ["efecto_kettlebell"],
        ["kettlebell"], "combinacion", "full_body", True, "intermedio",
        ["gluteos", "isquiotibiales", "espalda", "deltoides", "triceps", "cuadriceps"],
        ["Combinación balística de clean seguida de push press con impulso de cadera."],
        ["Separar el codo en el clean o inclinar torso en push press"],
        ["kb_clean_press"], ["clean&push press"],
        kb_pages=[188], kb_img_pages=[187],
    ),
    ex(
        "kb_clean_press_squat", "Clean & Press & Squat", ["efecto_kettlebell"],
        ["kettlebell"], "combinacion", "full_body", True, "avanzado",
        ["cuerpo_completo"],
        ["Secuencia de clean + squat (o press) + press/squat según la variante de la sesión (ver Semana 10 escalera)."],
        ["Perder postura de rack"],
        ["kb_clean_press"], ["clean&press&squat"],
        kb_pages=[189], kb_img_pages=[189],
    ),
    ex(
        "kb_burpee_clean_press", "Burpee & Clean & Press", ["efecto_kettlebell"],
        ["kettlebell"], "combinacion", "full_body", True, "avanzado",
        ["cuerpo_completo", "cardio"],
        ["Burpee completo seguido de clean y press por cada lado; asegurar colocación de pies al saltar hacia adelante."],
        ["Salir descolocado al iniciar el clean tras el burpee"],
        ["burpee", "kb_clean_press"], ["burpee&clean&press", "burpees&clean&press"],
        kb_pages=[190, 191, 192], kb_img_pages=[190, 191, 192],
    ),
    ex(
        "kb_lunge_figure_eight", "Desplante en ocho", ["efecto_kettlebell"],
        ["kettlebell"], "combinacion", "squat", True, "intermedio",
        ["cuadriceps", "gluteos", "core", "coordinacion"],
        ["Combinar desplante estático o caminando pasando la KB por debajo de la pierna adelantada."],
        ["Encorvar la espalda al pasar la KB"],
        ["kb_lunge", "kb_figure_eight"], ["desplante en ocho"],
        kb_pages=[193, 194, 195], kb_img_pages=[193, 194, 195],
    ),
    ex(
        "kb_atw_figure_eight", "Around the world & Ocho", ["efecto_kettlebell"],
        ["kettlebell"], "combinacion", "core", False, "basico",
        ["core", "piernas", "hombros", "coordinacion"],
        ["Alternar giros alrededor del cuerpo y pases en ocho entre piernas."],
        ["Perder control lumbar"],
        ["kb_around_the_world", "kb_figure_eight"], ["around the world & ocho", "aroundthe world&ocho"],
        kb_pages=[196, 197], kb_img_pages=[196, 197],
    ),
    ex(
        "kb_renegade_row_push_up", "Renegade row con flexión", ["efecto_kettlebell"],
        ["kettlebell"], "combinacion", "full_body", True, "avanzado",
        ["core", "pectoral", "dorsal", "triceps", "hombros"],
        ["Realizar una flexión profunda entre cada repetición de renegade row."],
        ["Rotar la cadera durante el remo o hundir lumbares"],
        ["kb_renegade_row"], ["renegade row con flexión"],
        kb_pages=[198], kb_img_pages=[198],
    ),

    # ==================== EFECTO KETTLEBELL: MALABARES Y AISLAMIENTO ====================
    ex(
        "kb_release_swing", "Swing con liberación", ["efecto_kettlebell"],
        ["kettlebell"], "malabar", "hinge", False, "avanzado",
        ["gluteos", "isquiotibiales", "coordinacion", "agarre"],
        ["Soltar momentáneamente la KB arriba del swing para validar propulsión de cadera y volver a agarrarla."],
        ["Practicar sobre superficies frágiles o con gente cerca"],
        ["kb_swing"], ["swing con liberación"],
        kb_pages=[252], kb_img_pages=[252],
    ),
    ex(
        "kb_hand_switch_swing", "Swing con cambio de mano", ["efecto_kettlebell"],
        ["kettlebell"], "malabar", "hinge", True, "avanzado",
        ["gluteos", "isquiotibiales", "coordinacion", "agarre"],
        ["Swing a una mano soltando arriba y atrapando con la mano contraria."],
        ["Cambiar demasiado pronto en la bajada"],
        ["kb_one_arm_swing"], ["swing con cambio de mano"],
        kb_pages=[253], kb_img_pages=[253],
    ),
    ex(
        "kb_two_hand_catch_swing", "Swing con parada a dos manos", ["efecto_kettlebell"],
        ["kettlebell"], "malabar", "hinge", False, "avanzado",
        ["gluteos", "isquiotibiales", "agarre", "core"],
        ["Atrapar la bola con ambas manos al soltar en el punto alto del swing."],
        ["No controlar la inercia antes del descenso"],
        ["kb_release_swing"], ["swing con parada a dos manos"],
        kb_pages=[254], kb_img_pages=[254],
    ),
    ex(
        "kb_wall_ball", "Wall ball con kettlebell", ["efecto_kettlebell"],
        ["kettlebell"], "malabar", "full_body", False, "avanzado",
        ["cuadriceps", "gluteos", "hombros", "potencia"],
        ["Lanzar ligeramente hacia adelante (nunca vertical sobre la cabeza) y amortiguar al atrapar."],
        ["Lanzar directamente vertical sobre la cabeza"],
        [], ["wall ball"],
        kb_pages=[255, 256], kb_img_pages=[255, 256],
    ),
    ex(
        "kb_hot_potato", "Patata caliente", ["efecto_kettlebell"],
        ["kettlebell"], "malabar", "core", False, "avanzado",
        ["core", "brazos", "agarre", "coordinacion"],
        ["Lanzar KB de lado a lado con antebrazos verticales y máxima concentración."],
        ["Perder la concentración"],
        [], ["patata caliente"],
        kb_pages=[257, 258], kb_img_pages=[257],
    ),
    ex(
        "kb_release_clean", "Clean con liberación", ["efecto_kettlebell"],
        ["kettlebell"], "malabar", "pull", True, "avanzado",
        ["gluteos", "core", "agarre", "coordinacion"],
        ["Soltar la KB al final del clean y recoger con mano abierta a altura de hombro."],
        ["Tirar lejos del cuerpo"],
        ["kb_clean"], ["clean con liberación"],
        kb_pages=[259, 260], kb_img_pages=[259, 260],
    ),
    ex(
        "kb_swing_flip", "Swing flip (giro 360°)", ["efecto_kettlebell"],
        ["kettlebell"], "malabar", "hinge", True, "avanzado",
        ["gluteos", "antebrazo", "coordinacion", "agarre"],
        ["Golpe de muñeca en el ápice del swing para girar la KB 360° en el aire antes de atrapar."],
        ["Realizar sin haber dominado el swing con liberación"],
        ["kb_release_swing"], ["swing flip"],
        kb_pages=[261, 262], kb_img_pages=[261],
    ),
    ex(
        "kb_release_snatch", "Snatch con liberación", ["efecto_kettlebell"],
        ["kettlebell"], "malabar", "full_body", True, "avanzado",
        ["gluteos", "hombros", "coordinacion", "agarre"],
        ["Recoger la KB por encima de la cabeza con la palma tras soltar al final del snatch."],
        ["No amortiguar ni reorientar el asa en la bajada"],
        ["kb_snatch"], ["snatch con liberación"],
        kb_pages=[263, 264], kb_img_pages=[263, 264],
    ),
    ex(
        "kb_towel_bicep_curl", "Curl de bíceps con kettlebell y toalla", ["efecto_kettlebell"],
        ["kettlebell", "toalla"], "aislamiento", "isolation", False, "basico",
        ["biceps", "agarre"],
        ["Pasar una toalla por el asa de la KB para trabajar bíceps y agarre."],
        ["Balancear el torso"],
        ["barbell_bicep_curl"], ["curl de bíceps kb"],
        kb_pages=[273], kb_img_pages=[273],
    ),
    ex(
        "kb_towel_tricep_extension", "Extensión de tríceps con kettlebell y toalla", ["efecto_kettlebell"],
        ["kettlebell", "toalla"], "aislamiento", "isolation", False, "basico",
        ["triceps"],
        ["Sujetar toalla pasada por el asa tras la cabeza y extender codos de forma controlada."],
        ["Abrir excesivamente los codos"],
        ["dumbbell_overhead_tricep_ext"], ["extensión de tríceps kb"],
        kb_pages=[273], kb_img_pages=[273],
    ),

    # ==================== CALISTENIA, CORE, HIIT Y AUXILIARES ====================
    ex(
        "pull_up", "Dominadas agarre prono (pull-ups)", ["barra_libre", "efecto_kettlebell"],
        ["barra_dominadas"], "calistenia", "pull", False, "intermedio",
        ["dorsal", "espalda_alta", "biceps", "core"],
        ["Agarre prono (palmas al frente), brazos estirados abajo, sin kipping; barbilla supera la barra."],
        ["Usar impulso de piernas (kipping)", "No bajar hasta extensión completa"],
        ["chin_up", "towel_pull_up"], ["dominada", "dominadas", "pull-ups"],
        bl_pages=[106], kb_pages=[278],
    ),
    ex(
        "chin_up", "Dominadas agarre supino (chin-ups)", ["barra_libre"],
        ["barra_dominadas"], "calistenia", "pull", False, "basico",
        ["dorsal", "biceps", "espalda_alta"],
        ["Agarre supino (palmas hacia ti); añadir lastre si superas 10-12 repeticiones."],
        ["No completar rango de movimiento"],
        ["pull_up"], ["chin-ups", "dominada supina"],
        bl_pages=[106, 111],
    ),
    ex(
        "inverted_row", "Dominada horizontal / remo invertido", ["barra_libre"],
        ["barra", "rack"], "calistenia", "pull", False, "basico",
        ["espalda_alta", "dorsal", "biceps", "core"],
        ["Barra en rack a nivel de cadera; tirar del pecho hacia la barra manteniendo cuerpo alineado."],
        ["Dejar caer la cadera"],
        ["barbell_row"], ["remo invertido", "dominada horizontal"],
        bl_pages=[244],
    ),
    ex(
        "dip", "Fondos en paralelas (dips)", ["barra_libre"],
        ["paralelas"], "calistenia", "push_horizontal", False, "intermedio",
        ["triceps", "pectoral", "deltoides_anterior"],
        ["Tronco recto enfatiza tríceps; inclinado al frente enfatiza pectoral. Añadir lastre si superas 10-12 reps."],
        ["Bajar demasiado rápido sin control de hombro"],
        ["push_up"], ["fondos", "fondos en paralelas", "dips"],
        bl_pages=[106, 239],
    ),
    ex(
        "push_up", "Flexiones (lagartijas)", ["barra_libre", "efecto_kettlebell"],
        ["peso_corporal"], "calistenia", "push_horizontal", False, "basico",
        ["pectoral", "triceps", "deltoides_anterior", "core"],
        ["Cuerpo alineado como plancha, pecho cerca del suelo, codos a ~45°."],
        ["Hundir la cadera", "Abrir codos a 90°"],
        ["clap_push_up", "kb_bottom_up_push_up"], ["flexiones", "lagartijas", "flexión"],
        bl_pages=[106],
    ),
    ex(
        "clap_push_up", "Flexiones con palmada", ["barra_libre", "efecto_kettlebell"],
        ["peso_corporal"], "calistenia", "push_horizontal", False, "avanzado",
        ["pectoral", "triceps", "potencia", "core"],
        ["Empuje explosivo despegando manos para dar palmada; en básico usar rodillas o pared."],
        ["Aterrizar con brazos bloqueados o cadera caída"],
        ["push_up"], ["flexiones con palmada", "flexión con palmada"],
        bl_pages=[216, 217], kb_pages=[229, 230],
    ),
    ex(
        "burpee", "Burpees", ["barra_libre", "efecto_kettlebell"],
        ["peso_corporal"], "cardio", "full_body", False, "intermedio",
        ["cuerpo_completo", "cardio"],
        ["Agacharse, salto atrás a plancha, flexión, recoger pies y salto vertical explosivo."],
        ["Perder tensión lumbar en la plancha"],
        ["kb_burpee_clean_press"], ["burpee", "burpees"],
        bl_pages=[106, 200], kb_pages=[236, 239],
    ),
    ex(
        "plank", "Plancha abdominal", ["barra_libre"],
        ["peso_corporal"], "core", "core", False, "basico",
        ["abdomen", "core", "gluteos"],
        ["Cuerpo recto de cabeza a talones, abdomen y glúteos contraídos."],
        ["Arquear zona lumbar o elevar glúteos"],
        ["side_plank"], ["plancha", "plancha abdominal"],
        bl_pages=[106, 195],
    ),
    ex(
        "side_plank", "Plancha lateral", ["barra_libre"],
        ["peso_corporal"], "core", "core", True, "basico",
        ["oblicuos", "core", "estabilizadores_cadera"],
        ["Alinear cuerpo de costado apoyado en antebrazo; mantener cadera elevada por ambos lados."],
        ["Dejar caer la cadera hacia el suelo"],
        ["plank"], ["plancha lateral"],
        bl_pages=[196],
    ),
    ex(
        "hanging_leg_raise", "Elevaciones de piernas (colgado / hasta barra)", ["barra_libre"],
        ["barra_dominadas"], "core", "core", False, "intermedio",
        ["abdomen", "flexores_cadera", "agarre"],
        ["Colgado de barra, elevar piernas rectas hacia el frente/barra sin balancearse."],
        ["Usar impulso de balanceo"],
        ["knees_to_chest"], ["elevaciones de piernas", "levantamiento de piernas", "levantamientos de piernas"],
        bl_pages=[106, 216, 228],
    ),
    ex(
        "knees_to_chest", "Rodillas al pecho (colgado)", ["barra_libre"],
        ["barra_dominadas"], "core", "core", False, "basico",
        ["abdomen", "flexores_cadera", "agarre"],
        ["Colgado de la barra, llevar rodillas hacia el pecho controlando el descenso."],
        ["Balancear el cuerpo"],
        ["hanging_leg_raise"], ["rodillas a pecho"],
        bl_pages=[219],
    ),
    ex(
        "mountain_climber", "Escaladores", ["barra_libre"],
        ["peso_corporal"], "cardio", "core", False, "basico",
        ["core", "flexores_cadera", "cardio", "hombros"],
        ["Posición de plancha alta alternando rodillas al pecho rápidamente."],
        ["Elevar demasiado la cadera"],
        [], ["escaladores"],
        bl_pages=[200],
    ),
    ex(
        "jump_rope", "Saltos de cuerda", ["barra_libre", "efecto_kettlebell"],
        ["cuerda"], "cardio", "full_body", False, "basico",
        ["gemelos", "cardio", "coordinacion"],
        ["Alternativa sin cuerda: elevaciones de rodilla o correr en el sitio."],
        ["Saltar demasiado alto"],
        [], ["salto de cuerda", "saltos de cuerda", "comba"],
        bl_pages=[200], kb_pages=[207],
    ),
    ex(
        "air_squat", "Sentadilla sin peso", ["barra_libre", "efecto_kettlebell"],
        ["peso_corporal"], "calistenia", "squat", False, "basico",
        ["cuadriceps", "gluteos"],
        ["Pies a anchura de hombros, peso en talones, bajar al menos hasta paralelo."],
        ["Despegar talones o colapsar rodillas"],
        ["barbell_squat", "kb_squat"], ["sentadilla sin peso", "squat sin peso"],
        bl_pages=[200], kb_pages=[207],
    ),
    ex(
        "bodyweight_lunge", "Desplante / zancada sin peso", ["barra_libre"],
        ["peso_corporal"], "calistenia", "squat", True, "basico",
        ["cuadriceps", "gluteos", "isquiotibiales"],
        ["Zancadas alternas manteniendo torso erguido."],
        ["Adelantar rodilla con talón despegado"],
        ["kb_lunge", "barbell_lunge"], ["zancadas", "desplantes sin peso"],
        bl_pages=[218, 227],
    ),
    ex(
        "jump_lunge", "Desplante con salto", ["efecto_kettlebell"],
        ["peso_corporal"], "balistico", "squat", True, "avanzado",
        ["cuadriceps", "gluteos", "gemelos", "potencia"],
        ["Alternar pierna adelantada con salto explosivo; aterrizar suave."],
        ["Golpear la rodilla trasera contra el suelo"],
        ["bodyweight_lunge"], ["desplante con salto"],
        kb_pages=[229],
    ),
    ex(
        "crunches", "Abdominales (en circuito HIIT)", ["barra_libre"],
        ["peso_corporal"], "core", "core", False, "basico",
        ["abdomen"],
        ["Repeticiones controladas sin tirar del cuello."],
        ["Tirar de las cervicales con las manos"],
        ["plank"], ["abdominales"],
        bl_pages=[218],
    ),
    ex(
        "single_leg_squat", "Sentadilla a una pierna (sin peso)", ["barra_libre"],
        ["peso_corporal"], "calistenia", "squat", True, "avanzado",
        ["cuadriceps", "gluteos", "equilibrio", "core"],
        ["Progresión sin peso de pistol squat; usar apoyo si es necesario."],
        ["Colapsar rodilla hacia adentro"],
        ["kb_pistol_squat"], ["sentadilla a una pierna"],
        bl_pages=[216],
    ),
    ex(
        "hip_raise", "Levantamiento de cadera (puente glúteo)", ["efecto_kettlebell"],
        ["peso_corporal"], "core", "hinge", False, "basico",
        ["gluteos", "isquiotibiales", "core"],
        ["Ejercicio de activación en calentamiento: extender cadera contrayendo glúteos."],
        ["Hiperextender lumbares"],
        [], ["levantamientos de cadera"],
        kb_pages=[207],
    ),
    ex(
        "light_cardio", "Cardio ligero (zona aeróbica ~60% FCM)", ["barra_libre"],
        ["peso_corporal", "bici_estatica", "cuerda"], "cardio", "full_body", False, "basico",
        ["cardio"],
        ["Correr suave, saltar cuerda o bici estática al 60% de la frecuencia cardíaca máxima."],
        ["Convertir el cardio ligero en esfuerzo máximo"],
        [], ["cardio ligero"],
        bl_pages=[211, 227, 243],
    ),
    # Ejercicios adicionales sugeridos en Barra Libre Fase IV (zonas retrasadas)
    ex(
        "dumbbell_overhead_tricep_ext", "Extensión de tríceps sobre cabeza con mancuerna", ["barra_libre"],
        ["mancuerna"], "aislamiento", "isolation", False, "basico",
        ["triceps"],
        ["Sugerido para retraso en brazos (Fase IV), 8-12 reps."],
        ["Abrir codos en exceso"],
        ["barbell_skull_crusher"], ["extensiones con mancuerna"],
        bl_pages=[239],
    ),
    ex(
        "barbell_skull_crusher", "Extensión de tríceps tumbado con barra", ["barra_libre"],
        ["barra", "banco"], "aislamiento", "isolation", False, "intermedio",
        ["triceps"],
        ["Sugerido para retraso en brazos (Fase IV), 8-12 reps."],
        ["Usar peso excesivo dañando codos"],
        ["dumbbell_overhead_tricep_ext"], ["extensiones con barra tumbado"],
        bl_pages=[239],
    ),
    ex(
        "close_grip_bench_press", "Press de banca agarre estrecho", ["barra_libre"],
        ["barra", "banco", "rack"], "accesorio", "push_horizontal", False, "intermedio",
        ["triceps", "pectoral"],
        ["Agarre algo más estrecho que anchura de hombros; sugerido para brazos (Fase IV)."],
        ["Abrir demasiado los codos"],
        ["barbell_bench_press"], ["press banca agarre estrecho"],
        bl_pages=[239],
    ),
    ex(
        "towel_pull_up", "Dominadas con toalla", ["barra_libre"],
        ["barra_dominadas", "toalla"], "calistenia", "pull", False, "avanzado",
        ["agarre", "antebrazo", "dorsal", "biceps"],
        ["Colgar una toalla sobre la barra; sugerido para antebrazo (Fase IV)."],
        ["Usar impulso excesivo"],
        ["pull_up"], ["dominadas con toalla"],
        bl_pages=[240],
    ),
    ex(
        "dumbbell_fly", "Aperturas (flyes) con mancuernas", ["barra_libre"],
        ["mancuernas", "banco"], "aislamiento", "isolation", False, "basico",
        ["pectoral"],
        ["Sugerido para retraso en pecho (Fase IV), 8-12 reps."],
        ["Bajar en exceso forzando hombros"],
        ["barbell_bench_press"], ["flyes"],
        bl_pages=[240],
    ),
    ex(
        "dumbbell_lateral_raise", "Elevaciones laterales con mancuernas", ["barra_libre"],
        ["mancuernas"], "aislamiento", "isolation", False, "basico",
        ["deltoides_medio"],
        ["Sugerido para retraso en hombros (Fase IV), 8-12 reps."],
        ["Usar inercia o encoger trapecios"],
        ["face_pull"], ["elevaciones laterales"],
        bl_pages=[240],
    ),
    ex(
        "face_pull", "Face-pull con polea o banda elástica", ["barra_libre"],
        ["polea", "banda_elastica"], "aislamiento", "pull", False, "basico",
        ["deltoides_posterior", "espalda_alta", "manguito_rotador"],
        ["Sugerido para retraso en hombros (Fase IV), 8-12 reps."],
        ["Tirar con lumbares"],
        ["dumbbell_lateral_raise"], ["face-pull"],
        bl_pages=[240],
    ),
    ex(
        "kb_windmill_no_weight", "Windmill sin peso (calentamiento)", ["efecto_kettlebell"],
        ["peso_corporal"], "core", "core", True, "basico",
        ["movilidad_cadera", "core"],
        ["5 repeticiones por lado en Calentamiento 2."],
        ["Flexionar la columna de lado"],
        ["kb_low_windmill"], ["windmill sin peso"],
        kb_pages=[207],
    ),
]


def main() -> None:
    bl_man = load_manifest("barra_libre")
    kb_man = load_manifest("efecto_kettlebell")
    bl_pages_txt = load_pages("barra_libre")
    kb_pages_txt = load_pages("efecto_kettlebell")

    final_exercises = []
    for item in EXERCISES:
        imgs: list[str] = []
        imgs.extend(get_real_images("barra_libre", bl_man, item.pop("_bl_img_pages", [])))
        imgs.extend(get_real_images("efecto_kettlebell", kb_man, item.pop("_kb_img_pages", [])))
        # Double check files exist
        item["images"] = [p for p in imgs if (ROOT / p).exists()]
        final_exercises.append(item)

    payload = {
        "schema_version": "1.0",
        "total_exercises": len(final_exercises),
        "movement_patterns": sorted({e["movement_pattern"] for e in final_exercises}),
        "categories": sorted({e["category"] for e in final_exercises}),
        "exercises": final_exercises,
    }
    (DATA / "exercises.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Wrote data/exercises.json with {len(final_exercises)} exercises.")

    # Generate docs/exercises_barra_libre.md
    bl_md = [
        "# Manual técnico de ejercicios — Barra Libre\n",
        "> Fuente: `kupdf.net_338118235-barralibre-fitness-revolucionariopdf.pdf` (págs. 73–115). Indexado por `exercise_id` de [exercises.json](../data/exercises.json).\n",
    ]
    for e in final_exercises:
        if "barra_libre" not in e["sources"] or not e["source_pages"].get("barra_libre"):
            continue
        pnums = e["source_pages"]["barra_libre"]
        bl_imgs = [img for img in e["images"] if img.startswith("raw/barra_libre/")]
        bl_md.append(f"\n---\n\n## `{e['id']}` — {e['name']}\n")
        bl_md.append(
            f"- **Categoría:** `{e['category']}` | **Patrón:** `{e['movement_pattern']}` | "
            f"**Dificultad:** `{e['difficulty']}` | **Unilateral:** `{e['unilateral']}`\n"
            f"- **Equipamiento:** {', '.join(e['equipment'])} | **Músculos:** {', '.join(e['primary_muscles'])}\n"
            f"- **Páginas fuente:** {', '.join(str(p) for p in pnums)}\n"
        )
        if e["cues"]:
            bl_md.append("\n**Claves de ejecución:**\n" + "\n".join(f"- {c}" for c in e["cues"]) + "\n")
        if e["common_mistakes"]:
            bl_md.append("\n**Errores comunes:**\n" + "\n".join(f"- {m}" for m in e["common_mistakes"]) + "\n")
        if bl_imgs:
            bl_md.append("\n**Imágenes de referencia:**\n")
            for img in bl_imgs:
                bl_md.append(f"![{e['name']}](../{img})\n")

    (DOCS / "exercises_barra_libre.md").write_text("\n".join(bl_md), encoding="utf-8")
    print("Wrote docs/exercises_barra_libre.md")

    # Generate docs/exercises_kettlebell.md
    kb_md = [
        "# Manual técnico de ejercicios — Efecto Kettlebell\n",
        "> Fuente: `ProgramaEfectoKettlebell-FitnessRevolucionario.pdf` (Sección 3 págs. 53–199, Sección 5 págs. 250–273). Indexado por `exercise_id` de [exercises.json](../data/exercises.json).\n",
    ]
    for e in final_exercises:
        if "efecto_kettlebell" not in e["sources"] or not e["source_pages"].get("efecto_kettlebell"):
            continue
        pnums = e["source_pages"]["efecto_kettlebell"]
        kb_imgs = [img for img in e["images"] if img.startswith("raw/efecto_kettlebell/")]
        kb_md.append(f"\n---\n\n## `{e['id']}` — {e['name']}\n")
        kb_md.append(
            f"- **Categoría:** `{e['category']}` | **Patrón:** `{e['movement_pattern']}` | "
            f"**Dificultad:** `{e['difficulty']}` | **Unilateral:** `{e['unilateral']}`\n"
            f"- **Equipamiento:** {', '.join(e['equipment'])} | **Músculos:** {', '.join(e['primary_muscles'])}\n"
            f"- **Páginas fuente:** {', '.join(str(p) for p in pnums)}\n"
        )
        if e["cues"]:
            kb_md.append("\n**Claves de ejecución:**\n" + "\n".join(f"- {c}" for c in e["cues"]) + "\n")
        if e["common_mistakes"]:
            kb_md.append("\n**Errores comunes:**\n" + "\n".join(f"- {m}" for m in e["common_mistakes"]) + "\n")
        if kb_imgs:
            kb_md.append("\n**Imágenes de referencia:**\n")
            for img in kb_imgs:
                kb_md.append(f"![{e['name']}](../{img})\n")

    (DOCS / "exercises_kettlebell.md").write_text("\n".join(kb_md), encoding="utf-8")
    print("Wrote docs/exercises_kettlebell.md")


if __name__ == "__main__":
    main()
