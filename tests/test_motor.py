from src.generador_pdf import generar_pdf_diagnostico
from src.motor_reglas import cargar_glosario, cargar_reglas, evaluar_diagnostico
from src.validador import (
    PREGUNTAS_OBLIGATORIAS,
    validar_archivo_avance,
    validar_respuestas,
)


def test_carga_12_reglas_y_esquema():
    reglas = cargar_reglas()
    assert len(reglas) == 12
    campos_obligatorios = {
        "id_regla", "ficha", "titulo", "pregunta_clave", "valor_activador",
        "prioridad", "accion_practica", "articulo_ley", "norma", "version", "fecha_revision"
    }
    for regla in reglas:
        assert campos_obligatorios.issubset(regla.keys())


def test_glosario_no_vacio():
    glosario = cargar_glosario()
    assert len(glosario) >= 5


def test_validacion_entradas_incompletas():
    ok, faltantes = validar_respuestas({"p1_datos_clientes": "Si"})
    assert ok is False
    assert len(faltantes) == len(PREGUNTAS_OBLIGATORIAS) - 1


def test_evaluacion_todas_activas():
    respuestas = {
        "p1_datos_clientes": "Si",
        "p2_pide_dni": "Si",
        "p3_canal_consulta": "No",
        "p4_cuaderno_fiado": "Si",
        "p5_excel_clientes": "Si",
        "p6_whatsapp_ofertas": "Si",
        "p7_grupo_abierto": "Si",
        "p8_tiene_camaras": "Si",
        "p9_tiene_trabajadores": "Si",
    }
    ok, _ = validar_respuestas(respuestas)
    assert ok is True
    resultado = evaluar_diagnostico(respuestas)
    assert resultado["total"] == 12
    assert len(resultado["altas"]) == 8
    assert len(resultado["medias"]) == 4


def test_generacion_pdf_en_memoria():
    resultado = evaluar_diagnostico({"p4_cuaderno_fiado": "Si"})
    pdf_buffer = generar_pdf_diagnostico("Bodega Prueba", resultado)
    contenido = pdf_buffer.read()
    assert contenido.startswith(b"%PDF")
    assert len(contenido) > 1000


def test_archivo_avance_corrupto():
    ok, mensaje = validar_archivo_avance(b"{json_invalido")
    assert ok is False
    assert "valido" in mensaje