import streamlit as st
import os
import json
import random
import base64
import time
import urllib.parse
from google.cloud import firestore

st.set_page_config(
    page_title="Intercambio Navideño 2026",
    page_icon="🎄",
    layout="centered"
)

# ==========================================
# 1. CONFIGURACIÓN DESDE VARIABLES DE CLOUD RUN
# ==========================================
ADMIN_USER = os.environ.get("ADMIN_USER", "jhon")
ADMIN_PIN = os.environ.get("ADMIN_PIN", "9999")
APP_URL = os.environ.get("APP_URL", "https://tu-app.run.app")
PRESUPUESTO = "$500 MXN"
FECHA_EVENTO = "24 de diciembre de 2026"
COLECCION_DB = "intercambio_navideno_2026"

try:
    USUARIOS_LISTA = json.loads(os.environ.get("USUARIOS_JSON", "[]"))
except json.JSONDecodeError:
    st.error("Error en el formato de USUARIOS_JSON en Cloud Run.")
    st.stop()

try:
    EXCLUSIONES = json.loads(os.environ.get("EXCLUSIONES_JSON", "[]"))
except json.JSONDecodeError:
    EXCLUSIONES = []

if not USUARIOS_LISTA:
    st.warning("Configura la variable USUARIOS_JSON en Google Cloud Run para iniciar.")
    st.stop()

USUARIOS = {u["nombre"]: u for u in USUARIOS_LISTA}

# ==========================================
# 2. CONEXIÓN Y FUNCIONES DE FIRESTORE
# ==========================================
@st.cache_resource
def obtener_db():
    return firestore.Client()

db = obtener_db()

def codificar(texto: str) -> str:
    return base64.b64encode(texto.encode("utf-8")).decode("utf-8")

def decodificar(texto_b64: str) -> str:
    return base64.b64decode(texto_b64.encode("utf-8")).decode("utf-8")

def obtener_sorteo_guardado():
    doc = db.collection(COLECCION_DB).document("config_sorteo").get()
    if doc.exists:
        return doc.to_dict()
    return None

def generar_y_guardar_sorteo():
    nombres = list(USUARIOS.keys())
    prohibidos = {(a, b) for a, b in EXCLUSIONES} | {(b, a) for a, b in EXCLUSIONES}

    for _ in range(5000):
        destinatarios = nombres.copy()
        random.shuffle(destinatarios)
        if all(d != r and (d, r) not in prohibidos for d, r in zip(nombres, destinatarios)):
            asignaciones_b64 = {d: codificar(r) for d, r in zip(nombres, destinatarios)}
            db.collection(COLECCION_DB).document("config_sorteo").set({
                "realizado": True,
                "asignaciones_b64": asignaciones_b64,
                "fecha_creacion": firestore.SERVER_TIMESTAMP
            })
            return True
    return False

def reiniciar_sorteo():
    db.collection(COLECCION_DB).document("config_sorteo").delete()

def leer_deseos(nombre: str) -> str:
    doc = db.collection(COLECCION_DB).document(f"deseos_{nombre}").get()
    if doc.exists:
        texto = doc.to_dict().get("deseos", "").strip()
        if texto:
            return texto
    return ""

def guardar_deseos(nombre: str, deseos: str):
    db.collection(COLECCION_DB).document(f"deseos_{nombre}").set({
        "deseos": deseos.strip(),
        "actualizado": firestore.SERVER_TIMESTAMP
    }, merge=True)

# ==========================================
# 3. ESTILOS CSS Y ANIMACIONES NAVIDEÑAS
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Mountains+of+Christmas:wght@700&family=Poppins:wght@300;400;600&display=swap');

.stApp {
    background: linear-gradient(135deg, #0b1d26 0%, #14362d 50%, #1c1124 100%);
    color: #ffffff;
    font-family: 'Poppins', sans-serif;
}

.titulo-navidad {
    font-family: 'Mountains of Christmas', cursive;
    font-size: 3.5rem;
    text-align: center;
    color: #ffd700;
    text-shadow: 0 0 15px rgba(255, 215, 0, 0.6), 2px 2px 4px #000;
    margin-bottom: 0px;
}

.subtitulo {
    text-align: center;
    color: #d4e6f1;
    font-size: 1rem;
    margin-bottom: 2rem;
}

.glass-card {
    background: rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-radius: 20px;
    border: 1px solid rgba(255, 215, 0, 0.3);
    padding: 1.6rem;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.45);
    text-align: center;
    margin-bottom: 1.2rem;
}

@keyframes shake {
    0%, 100% { transform: rotate(0deg) scale(1); }
    20% { transform: rotate(-8deg) scale(1.08); }
    40% { transform: rotate(8deg) scale(1.08); }
    60% { transform: rotate(-6deg) scale(1.05); }
    80% { transform: rotate(6deg) scale(1.05); }
}

.regalo-animado {
    font-size: 5.5rem;
    display: inline-block;
    animation: shake 2s infinite;
    filter: drop-shadow(0 0 15px rgba(255, 215, 0, 0.5));
    margin: 1rem 0;
}

@keyframes revealPop {
    0% { opacity: 0; transform: scale(0.5) translateY(20px); }
    70% { transform: scale(1.08) translateY(-5px); }
    100% { opacity: 1; transform: scale(1) translateY(0); }
}

.tarjeta-revelada {
    background: linear-gradient(145deg, #8e1616, #b82121);
    border: 2px solid #ffd700;
    border-radius: 20px;
    padding: 2rem;
    text-align: center;
    box-shadow: 0 0 30px rgba(255, 215, 0, 0.4);
    animation: revealPop 0.8s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
    margin: 1.5rem 0;
}

.nombre-elegido {
    font-family: 'Mountains of Christmas', cursive;
    font-size: 3.4rem;
    color: #ffd700;
    text-shadow: 2px 2px 8px rgba(0,0,0,0.6);
    margin: 0.5rem 0;
}

.snowflake {
    color: #fff;
    font-size: 1.2em;
    position: fixed;
    top: -10%;
    z-index: 9999;
    user-select: none;
    pointer-events: none;
    animation-name: snowflakes-fall, snowflakes-shake;
    animation-duration: 10s, 3s;
    animation-timing-function: linear, ease-in-out;
    animation-iteration-count: infinite, infinite;
}

@keyframes snowflakes-fall {
    0% { top: -10%; }
    100% { top: 100%; }
}

@keyframes snowflakes-shake {
    0%, 100% { transform: translateX(0px); }
    50% { transform: translateX(50px); }
}

.snowflake:nth-of-type(1) { left: 5%; animation-delay: 0s, 0s; }
.snowflake:nth-of-type(2) { left: 18%; animation-delay: 2s, 1s; font-size: 1.5em; }
.snowflake:nth-of-type(3) { left: 32%; animation-delay: 4s, 0.5s; }
.snowflake:nth-of-type(4) { left: 48%; animation-delay: 1s, 2s; font-size: 0.9em; }
.snowflake:nth-of-type(5) { left: 63%; animation-delay: 6s, 1.5s; font-size: 1.4em; }
.snowflake:nth-of-type(6) { left: 78%; animation-delay: 3s, 0.5s; }
.snowflake:nth-of-type(7) { left: 90%; animation-delay: 5s, 2s; font-size: 1.1em; }

div.stButton > button, div.stFormSubmitButton > button {
    background: linear-gradient(90deg, #c0392b, #e74c3c);
    color: white;
    border: 1px solid #ffd700;
    border-radius: 12px;
    font-weight: 600;
    padding: 0.6rem 1.5rem;
    transition: all 0.3s ease;
    width: 100%;
}
div.stButton > button:hover, div.stFormSubmitButton > button:hover {
    transform: scale(1.03);
    box-shadow: 0 0 15px rgba(255, 215, 0, 0.6);
    color: #ffd700;
}

.wa-btn {
    display: inline-block;
    background-color: #25D366;
    color: #ffffff !important;
    text-decoration: none;
    padding: 0.5rem 1rem;
    border-radius: 10px;
    font-weight: 600;
    font-size: 0.9rem;
    text-align: center;
    width: 100%;
}
.wa-btn:hover {
    background-color: #1ebe5d;
}
</style>

<div class="snowflakes" aria-hidden="true">
  <div class="snowflake">❄</div><div class="snowflake">❅</div>
  <div class="snowflake">❆</div><div class="snowflake">❄</div>
  <div class="snowflake">❅</div><div class="snowflake">❆</div>
  <div class="snowflake">❄</div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 4. ESTADO DE SESIÓN Y ENCABEZADO
# ==========================================
if "usuario" not in st.session_state:
    st.session_state.usuario = None
if "es_admin" not in st.session_state:
    st.session_state.es_admin = False
if "revelado" not in st.session_state:
    st.session_state.revelado = False

st.markdown('<div class="titulo-navidad">🎄 Intercambio Navideño 🎄</div>', unsafe_allow_html=True)
st.markdown(f'<div class="subtitulo">Fecha: {FECHA_EVENTO} • Presupuesto: {PRESUPUESTO}</div>', unsafe_allow_html=True)

# ==========================================
# 5. VISTA 1: PANEL DE LOGIN
# ==========================================
if st.session_state.usuario is None:
    st.markdown('<div class="glass-card"><h3 style="margin:0;">🎅 Inicia sesión con tu usuario y PIN</h3></div>', unsafe_allow_html=True)

    with st.form("login_form"):
        usuario_ingresado = st.text_input("Tu usuario", placeholder="Ej. edgar").strip().lower()
        pin_ingresado = st.text_input("Tu PIN secreto", type="password", max_chars=8).strip()
        entrar = st.form_submit_button("Entrar al Polo Norte ✨")

        if entrar:
            # Mapa en minúsculas para evitar errores por mayúsculas/espacios
            usuarios_lower = {k.lower(): k for k in USUARIOS.keys()}

            # 1. Verifica si entra como Superusuario (Admin)
            if usuario_ingresado == ADMIN_USER.lower() and pin_ingresado == ADMIN_PIN:
                st.session_state.usuario = ADMIN_USER
                st.session_state.es_admin = True
                st.rerun()

            # 2. Verifica si entra como participante normal
            elif usuario_ingresado in usuarios_lower:
                nombre_real = usuarios_lower[usuario_ingresado]
                if USUARIOS[nombre_real]["pin"] == pin_ingresado:
                    st.session_state.usuario = nombre_real
                    st.session_state.es_admin = False
                    st.session_state.revelado = False
                    st.rerun()
                else:
                    st.error("Usuario o PIN incorrecto.")
            else:
                st.error("Usuario o PIN incorrecto.")

# ==========================================
# 6. VISTA 2: PANEL DE SUPERUSUARIO (ADMIN)
# ==========================================
elif st.session_state.es_admin:
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"### 👑 Panel de Control ({ADMIN_USER})")
    with col2:
        if st.button("Salir"):
            st.session_state.usuario = None
            st.session_state.es_admin = False
            st.rerun()

    sorteo = obtener_sorteo_guardado()

    # Estado del sorteo
    if sorteo and sorteo.get("realizado"):
        st.success("✅ El sorteo ya fue realizado y guardado en Firestore (resultados ocultos sin spoilers).")
    else:
        st.info("⏳ El sorteo aún no se ha generado. Los participantes pueden entrar a llenar sus deseos.")
        if st.button("🎲 Generar y Guardar Sorteo Definitivo en Firestore"):
            if generar_y_guardar_sorteo():
                st.balloons()
                st.success("¡Sorteo generado y congelado en Firestore!")
                time.sleep(1)
                st.rerun()
            else:
                st.error("No se pudo generar el sorteo. Revisa tus exclusiones.")

    # Estado de listas de deseos y botones de WhatsApp
    st.markdown("#### 📋 Participantes y Notificaciones por WhatsApp")
    for nombre, info in USUARIOS.items():
        tiene_deseos = "✅ Lista lista" if leer_deseos(nombre) else "⏳ Falta lista"
        c1, c2, c3 = st.columns([2, 2, 2])
        with c1:
            st.markdown(f"**{nombre.capitalize()}** (PIN: `{info['pin']}`)")
        with c2:
            st.markdown(tiene_deseos)
        with c3:
            if sorteo and sorteo.get("realizado"):
                msg = (
                    f"🎄 ¡Hola {nombre.capitalize()}! Ya se realizó el sorteo del Intercambio Navideño. "
                    f"Entra aquí para abrir tu regalo y ver a quién te tocó: {APP_URL} "
                    f"(Tu PIN es: {info['pin']})"
                )
            else:
                msg = (
                    f"🎅 ¡Hola {nombre.capitalize()}! Ya puedes entrar al Intercambio Navideño "
                    f"para escribir tu lista de deseos antes del sorteo: {APP_URL} "
                    f"(Tu PIN es: {info['pin']})"
                )
            url_wa = f"https://wa.me/{info.get('tel', '')}?text={urllib.parse.quote(msg)}"
            st.markdown(f'<a href="{url_wa}" target="_blank" class="wa-btn">📲 Avisar WhatsApp</a>', unsafe_allow_html=True)

    # Opción de reinicio por si quieres hacer pruebas antes del evento real
    if sorteo and sorteo.get("realizado"):
        st.markdown("---")
        with st.expander("⚠️ Zona de pruebas (Reiniciar sorteo)"):
            st.warning("Esto borrará el sorteo actual en Firestore para poder generar uno nuevo.")
            if st.button("Borrar sorteo actual"):
                reiniciar_sorteo()
                st.rerun()

# ==========================================
# 7. VISTA 3: PANEL DEL PARTICIPANTE
# ==========================================
else:
    usuario = st.session_state.usuario
    sorteo = obtener_sorteo_guardado()

    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"### 👋 ¡Hola, **{usuario.capitalize()}**!")
    with col2:
        if st.button("Salir"):
            st.session_state.usuario = None
            st.session_state.revelado = False
            st.rerun()

    tab1, tab2 = st.tabs(["🎁 Mi Amigo Secreto", "📝 Mi Lista de Deseos"])

    with tab1:
        if not sorteo or not sorteo.get("realizado"):
            st.markdown("""
            <div class="glass-card">
                <div style="font-size: 4rem;">⏳</div>
                <h4 style="color: #ffd700;">El sorteo aún no se realiza</h4>
                <p style="font-size: 0.95rem;">Aprovecha para llenar tu <b>Lista de Deseos</b> en la siguiente pestaña. Te avisaremos por WhatsApp en cuanto Santa haga el sorteo.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            asignado_b64 = sorteo["asignaciones_b64"].get(usuario)
            amigo_secreto = decodificar(asignado_b64)

            if not st.session_state.revelado:
                st.markdown("""
                <div class="glass-card">
                    <p style="font-size: 1.1rem;">Tu regalo está listo para abrirse...</p>
                    <div class="regalo-animado">🎁</div>
                    <p style="font-size: 0.9rem; color: #ccc;">Asegúrate de que nadie esté viendo tu pantalla.</p>
                </div>
                """, unsafe_allow_html=True)

                if st.button("✨ Abrir mi regalo y revelar ✨"):
                    with st.spinner("Consultando la lista de Santa..."):
                        time.sleep(1.5)
                    st.session_state.revelado = True
                    st.snow()
                    st.balloons()
                    st.rerun()
            else:
                deseos_amigo = leer_deseos(amigo_secreto) or "Aún no ha escrito su lista de deseos. ¡Dile que entre a llenarla! 🎅"
                st.markdown(f"""
                <div class="tarjeta-revelada">
                    <p style="letter-spacing: 2px; text-transform: uppercase; font-size: 0.9rem; margin: 0;">Te tocó regalarle a:</p>
                    <div class="nombre-elegido">✨ {amigo_secreto.capitalize()} ✨</div>
                    <p style="font-size: 0.95rem; color: #ffeaa7;">Presupuesto sugerido: {PRESUPUESTO}</p>
                </div>
                """, unsafe_allow_html=True)

                st.markdown(f"""
                <div class="glass-card" style="text-align: left;">
                    <h4 style="color: #ffd700; margin-top: 0;">💡 Pistas y deseos de {amigo_secreto.capitalize()}:</h4>
                    <p style="white-space: pre-line; margin-bottom: 0;">{deseos_amigo}</p>
                </div>
                """, unsafe_allow_html=True)

                if st.button("Ocultar tarjeta 🙈"):
                    st.session_state.revelado = False
                    st.rerun()

    with tab2:
        st.markdown("""
        <div class="glass-card" style="text-align: left;">
            <h4 style="color: #ffd700; margin-top: 0;">Ayuda a tu amigo secreto</h4>
            <p style="font-size: 0.9rem; margin-bottom: 0;">Escribe 3 ideas de regalo, tu talla o colores favoritos. Quien te sacó podrá verlo al instante.</p>
        </div>
        """, unsafe_allow_html=True)

        deseos_actuales = leer_deseos(usuario)
        nuevos_deseos = st.text_area(
            "Tus ideas de regalo:",
            value=deseos_actuales,
            height=150,
            placeholder="Ej.\n1. Taza térmica negra\n2. Sudadera talla M\n3. Libro de ciencia ficción"
        )

        if st.button("Guardar mi lista de deseos 🎄"):
            guardar_deseos(usuario, nuevos_deseos or "Sorpréndeme 🎁")
            st.success("¡Lista guardada en Firestore! Tu amigo secreto ya puede ver tus pistas.")
