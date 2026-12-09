import streamlit as st
import random
import time

st.set_page_config(
    page_title="Intercambio Navideño 2026",
    page_icon="🎄",
    layout="centered"
)

# ==========================================
# 1. CONFIGURACIÓN DEL INTERCAMBIO
# ==========================================
# Cambia esta frase una sola vez antes de compartir el enlace y no la vuelvas a modificar
SEMILLA_SECRETA = "Navidad_2026_ClaveUnica"
PRESUPUESTO = "$500 MXN"
FECHA_EVENTO = "24 de diciembre de 2026"

# Lista de participantes, su PIN de acceso y sus ideas de regalo
PARTICIPANTES = [
    {
        "nombre": "Jhon",
        "pin": "1234",
        "deseos": "1. Taza térmica negra\n2. Sudadera talla M\n3. Libro de ciencia ficción"
    },
    {
        "nombre": "Ana",
        "pin": "5678",
        "deseos": "1. Vela aromática\n2. Audífonos inalámbricos\n3. Termo para café"
    },
    {
        "nombre": "Carlos",
        "pin": "4321",
        "deseos": "1. Playera talla L\n2. Café en grano\n3. Juego de mesa"
    },
    {
        "nombre": "Sofía",
        "pin": "8765",
        "deseos": "1. Kit de skincare\n2. Agenda 2027\n3. Chocolates amargos"
    },
]

# Pares de personas que NO pueden sacarse entre sí (opcional)
EXCLUSIONES = [
    ("Jhon", "Ana"),
]

# ==========================================
# 2. MOTOR DE SORTEO DETERMINISTA (SIN SPOILERS)
# ==========================================
@st.cache_data
def obtener_sorteo():
    rng = random.Random(SEMILLA_SECRETA)
    nombres = [p["nombre"] for p in PARTICIPANTES]
    prohibidos = {(a, b) for a, b in EXCLUSIONES} | {(b, a) for a, b in EXCLUSIONES}

    for _ in range(5000):
        destinatarios = nombres.copy()
        rng.shuffle(destinatarios)
        if all(d != r and (d, r) not in prohibidos for d, r in zip(nombres, destinatarios)):
            asignaciones = dict(zip(nombres, destinatarios))
            return {
                p["nombre"]: {
                    "pin": p["pin"],
                    "asignado": asignaciones[p["nombre"]],
                    "deseos": p["deseos"],
                }
                for p in PARTICIPANTES
            }
    raise ValueError("No se encontró una combinación válida. Revisa la lista de EXCLUSIONES.")

datos = obtener_sorteo()

# ==========================================
# 3. ESTILOS CSS Y ANIMACIONES NAVIDEÑAS
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Mountains+of+Christmas:wght@700&family=Poppins:wght@300;400;600&display=swap');

/* Fondo invernal nocturno */
.stApp {
    background: linear-gradient(135deg, #0b1d26 0%, #14362d 50%, #1c1124 100%);
    color: #ffffff;
    font-family: 'Poppins', sans-serif;
}

/* Títulos navideños */
.titulo-navidad {
    font-family: 'Mountains of Christmas', cursive;
    font-size: 3.6rem;
    text-align: center;
    color: #ffd700;
    text-shadow: 0 0 15px rgba(255, 215, 0, 0.6), 2px 2px 4px #000;
    margin-bottom: 0px;
}

.subtitulo {
    text-align: center;
    color: #d4e6f1;
    font-size: 1.05rem;
    margin-bottom: 2rem;
}

/* Tarjeta Glassmorphism */
.glass-card {
    background: rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-radius: 20px;
    border: 1px solid rgba(255, 215, 0, 0.3);
    padding: 1.8rem;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.45);
    text-align: center;
    margin-bottom: 1.5rem;
}

/* Animación de caja de regalo vibrando */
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

/* Animación de revelación del nombre */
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

/* Nieve cayendo continuamente */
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

/* Botones personalizados */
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
</style>

<div class="snowflakes" aria-hidden="true">
  <div class="snowflake">❄</div><div class="snowflake">❅</div>
  <div class="snowflake">❆</div><div class="snowflake">❄</div>
  <div class="snowflake">❅</div><div class="snowflake">❆</div>
  <div class="snowflake">❄</div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 4. ESTADO DE SESIÓN
# ==========================================
if "usuario" not in st.session_state:
    st.session_state.usuario = None
if "revelado" not in st.session_state:
    st.session_state.revelado = False

# ==========================================
# 5. ENCABEZADO
# ==========================================
st.markdown('<div class="titulo-navidad">🎄 Intercambio Navideño 🎄</div>', unsafe_allow_html=True)
st.markdown(f'<div class="subtitulo">Fecha del intercambio: {FECHA_EVENTO} • Presupuesto: {PRESUPUESTO}</div>', unsafe_allow_html=True)

# ==========================================
# 6. VISTA 1: PANEL DE LOGIN
# ==========================================
if st.session_state.usuario is None:
    st.markdown('<div class="glass-card"><h3 style="margin:0;">🎅 Inicia sesión con tu PIN secreto</h3></div>', unsafe_allow_html=True)

    with st.form("login_form"):
        nombre_sel = st.selectbox("¿Quién eres?", sorted(list(datos.keys())))
        pin_ingresado = st.text_input("Tu PIN de 4 dígitos", type="password", max_chars=6)
        entrar = st.form_submit_button("Entrar al Polo Norte ✨")

        if entrar:
            if datos[nombre_sel]["pin"] == pin_ingresado.strip():
                st.session_state.usuario = nombre_sel
                st.session_state.revelado = False
                st.rerun()
            else:
                st.error("PIN incorrecto. Verifica tu clave con el organizador.")

# ==========================================
# 7. VISTA 2: PANEL DEL PARTICIPANTE
# ==========================================
else:
    usuario = st.session_state.usuario
    mi_info = datos[usuario]
    amigo_secreto = mi_info["asignado"]
    deseos_amigo = datos[amigo_secreto]["deseos"]

    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"### 👋 ¡Hola, **{usuario}**!")
    with col2:
        if st.button("Salir"):
            st.session_state.usuario = None
            st.session_state.revelado = False
            st.rerun()

    tab1, tab2 = st.tabs(["🎁 Mi Amigo Secreto", "📝 Mis Pistas Registradas"])

    with tab1:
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
            st.markdown(f"""
            <div class="tarjeta-revelada">
                <p style="letter-spacing: 2px; text-transform: uppercase; font-size: 0.9rem; margin: 0;">Te tocó regalarle a:</p>
                <div class="nombre-elegido">✨ {amigo_secreto} ✨</div>
                <p style="font-size: 0.95rem; color: #ffeaa7;">Presupuesto sugerido: {PRESUPUESTO}</p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
            <div class="glass-card" style="text-align: left;">
                <h4 style="color: #ffd700; margin-top: 0;">💡 Pistas y deseos de {amigo_secreto}:</h4>
                <p style="white-space: pre-line; margin-bottom: 0;">{deseos_amigo}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button("Ocultar tarjeta 🙈"):
                st.session_state.revelado = False
                st.rerun()

    with tab2:
        st.markdown(f"""
        <div class="glass-card" style="text-align: left;">
            <h4 style="color: #ffd700; margin-top: 0;">Tus pistas actuales para tu amigo secreto:</h4>
            <p style="white-space: pre-line;">{mi_info['deseos']}</p>
            <p style="font-size: 0.85rem; color: #ccc; margin-bottom: 0;">
                Si quieres cambiar o agregar alguna idea de regalo, avísale al organizador para actualizarlo.
            </p>
        </div>
        """, unsafe_allow_html=True)
