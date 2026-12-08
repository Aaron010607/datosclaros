import json

import streamlit as st

from src.generador_pdf import AVISO_LEGAL, generar_pdf_diagnostico
from src.motor_reglas import cargar_glosario, evaluar_diagnostico
from src.validador import (
    PREGUNTAS_OBLIGATORIAS,
    validar_archivo_avance,
    validar_respuestas,
)

st.set_page_config(
    page_title="DatosClaros | Ley N.º 29733 para Bodegas",
    page_icon="🏪",
    layout="centered",
)

# Inicializar estado volátil en memoria RAM (cero persistencia en servidor: RQ-CAL-007)
if "respuestas" not in st.session_state:
    st.session_state.respuestas = {}
if "nombre_bodega" not in st.session_state:
    st.session_state.nombre_bodega = ""
if "resultado" not in st.session_state:
    st.session_state.resultado = None


def reiniciar_sesion():
    st.session_state.respuestas = {}
    st.session_state.nombre_bodega = ""
    st.session_state.resultado = None
    for clave in PREGUNTAS_OBLIGATORIAS:
        st.session_state[f"widget_{clave}"] = None


st.title("🏪 DatosClaros")
st.subheader("Protección de Datos Personales (Ley N.º 29733) en palabras simples para tu bodega")

# Aviso legal permanente en pantalla inicial (RQ-CAL-015)
st.info(f"ℹ️ {AVISO_LEGAL}")
st.caption("🔒 **Privacidad garantizada:** No guardamos tus datos ni los de tus clientes en ningún servidor.")

# Panel lateral con Glosario Jurídico y Gestión de Avance Local (RF-02 y RF-07)
with st.sidebar:
    st.header("📖 Glosario en palabras simples")
    glosario = cargar_glosario()
    for termino, definicion in glosario.items():
        with st.expander(termino):
            st.write(definicion)

    st.divider()
    st.header("💾 Pausar o retomar")
    st.caption("Guarda tu avance en tu propio celular o PC sin crear cuentas.")

    avance_json = json.dumps(st.session_state.respuestas, ensure_ascii=False, indent=2)
    st.download_button(
        label="⬇️ Descargar avance (.json)",
        data=avance_json,
        file_name="avance_datosclaros.json",
        mime="application/json",
        use_container_width=True,
    )

    archivo_subido = st.file_uploader("⬆️ Cargar avance guardado (.json)", type=["json"])
    if archivo_subido is not None:
        es_valido, datos_o_error = validar_archivo_avance(archivo_subido.read())
        if es_valido:
            st.session_state.respuestas = datos_o_error
            st.success("¡Avance cargado correctamente!")
        else:
            st.error(datos_o_error)

# Cuestionario guiado en 4 ejes temáticos (RF-01)
st.markdown("### 📝 Responde este cuestionario rápido (menos de 5 minutos)")

st.session_state.nombre_bodega = st.text_input(
    "Nombre de tu bodega (opcional, solo saldrá en tu PDF):",
    value=st.session_state.nombre_bodega,
    placeholder="Ej. Bodega Don Pepe",
)

PREGUNTAS_UI = [
    ("1️⃣ Eje 1: Datos de tus clientes y fiado", [
        ("p1_datos_clientes", "¿Anotas nombres, teléfonos o direcciones de clientes para fiado o delivery?"),
        ("p2_pide_dni", "¿Pides copia o foto del DNI a algún cliente?"),
        ("p3_canal_consulta", "¿Tus clientes tienen un medio claro (mostrador o WhatsApp) para pedir que borres o corrijas sus datos?"),
    ]),
    ("2️⃣ Eje 2: Cuadernos y listas digitales", [
        ("p4_cuaderno_fiado", "¿Llevas un cuaderno de fiado o agenda física con datos de tus clientes?"),
        ("p5_excel_clientes", "¿Guardas listas de clientes o ventas en Excel o en una computadora/celular?"),
    ]),
    ("3️⃣ Eje 3: Pedidos y ofertas por WhatsApp", [
        ("p6_whatsapp_ofertas", "¿Envías ofertas, precios o catálogos de productos por WhatsApp a tus vecinos?"),
        ("p7_grupo_abierto", "¿Tienes un grupo de WhatsApp donde todos los clientes pueden ver los números de los demás?"),
    ]),
    ("4️⃣ Eje 4: Cámaras de seguridad y trabajadores", [
        ("p8_tiene_camaras", "¿Tienes cámaras de videovigilancia funcionando en tu bodega?"),
        ("p9_tiene_trabajadores", "¿Tienes trabajadores o ayudantes de quienes guardas copia de DNI o contrato?"),
    ]),
]

for titulo_eje, lista_preguntas in PREGUNTAS_UI:
    st.markdown(f"#### {titulo_eje}")
    for clave, texto_pregunta in lista_preguntas:
        valor_actual = st.session_state.respuestas.get(clave)
        indice = 0 if valor_actual == "Si" else (1 if valor_actual == "No" else None)
        seleccion = st.radio(
            texto_pregunta,
            options=["Si", "No"],
            index=indice,
            key=f"widget_{clave}",
            horizontal=True,
        )
        if seleccion in ("Si", "No"):
            st.session_state.respuestas[clave] = seleccion

st.divider()

col1, col2 = st.columns([2, 1])
with col1:
    evaluar_btn = st.button("✅ Ver mi diagnóstico ahora", type="primary", use_container_width=True)
with col2:
    st.button("🗑️ Limpiar y reiniciar", on_click=reiniciar_sesion, use_container_width=True)

if evaluar_btn:
    completo, faltantes = validar_respuestas(st.session_state.respuestas)
    if not completo:
        st.warning(
            f"⚠️ Por favor responde todas las preguntas antes de continuar "
            f"(te faltan {len(faltantes)} de {len(PREGUNTAS_OBLIGATORIAS)})."
        )
    else:
        st.session_state.resultado = evaluar_diagnostico(st.session_state.respuestas)

# Vista de Resultados Dual: Corto + Detalle Legal + Exportación PDF (RF-05 y RF-06)
if st.session_state.resultado is not None:
    res = st.session_state.resultado
    st.markdown("## 📋 Tu Plan de Acción en DatosClaros")

    if res["total"] == 0:
        st.success("🎉 ¡Muy bien! No se detectaron obligaciones pendientes según tus respuestas.")
    else:
        st.write(
            f"Encontramos **{res['total']} acciones prácticas** para proteger tu bodega "
            f"(**{len(res['altas'])} prioritarias** y **{len(res['medias'])} recomendadas**):"
        )

        for regla in res["altas"] + res["medias"]:
            icono = "🔴" if regla["prioridad"] == "Alta" else "🟡"
            with st.container(border=True):
                st.markdown(f"**{icono} [{regla['prioridad']}] {regla['titulo']}**")
                st.write(f"**Qué hacer hoy:** {regla['accion_practica']}")
                with st.expander("⚖️ Ver artículo de ley y trazabilidad normativa"):
                    st.write(f"- **Código de regla:** `{regla['id_regla']}` (Ficha `{regla['ficha']}`)")
                    st.write(f"- **Base legal:** {regla['articulo_ley']}")
                    st.write(f"- **Norma:** {regla['norma']} (Versión {regla['version']} | Revisado: {regla['fecha_revision']})")

    pdf_bytes = generar_pdf_diagnostico(st.session_state.nombre_bodega, res)
    st.download_button(
        label="📄 Descargar informe completo en PDF",
        data=pdf_bytes,
        file_name="DatosClaros_Diagnostico.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )
    st.caption(AVISO_LEGAL)