import json

PREGUNTAS_OBLIGATORIAS = [
    "p1_datos_clientes",
    "p2_pide_dni",
    "p3_canal_consulta",
    "p4_cuaderno_fiado",
    "p5_excel_clientes",
    "p6_whatsapp_ofertas",
    "p7_grupo_abierto",
    "p8_tiene_camaras",
    "p9_tiene_trabajadores",
]

VALORES_PERMITIDOS = {"Si", "No"}


def validar_respuestas(respuestas: dict) -> tuple[bool, list[str]]:
    """Verifica que todas las preguntas obligatorias tengan respuesta 'Si' o 'No'."""
    faltantes = []
    for clave in PREGUNTAS_OBLIGATORIAS:
        valor = respuestas.get(clave)
        if valor not in VALORES_PERMITIDOS:
            faltantes.append(clave)
    return (len(faltantes) == 0, faltantes)


def validar_archivo_avance(contenido_bytes: bytes) -> tuple[bool, dict | str]:
    """Valida que un archivo JSON subido por el usuario tenga el formato correcto."""
    try:
        texto = contenido_bytes.decode("utf-8")
        datos = json.loads(texto)
        if not isinstance(datos, dict):
            return False, "El archivo no tiene el formato de respuestas esperado."
        respuestas_limpias = {}
        for clave in PREGUNTAS_OBLIGATORIAS:
            valor = datos.get(clave)
            if valor in VALORES_PERMITIDOS:
                respuestas_limpias[clave] = valor
        if not respuestas_limpias:
            return False, "El archivo no contiene respuestas validas de DatosClaros."
        return True, respuestas_limpias
    except (UnicodeDecodeError, json.JSONDecodeError):
        return False, "El archivo seleccionado esta daniado o no es un JSON valido."