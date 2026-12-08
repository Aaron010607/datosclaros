import json
from pathlib import Path

CARPETA_REGLAS = Path(__file__).resolve().parent.parent / "reglas"
ARCHIVOS_FICHAS = ["F-01.json", "F-02.json", "F-03.json", "F-04.json"]


def cargar_reglas(carpeta: Path = CARPETA_REGLAS) -> list[dict]:
    """Carga las 12 reglas normativas desde los archivos JSON externos."""
    todas_las_reglas = []
    for nombre_archivo in ARCHIVOS_FICHAS:
        ruta = carpeta / nombre_archivo
        with open(ruta, encoding="utf-8") as archivo:
            reglas_ficha = json.load(archivo)
            todas_las_reglas.extend(reglas_ficha)
    return todas_las_reglas


def cargar_glosario(carpeta: Path = CARPETA_REGLAS) -> dict[str, str]:
    """Carga el glosario de terminos legales en lenguaje simple."""
    ruta = carpeta / "glosario.json"
    with open(ruta, encoding="utf-8") as archivo:
        return json.load(archivo)


def evaluar_diagnostico(respuestas: dict, reglas: list[dict] | None = None) -> dict:
    """Evalua las respuestas del bodeguero contra las reglas de la Ley N. 29733."""
    if reglas is None:
        reglas = cargar_reglas()

    obligaciones = []
    for regla in reglas:
        clave = regla["pregunta_clave"]
        esperado = regla["valor_activador"]
        if respuestas.get(clave) == esperado:
            obligaciones.append(regla)

    altas = [r for r in obligaciones if r["prioridad"] == "Alta"]
    medias = [r for r in obligaciones if r["prioridad"] == "Media"]

    return {
        "total": len(obligaciones),
        "altas": altas,
        "medias": medias,
        "todas": obligaciones,
    }