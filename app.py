import streamlit as st
import os
import json
import random
import base64
import time
import hashlib
import hmac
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
ADMIN_USER = os.environ.get("ADMIN_USER", "jhon").strip().lower()
ADMIN_PIN = os.environ.get("ADMIN_PIN", "9999").strip()
APP_URL = os.environ.get("APP_URL", "https://tu-app.run.app").strip()
PRESUPUESTO = "$500 MXN"
FECHA_EVENTO = "24 de diciembre de 2026"

COL_CONFIG = "intercambio_navideno_2026"
COL_USUARIOS = "intercambio_usuarios_2026"

try:
    EXCLUSIONES = json.loads(os.environ.get("EXCLUSIONES_JSON", "[]"))
except json.JSONDecodeError:
    EXCLUSIONES = []

# Paletas de rojo navideño aleatorias por sesión
PALETAS_ROJAS = [
    {"oscuro": "#4a0e17", "medio": "#9e1b32", "brillo": "#e63946"},  # Rojo Carmesí
    {"oscuro": "#3d0814", "medio": "#7b1113", "brillo": "#c0392b"},  # Vino Navideño
    {"oscuro": "#4f0d0d", "medio": "#b82121", "brillo": "#ff4d4d"},  # Rojo Santa
    {"oscuro": "#420c1c", "medio": "#a4161a", "brillo": "#d90429"},  # Rojo Cereza
]

if "tema_rojo" not in st.session_state:
    st.session_state.tema_rojo = random.choice(PALETAS_ROJAS)

tema = st.session_state.tema_rojo

# ==========================================
# 2. SEGURIDAD DE CONTRASEÑAS (HASH + SALT)
# ==========================================
def hashear_password(password: str) -> str:
    salt = os.urandom(16)
    hash_bytes = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}:{hash_bytes.hex()}"

def verificar_password(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, hash_hex = stored_hash.split(":")
        salt = bytes.fromhex(salt_hex)
        nuevo_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
        return hmac.compare_digest(nuevo_hash.hex(), hash_hex)
    except Exception:
        return False

def codificar(texto: str) -> str:
    return base64.b64encode(texto.encode("utf-8")).decode("utf-8")

def decodificar(texto_b64: str) -> str:
    return base64.b64decode(texto_b64.encode("utf-8")).decode("utf-8")

# ==========================================
# 3. CONEXIÓN Y FUNCIONES DE FIRESTORE
# ==========================================
@st.cache_resource
def obtener_db():
    return firestore.Client()

db = obtener_db()

def obtener_sorteo_guardado():
    doc = db.collection(COL_CONFIG).document("config_sorteo").get()
    return doc.to_dict() if doc.exists else None

def obtener_todos_los_usuarios():
    docs = db.collection(COL_USUARIOS).stream()
    return {doc.id: doc.to_dict() for doc in docs}

def obtener_usuario(usuario_id: str):
    doc = db.collection(COL_USUARIOS).document(usuario_id).get()
    return doc.to_dict() if doc.exists else None

def registrar_usuario(usuario_id: str, nombre_mostrar: str, password: str, telefono: str):
    db.collection(COL_USUARIOS).document(usuario_id).set({
        "nombre": nombre_mostrar.strip(),
        "password_hash": hashear_password(password),
        "tel": "".join(filter(str.isdigit, telefono)),
        "deseos_lista": ["", "", ""],
        "creado": firestore.SERVER_TIMESTAMP
    })

def eliminar_usuario(usuario_id: str):
    db.collection(COL_USUARIOS).document(usuario_id).delete()

def obtener_lista_deseos(info_usuario: dict) -> list:
    lista = info_usuario.get("deseos_lista")
    if isinstance(lista, list) and len(lista) == 3:
        return [str(x).strip() for x in lista]
    # Compatibilidad si había un texto guardado antes
    texto_viejo = info_usuario.get("deseos", "").strip()
    if texto_viejo:
        return [texto_viejo, "", ""]
    return ["", "", ""]

def guardar_deseos(usuario_id: str, deseos_lista: list):
    limpios = [d.strip() for d in deseos_lista[:3]]
    while len(limpios) < 3:
        limpios.append("")
    db.collection(COL_USUARIOS).document(usuario_id).set({
        "deseos_lista": limpios,
        "actualizado": firestore.SERVER_TIMESTAMP
    }, merge=True)

def generar_y_guardar_sorteo(usuarios_dict):
    ids = list(usuarios_dict.keys())
    if len(ids) < 2:
        return False, "Se necesitan al menos 2 participantes registrados."

    prohibidos = {(a.lower(), b.lower()) for a, b in EXCLUSIONES} | {(b.lower(), a.lower()) for a, b in EXCLUSIONES}

    for _ in range(5000):
        destinatarios = ids.copy()
        random.shuffle(destinatarios)
        if all(d != r and (d, r) not in prohibidos for d, r in zip(ids, destinatarios)):
            asignaciones_b64 = {d: codificar(r) for d, r in zip(ids, destinatarios)}
            db.collection(COL_CONFIG).document("config_sorteo").set({
                "realizado": True,
                "asignaciones_b64": asignaciones_b64,
                "fecha_creacion": firestore.SERVER_TIMESTAMP
            })
            return True, "¡Sorteo generado y guardado en Firestore!"
    return False, "No se encontró una combinación válida. Revisa las exclusiones."

def reiniciar_sorteo():
    db.collection(COL_CONFIG).document("config_sorteo").delete()

# ==========================================
# 4. ESTILOS CSS, LUCES Y DECORACIÓN NAVIDEÑA
# ==========================================
css_template = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Mountains+of+Christmas:wght@700&family=Poppins:wght@300;400;600&display=swap');

/* Quitar la barra blanca superior de Streamlit */
header[data-testid="stHeader"] {
    background: transparent !important;
}

/* Mejorar contraste de las pestañas (Iniciar Sesión / Registrarme) */
button[data-baseweb="tab"] {
    background-color: rgba(255, 255, 255, 0.08) !important;
    border-radius: 10px 10px 0 0 !important;
    padding: 0.5rem 1rem !important;
    margin-right: 6px !important;
}

button[data-baseweb="tab"] p {
    color: #ffffff !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
}

/* Pestaña seleccionada en dorado */
button[data-baseweb="tab"][aria-selected="true"] {
    background-color: rgba(255, 215, 0, 0.18) !important;
    border-bottom: 3px solid #ffd700 !important;
}

button[data-baseweb="tab"][aria-selected="true"] p {
    color: #ffd700 !important;
}

/* Forzar color blanco en todas las etiquetas de los campos (Usuario, Contraseña, etc.) */
div[data-testid="stWidgetLabel"] p,
label,
.stMarkdown p {
    color: #ffffff !important;
    font-weight: 500 !important;
}

/* Fondo sutil para el cuadro del formulario */
div[data-testid="stForm"] {
    background: rgba(0, 0, 0, 0.35) !important;
    border: 1px solid rgba(255, 215, 0, 0.4) !important;
    border-radius: 16px !important;
    padding: 1.2rem !important;
}

.stApp {
    background: radial-gradient(circle at 15% 20%, __ROJO_OSCURO__ 0%, transparent 45%),
                radial-gradient(circle at 85% 80%, __ROJO_OSCURO__ 0%, transparent 45%),
                linear-gradient(135deg, #0b1d26 0%, #14362d 50%, #1c1124 100%);
    color: #ffffff;
    font-family: 'Poppins', sans-serif;
}

/* Serie de luces navideñas sutil en el borde superior */
.lights-bar {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    display: flex;
    justify-content: space-around;
    padding: 4px 0;
    z-index: 9998;
    pointer-events: none;
}

.light-bulb {
    width: 10px;
    height: 14px;
    border-radius: 50% 50% 45% 45%;
    animation: twinkle 2s infinite alternate;
}

.light-red { background: __ROJO_BRILLO__; box-shadow: 0 0 12px __ROJO_BRILLO__; animation-delay: 0s; }
.light-gold { background: #ffd700; box-shadow: 0 0 12px #ffd700; animation-delay: 0.6s; }
.light-green { background: #2ecc71; box-shadow: 0 0 12px #2ecc71; animation-delay: 1.2s; }

@keyframes twinkle {
    0% { opacity: 0.35; transform: scale(0.9); }
    100% { opacity: 1; transform: scale(1.1); }
}

/* Adornos translúcidos en las esquinas (no estorban) */
.deco-corner {
    position: fixed;
    bottom: 12px;
    font-size: 3.5rem;
    opacity: 0.16;
    z-index: 0;
    pointer-events: none;
    user-select: none;
}
.deco-left { left: 16px; }
.deco-right { right: 16px; }

.titulo-navidad {
    font-family: 'Mountains of Christmas', cursive;
    font-size: 3.5rem;
    text-align: center;
    color: #ffd700;
    text-shadow: 0 0 18px __ROJO_BRILLO__, 2px 2px 4px #000;
    margin-bottom: 0px;
}

.subtitulo {
    text-align: center;
    color: #f5d6d6;
    font-size: 1rem;
    margin-bottom: 1.8rem;
}

.glass-card {
    background: rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-radius: 20px;
    border: 1px solid rgba(255, 215, 0, 0.35);
    border-top: 3px solid __ROJO_BRILLO__;
    padding: 1.5rem;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.45);
    text-align: center;
    margin-bottom: 1.2rem;
}

.deseo-item {
    background: rgba(0, 0, 0, 0.28);
    border-left: 4px solid __ROJO_BRILLO__;
    border-radius: 10px;
    padding: 0.75rem 1rem;
    margin-bottom: 0.6rem;
    text-align: left;
    font-size: 0.95rem;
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
    background: linear-gradient(145deg, __ROJO_OSCURO__, __ROJO_MEDIO__);
    border: 2px solid #ffd700;
    border-radius: 20px;
    padding: 2rem;
    text-align: center;
    box-shadow: 0 0 30px rgba(255, 215, 0, 0.35);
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
    background: linear-gradient(90deg, __ROJO_MEDIO__, __ROJO_BRILLO__);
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
    padding: 0.45rem 0.9rem;
    border-radius: 10px;
    font-weight: 600;
    font-size: 0.85rem;
    text-align: center;
    width: 100%;
}
.wa-btn:hover {
    background-color: #1ebe5d;
}
</style>

<div class="lights-bar" aria-hidden="true">
  <div class="light-bulb light-red"></div>
  <div class="light-bulb light-gold"></div>
  <div class="light-bulb light-green"></div>
  <div class="light-bulb light-red"></div>
  <div class="light-bulb light-gold"></div>
  <div class="light-bulb light-green"></div>
  <div class="light-bulb light-red"></div>
  <div class="light-bulb light-gold"></div>
  <div class="light-bulb light-green"></div>
  <div class="light-bulb light-red"></div>
</div>

<div class="deco-corner deco-left" aria-hidden="true">🎄</div>
<div class="deco-corner deco-right" aria-hidden="true">🎅</div>

<div class="snowflakes" aria-hidden="true">
  <div class="snowflake">❄</div><div class="snowflake">❅</div>
  <div class="snowflake">❆</div><div class="snowflake">❄</div>
  <div class="snowflake">❅</div><div class="snowflake">❆</div>
  <div class="snowflake">❄</div>
</div>
"""

css_final = (
    css_template
    .replace("__ROJO_OSCURO__", tema["oscuro"])
    .replace("__ROJO_MEDIO__", tema["medio"])
    .replace("__ROJO_BRILLO__", tema["brillo"])
)
st.markdown(css_final, unsafe_allow_html=True)

# ==========================================
# 5. ESTADO DE SESIÓN Y ENCABEZADO
# ==========================================
if "usuario_id" not in st.session_state:
    st.session_state.usuario_id = None
if "es_admin" not in st.session_state:
    st.session_state.es_admin = False
if "revelado" not in st.session_state:
    st.session_state.revelado = False

st.markdown('<div class="titulo-navidad">🎄 Intercambio Navideño 🎄</div>', unsafe_allow_html=True)
st.markdown(f'<div class="subtitulo">Fecha: {FECHA_EVENTO} • Presupuesto: {PRESUPUESTO}</div>', unsafe_allow_html=True)

sorteo = obtener_sorteo_guardado()
sorteo_realizado = bool(sorteo and sorteo.get("realizado"))

# ==========================================
# 6. VISTA 1: LOGIN Y AUTO-REGISTRO
# ==========================================
if st.session_state.usuario_id is None:
    tab_login, tab_registro = st.tabs(["🎅 Iniciar Sesión", "✨ Registrarme"])

    with tab_login:
        with st.form("login_form"):
            usuario_ing = st.text_input("Tu nombre de usuario", placeholder="Ej. edgar").strip().lower()
            pass_ing = st.text_input("Tu contraseña", type="password").strip()
            entrar = st.form_submit_button("Entrar al Polo Norte ✨")

            if entrar:
                if usuario_ing == ADMIN_USER and pass_ing == ADMIN_PIN:
                    st.session_state.usuario_id = ADMIN_USER
                    st.session_state.es_admin = True
                    st.rerun()

                datos_user = obtener_usuario(usuario_ing)
                if datos_user and verificar_password(pass_ing, datos_user.get("password_hash", "")):
                    st.session_state.usuario_id = usuario_ing
                    st.session_state.es_admin = False
                    st.session_state.revelado = False
                    st.rerun()
                else:
                    st.error("Usuario o contraseña incorrectos.")

    with tab_registro:
        if sorteo_realizado:
            st.warning("🔒 El sorteo ya fue realizado, por lo que el registro de nuevos participantes está cerrado.")
        else:
            st.markdown('<p style="font-size:0.9rem; color:#d4e6f1;">Crea tu cuenta con la contraseña que tú elijas. Se guarda encriptada y nadie podrá verla.</p>', unsafe_allow_html=True)
            with st.form("registro_form"):
                nombre_reg = st.text_input("Tu nombre", placeholder="Ej. Edgar").strip()
                tel_reg = st.text_input("Tu WhatsApp (opcional, 10 dígitos)", placeholder="Ej. 5512345678").strip()
                pass_reg = st.text_input("Elige tu contraseña", type="password").strip()
                pass_conf = st.text_input("Confirma tu contraseña", type="password").strip()
                registrar = st.form_submit_button("Crear mi cuenta navideña 🎄")

                if registrar:
                    usuario_id = nombre_reg.lower().replace(" ", "")
                    if not nombre_reg or len(usuario_id) < 2:
                        st.error("Por favor escribe tu nombre.")
                    elif len(pass_reg) < 4:
                        st.error("Tu contraseña debe tener al menos 4 caracteres.")
                    elif pass_reg != pass_conf:
                        st.error("Las contraseñas no coinciden.")
                    elif obtener_usuario(usuario_id) is not None:
                        st.error("Ese nombre ya está registrado. Si eres tú, ve a la pestaña 'Iniciar Sesión'.")
                    else:
                        tel_limpio = "".join(filter(str.isdigit, tel_reg))
                        if len(tel_limpio) == 10:
                            tel_limpio = "52" + tel_limpio
                        registrar_usuario(usuario_id, nombre_reg, pass_reg, tel_limpio)
                        st.success(f"¡Listo, {nombre_reg}! Tu cuenta fue creada. Ya puedes iniciar sesión.")

# ==========================================
# 7. VISTA 2: PANEL DE SUPERUSUARIO (ADMIN)
# ==========================================
elif st.session_state.es_admin:
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"### 👑 Panel de Control ({ADMIN_USER.capitalize()})")
    with col2:
        if st.button("Salir"):
            st.session_state.usuario_id = None
            st.session_state.es_admin = False
            st.rerun()

    usuarios_reg = obtener_todos_los_usuarios()

    if sorteo_realizado:
        st.success("✅ El sorteo ya fue realizado y guardado en Firestore (resultados ocultos sin spoilers).")
    else:
        st.info(f"⏳ Registro abierto. Participantes registrados hasta ahora: **{len(usuarios_reg)}**")
        if st.button("🎲 Cerrar Registro y Generar Sorteo Definitivo"):
            ok, msg = generar_y_guardar_sorteo(usuarios_reg)
            if ok:
                st.balloons()
                st.success(msg)
                time.sleep(1)
                st.rerun()
            else:
                st.error(msg)

    st.markdown("#### 📋 Participantes Registrados")
    if not usuarios_reg:
        st.caption("Aún no se ha registrado nadie. Comparte el enlace de la app para que creen su cuenta.")
    else:
        for uid, info in sorted(usuarios_reg.items()):
            lista_d = obtener_lista_deseos(info)
            tiene_deseos = "✅ Con deseos" if any(lista_d) else "⏳ Sin deseos"
            c1, c2, c3 = st.columns([2, 2, 2])
            with c1:
                st.markdown(f"**{info.get('nombre', uid)}** (`{uid}`)")
            with c2:
                st.markdown(tiene_deseos)
            with c3:
                tel = info.get("tel", "")
                if sorteo_realizado:
                    msg = (
                        f"🎄 ¡Hola {info.get('nombre', uid)}! Ya se realizó el sorteo del Intercambio Navideño. "
                        f"Entra con tu usuario y contraseña para abrir tu regalo: {APP_URL}"
                    )
                    if tel:
                        url_wa = f"https://wa.me/{tel}?text={urllib.parse.quote(msg)}"
                        st.markdown(f'<a href="{url_wa}" target="_blank" class="wa-btn">📲 Avisar WhatsApp</a>', unsafe_allow_html=True)
                    else:
                        st.caption("Sin WhatsApp")
                else:
                    if st.button("🗑️ Quitar", key=f"del_{uid}"):
                        eliminar_usuario(uid)
                        st.rerun()

    if sorteo_realizado:
        st.markdown("---")
        with st.expander("⚠️ Zona de pruebas (Reiniciar sorteo)"):
            st.warning("Esto borrará el sorteo actual en Firestore y volverá a abrir el registro.")
            if st.button("Borrar sorteo actual"):
                reiniciar_sorteo()
                st.rerun()

# ==========================================
# 8. VISTA 3: PANEL DEL PARTICIPANTE
# ==========================================
else:
    uid = st.session_state.usuario_id
    mi_info = obtener_usuario(uid) or {}
    mi_nombre = mi_info.get("nombre", uid.capitalize())

    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"### 👋 ¡Hola, **{mi_nombre}**!")
    with col2:
        if st.button("Salir"):
            st.session_state.usuario_id = None
            st.session_state.revelado = False
            st.rerun()

    tab1, tab2 = st.tabs(["🎁 Mi Amigo Secreto", "📝 Mi Lista de Deseos"])

    with tab1:
        if not sorteo_realizado:
            st.markdown("""
            <div class="glass-card">
                <div style="font-size: 4rem;">⏳</div>
                <h4 style="color: #ffd700;">El sorteo aún no se realiza</h4>
                <p style="font-size: 0.95rem;">Aprovecha para llenar tus <b>3 ideas de regalo</b> en la siguiente pestaña. Te avisaremos en cuanto Santa haga el sorteo.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            asignado_b64 = sorteo["asignaciones_b64"].get(uid)
            if not asignado_b64:
                st.warning("Tu usuario no estaba registrado cuando se realizó el sorteo.")
            else:
                amigo_id = decodificar(asignado_b64)
                amigo_info = obtener_usuario(amigo_id) or {}
                amigo_nombre = amigo_info.get("nombre", amigo_id.capitalize())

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
                    lista_amigo = [d for d in obtener_lista_deseos(amigo_info) if d]

                    st.markdown(f"""
                    <div class="tarjeta-revelada">
                        <p style="letter-spacing: 2px; text-transform: uppercase; font-size: 0.9rem; margin: 0;">Te tocó regalarle a:</p>
                        <div class="nombre-elegido">✨ {amigo_nombre} ✨</div>
                        <p style="font-size: 0.95rem; color: #ffeaa7;">Presupuesto sugerido: {PRESUPUESTO}</p>
                    </div>
                    """, unsafe_allow_html=True)

                    if lista_amigo:
                        items_html = "".join(
                            f'<div class="deseo-item"><b>🎁 Opción {i+1}:</b> {d}</div>'
                            for i, d in enumerate(lista_amigo)
                        )
                    else:
                        items_html = '<p style="color:#ccc;">Aún no ha escrito su lista de deseos. ¡Dile que entre a llenarla! 🎅</p>'

                    st.markdown(f"""
                    <div class="glass-card" style="text-align: left;">
                        <h4 style="color: #ffd700; margin-top: 0;">💡 Pistas y deseos de {amigo_nombre}:</h4>
                        {items_html}
                    </div>
                    """, unsafe_allow_html=True)

                    if st.button("Ocultar tarjeta 🙈"):
                        st.session_state.revelado = False
                        st.rerun()

    with tab2:
        st.markdown("""
        <div class="glass-card" style="text-align: left;">
            <h4 style="color: #ffd700; margin-top: 0;">Ayuda a tu amigo secreto</h4>
            <p style="font-size: 0.9rem; margin-bottom: 0;">Escribe hasta 3 ideas de regalo (incluye tallas o colores favoritos). Quien te sacó podrá verlas al instante.</p>
        </div>
        """, unsafe_allow_html=True)

        d1_act, d2_act, d3_act = obtener_lista_deseos(mi_info)

        with st.form("form_deseos"):
            deseo_1 = st.text_input("🎁 Opción de regalo 1", value=d1_act, placeholder="Ej. Taza térmica negra")
            deseo_2 = st.text_input("🎁 Opción de regalo 2", value=d2_act, placeholder="Ej. Sudadera talla M")
            deseo_3 = st.text_input("🎁 Opción de regalo 3", value=d3_act, placeholder="Ej. Libro o chocolates amargos")
            guardar_btn = st.form_submit_button("Guardar mi lista de deseos 🎄")

            if guardar_btn:
                guardar_deseos(uid, [deseo_1, deseo_2, deseo_3])
                st.success("¡Tus 3 opciones quedaron guardadas en Firestore!")
