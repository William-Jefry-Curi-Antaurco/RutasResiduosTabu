import streamlit as st
import pandas as pd
import numpy as np
import streamlit.components.v1 as components
import folium
from folium.plugins import HeatMap

from src.mapa_osm import (
    descargar_grafo_desde_puntos,
    aplicar_restricciones_viales,
    aplicar_restricciones_por_coordenadas
)

from src.matriz_distancias import (
    generar_matriz_distancias,
    generar_matriz_distancias_osm,
    validar_matriz_distancias,
    reparar_matriz_osm_con_haversine
)

from src.busqueda_tabu import (
    generar_ruta_inicial,
    calcular_distancia_ruta,
    obtener_nombres_ruta,
    busqueda_tabu
)

from src.utilidades import (
    guardar_resultados_csv,
    guardar_resultados_multi_rutas_csv,
    guardar_detalle_rutas_csv,
    guardar_historial_tabu_csv,
    _asegurar_carpeta_salida
)

from src.visualizacion import (
    generar_mapa_rutas,
    generar_mapa_general_rutas
)

from src.division_rutas import dividir_puntos_por_rutas

from src.configuracion import (
    NOMBRE_PROYECTO,
    DISTRITO,
    PROVINCIA,
    REGION,
    ITERACIONES_TABU,
    TAMANO_LISTA_TABU,
    VEHICULOS_ANTIGUOS,
    VEHICULOS_NUEVOS,
    VEHICULOS_FUERA_SERVICIO,
    TURNO,
    TIEMPO_MAXIMO_RUTA_HORAS,
    LUNES_DOBLE_RECORRIDO,
    CAPACIDAD_VEHICULOS_NUEVOS,
    CAPACIDAD_VEHICULOS_ANTIGUOS,
    POBLACION_INDEPENDENCIA,
    GENERACION_PER_CAPITA_KG_DIA,
    GENERACION_TOTAL_TON_DIA
)

st.set_page_config(
    page_title="Rutas Óptimas | Búsqueda Tabú",
    page_icon="🚛",
    layout="wide"
)


from src.reporte_pdf import generar_reporte_pdf

# ============================================================================
# ESTILOS CSS PERSONALIZADOS
# ============================================================================

# ============================================================================
# ESTILOS CSS PERSONALIZADOS - DISEÑO PROFESIONAL MODERNO
# ============================================================================

# ============================================================================
# ESTILOS CSS PERSONALIZADOS - SISTEMA PROFESIONAL MODERNO
# ============================================================================


st.markdown("""
<style>
    /* Fuentes con un toque más humano, cálido y editorial */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Playfair+Display:ital,wght@0,700;0,900;1,400&display=swap');

    :root {
        --u-ink: #101828;          /* Azul noche profundo para máxima legibilidad */
        --u-muted: #475467;        /* Gris azulado elegante para texto secundario */
        --u-paper: #ffffff;        /* Blanco puro para paneles super limpios */

        /* Paleta Brillante y Viva (Premium Academic) */
        --u-brand-bright: #0066ff;  /* Azul eléctrico vibrante */
        --u-emerald: #00c853;       /* Verde esmeralda brillante para éxitos y rutas */
        --u-gold: #ffb300;          /* Oro/Amarillo brillante para alertas y acentos */
        --u-coral: #ff3d00;         /* Coral brillante para errores o elementos críticos */

        --u-shadow: 0 20px 40px rgba(0, 102, 255, 0.07);
        --u-shadow-soft: 0 12px 30px rgba(16, 24, 40, 0.04);
    }

    /* Tipografía Humana */
    html, body, [class*="css"] { 
        font-family: 'Plus Jakarta Sans', sans-serif; 
    }

    /* Fondo Claro con Brillos Gradient y Energéticos */
    .stApp {
        background:
            radial-gradient(circle at 5% 10%, rgba(0, 102, 255, 0.15), transparent 30%),
            radial-gradient(circle at 90% 15%, rgba(0, 200, 83, 0.12), transparent 30%),
            radial-gradient(circle at 50% 80%, rgba(255, 179, 0, 0.08), transparent 35%),
            linear-gradient(135deg, #f4f7ff 0%, #f9fbf7 50%, #ffffff 100%);
        color: var(--u-ink);
    }

    /* Malla sutil de fondo */
    .stApp::before {
        content: "";
        position: fixed;
        inset: 0;
        pointer-events: none;
        background-image:
            linear-gradient(rgba(0,102,255,0.015) 1px, transparent 1px),
            linear-gradient(90deg, rgba(0,102,255,0.015) 1px, transparent 1px);
        background-size: 32px 32px;
        mask-image: linear-gradient(to bottom, rgba(0,0,0,0.6), transparent 80%);
    }

    .block-container {
        max-width: 1400px;
        padding: 3rem 2.5rem 4rem 2.5rem;
    }

    header[data-testid="stHeader"] {
        background: rgba(255, 255, 255, 0.8);
        backdrop-filter: blur(20px);
        border-bottom: 1px solid rgba(0, 102, 255, 0.08);
    }

    #MainMenu, footer { visibility: hidden; }

    /* Hero Tarjeta con Gradiente Luminoso y Humano */
    .uni-hero {
        position: relative;
        overflow: hidden;
        padding: 2.5rem 2.5rem;
        border-radius: 24px;
        border: 1px solid rgba(255,255,255,0.8);
        background: linear-gradient(135deg, #0052cc 0%, #0066ff 40%, #00b0ff 100%);
        box-shadow: 0 30px 60px rgba(0, 102, 255, 0.2);
        margin-bottom: 2rem;
    }

    .uni-hero::before {
        content: "";
        position: absolute;
        width: 320px;
        height: 320px;
        right: -60px;
        top: -100px;
        border-radius: 999px;
        background: radial-gradient(circle, rgba(0,200,83,0.3) 0%, transparent 70%);
    }

    .uni-kicker {
        display: inline-flex;
        color: #ffffff;
        background: rgba(255,255,255,0.18);
        backdrop-filter: blur(5px);
        border: 1px solid rgba(255,255,255,0.3);
        border-radius: 999px;
        padding: .4rem .9rem;
        font-size: .75rem;
        font-weight: 700;
        letter-spacing: .05em;
        text-transform: uppercase;
    }

    /* Título Serif elegante y humano */
    .uni-hero h1 {
        font-family: 'Playfair Display', serif;
        font-style: italic;
        color: #ffffff !important;
        font-size: clamp(2.2rem, 4.5vw, 3.6rem);
        line-height: 1.1;
        font-weight: 900;
        margin: 1.2rem 0 .8rem 0;
        text-shadow: 0 2px 10px rgba(0,40,120,0.15);
    }

    .uni-hero p {
        max-width: 850px;
        color: rgba(255,255,255,0.92) !important;
        font-size: 1.1rem;
        line-height: 1.65;
        margin: 0;
        font-weight: 500;
    }

    .uni-tags { display: flex; flex-wrap: wrap; gap: .6rem; margin-top: 1.5rem; }
    .uni-tag {
        color: #ffffff;
        background: rgba(255,255,255,0.12);
        border: 1px solid rgba(255,255,255,0.25);
        border-radius: 12px;
        padding: .45rem .8rem;
        font-size: .82rem;
        font-weight: 600;
    }

    /* Paneles limpios y brillantes */
    .uni-panel {
        border-radius: 20px;
        border: 1px solid rgba(0, 102, 255, 0.08);
        background: var(--u-paper);
        box-shadow: var(--u-shadow-soft);
        padding: 1.5rem;
        margin: 1rem 0;
    }
    .uni-panel strong { color: var(--u-brand-bright); }

    /* Encabezados del contenido */
    h1, h2, h3, h4 { color: var(--u-ink); font-weight: 800; }
    h1 { font-family: 'Playfair Display', serif; font-size: 2.5rem; }

    h2 {
        display: flex;
        align-items: center;
        gap: .7rem;
        font-size: 1.6rem;
        margin-top: 2.5rem;
        margin-bottom: 1rem;
        padding: .6rem 1rem;
        border-radius: 14px;
        border: 1px solid rgba(0, 102, 255, 0.05);
        background: linear-gradient(90deg, #ffffff, #f4f7ff);
        box-shadow: 0 4px 15px rgba(0, 102, 255, 0.02);
    }
    h2::before {
        content: "";
        width: 6px;
        height: 24px;
        border-radius: 99px;
        background: linear-gradient(180deg, var(--u-brand-bright), var(--u-emerald));
        flex: 0 0 auto;
    }

    h3 { font-size: 1.25rem; font-weight: 700; }
    p, li, label, span { color: var(--u-muted); font-weight: 500; }
    .stMarkdown { line-height: 1.7; }

    /* Sidebar Humana y Clara */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f4f7ff 100%);
        border-right: 1px solid rgba(0, 102, 255, 0.08);
        box-shadow: 10px 0 40px rgba(0, 102, 255, 0.03);
    }
    section[data-testid="stSidebar"] > div { padding: 2rem 1.2rem; }
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 { background: transparent !important; border: 0 !important; box-shadow: none !important; padding-left: 0 !important; color: var(--u-ink) !important;}
    section[data-testid="stSidebar"] h2::before { display: none; }
    section[data-testid="stSidebar"] label span { color: var(--u-ink) !important; }

    /* Inputs y Selectores */
    div[data-baseweb="input"] input,
    div[data-baseweb="select"] > div,
    div[data-baseweb="textarea"] textarea {
        background: #ffffff !important;
        border: 1px solid #d0d5dd !important;
        border-radius: 12px !important;
        color: var(--u-ink) !important;
        font-weight: 600;
        box-shadow: 0 1px 2px rgba(16, 24, 40, 0.05);
        transition: all .2s ease;
    }
    div[data-baseweb="input"] input:focus,
    div[data-baseweb="textarea"] textarea:focus {
        border-color: var(--u-brand-bright) !important;
        box-shadow: 0 0 0 4px rgba(0, 102, 255, 0.12) !important;
    }

    /* Botón Vibrante con Brillo Inteligente */
    .stButton > button {
        width: 100%;
        min-height: 46px;
        border: 0;
        border-radius: 12px;
        font-size: .95rem;
        font-weight: 700;
        color: #ffffff;
        background: linear-gradient(135deg, #0066ff 0%, #0052cc 100%);
        box-shadow: 0 8px 20px rgba(0, 102, 255, 0.25), inset 0 1px 0 rgba(255,255,255,0.2);
        transition: all .2s ease;
    }
    .stButton > button:hover { 
        transform: translateY(-1px); 
        box-shadow: 0 12px 26px rgba(0, 102, 255, 0.35);
        background: linear-gradient(135deg, #1a75ff 0%, #0052cc 100%);
    }
    .stButton > button:active { transform: translateY(1px); }

    /* Métricas Brillantes */
    div[data-testid="stMetric"] {
        padding: 1.2rem;
        border-radius: 18px;
        border: 1px solid rgba(0, 102, 255, 0.06);
        background: #ffffff;
        box-shadow: var(--u-shadow-soft);
    }
    div[data-testid="stMetric"]::before {
        content: "";
        position: absolute;
        inset: 0 auto 0 0;
        width: 4px;
        background: var(--u-brand-bright);
    }
    div[data-testid="stMetric"] label { color: var(--u-muted) !important; font-weight: 700 !important; text-transform: uppercase; letter-spacing: 0.02em; }
    div[data-testid="stMetricValue"] { color: var(--u-brand-bright) !important; font-weight: 800 !important; }
    div[data-testid="stMetricDelta"] { color: var(--u-emerald) !important; font-weight: 700; }

    /* Alertas con colores puros y vivos */
    div[data-testid="stAlert"] { border-radius: 14px; border: 1px solid transparent; }
    .stSuccess { background: #e6f9ed; border-color: #00c853; color: #006622; }
    .stError   { background: #ffebee; border-color: #ff3d00; color: #991400; }
    .stWarning { background: #fff8e1; border-color: #ffb300; color: #805900; }
    .stInfo    { background: #e3f2fd; border-color: #0066ff; color: #003399; }

    /* Tablas y DataFrames */
    div[data-testid="stDataFrame"] { border-radius: 16px; border: 1px solid #eaecf0; box-shadow: var(--u-shadow-soft); }
    .dataframe th { background: #f4f7ff; color: var(--u-ink) !important; font-weight: 700; padding: 12px; }
    .dataframe td { padding: 10px; color: var(--u-muted); }
    .dataframe tbody tr:hover { background-color: #f9faff; }

    /* Barras de progreso */
    div[data-testid="stProgress"] > div > div { background: linear-gradient(90deg, var(--u-brand-bright), var(--u-emerald)); }

    /* Bloques de código */
    code { background: #f4f7ff !important; color: var(--u-brand-bright) !important; border-radius: 6px; padding: .2rem .4rem; }

    @media (max-width: 900px) {
        .block-container { padding: 1.5rem 1rem; }
        .uni-hero { padding: 1.5rem; border-radius: 16px; }
    }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# COMPONENTES VISUALES UNIVERSITARIOS
# ---------------------------------------------------------------------------

# ============================================================================
# ESTILOS CSS PERSONALIZADOS - TEMA VERDE RESIDUOS / CAMIONES
# ============================================================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700;900&display=swap');

    :root {
        /* PALETA DEL PROYECTO */
        --u-green-900: #357C29;
        --u-green-800: #488F3A;
        --u-green-700: #5BA24B;
        --u-green-600: #6EB55D;
        --u-green-500: #81C86E;

        /* TEXTO Y FONDOS */
        --u-ink: #1f2933;
        --u-text: #334155;
        --u-muted: #64748b;
        --u-bg-main: #f4f8f2;
        --u-paper: #ffffff;

        /* APOYO */
        --u-yellow: #f2b705;
        --u-yellow-soft: #fff7db;
        --u-asphalt: #2b3137;
        --u-border: #d8e6d3;

        --u-success: #357C29;
        --u-warning: #f59e0b;
        --u-error: #b91c1c;
        --u-info: #2563eb;

        --u-shadow: 0 14px 30px rgba(31, 41, 51, 0.10);
        --u-shadow-soft: 0 8px 22px rgba(31, 41, 51, 0.07);
    }

    html, body, [class*="css"] {
        font-family: 'Roboto', sans-serif !important;
        color: var(--u-text);
    }

    p, li, label, span {
        color: var(--u-text);
        font-weight: 400;
    }

    strong {
        color: var(--u-green-900);
        font-weight: 800;
    }

    .stMarkdown {
        line-height: 1.7;
    }

    /* ============================================================
       FONDO GENERAL
    ============================================================ */
    .stApp {
        background-color: var(--u-bg-main);
        background-image:
            radial-gradient(circle at 5% 8%, rgba(53, 124, 41, 0.14), transparent 32%),
            radial-gradient(circle at 95% 10%, rgba(129, 200, 110, 0.20), transparent 30%),
            radial-gradient(circle at 50% 90%, rgba(242, 183, 5, 0.08), transparent 34%),
            linear-gradient(135deg, #f4f8f2 0%, #ffffff 55%, #eef7ea 100%);
        color: var(--u-ink);
    }

    .block-container {
        max-width: 1400px;
        padding: 3rem 2.5rem 4rem 2.5rem;
    }

    header[data-testid="stHeader"] {
        background: rgba(244, 248, 242, 0.88);
        backdrop-filter: blur(16px);
        border-bottom: 1px solid var(--u-border);
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    /* ============================================================
       HERO / PORTADA
    ============================================================ */
    .uni-hero {
        position: relative;
        overflow: hidden;
        padding: 2.6rem;
        border-radius: 24px;
        background: linear-gradient(135deg, #357C29 0%, #488F3A 45%, #6EB55D 100%);
        box-shadow: 0 24px 48px rgba(53, 124, 41, 0.28);
        border-left: 8px solid var(--u-yellow);
        margin-bottom: 2rem;
    }

    .uni-hero::before {
        content: "";
        position: absolute;
        width: 340px;
        height: 340px;
        right: -90px;
        top: -110px;
        border-radius: 999px;
        background: radial-gradient(circle, rgba(255, 255, 255, 0.22) 0%, transparent 68%);
    }

    .uni-hero::after {
        content: "♻";
        position: absolute;
        right: 2rem;
        bottom: -3rem;
        font-size: 9rem;
        font-weight: 900;
        color: rgba(255, 255, 255, 0.11);
        transform: rotate(-12deg);
    }

    .uni-kicker {
        display: inline-flex;
        color: #1f2933;
        background: var(--u-yellow);
        border-radius: 999px;
        padding: .45rem .9rem;
        font-size: .76rem;
        font-weight: 900;
        letter-spacing: .06em;
        text-transform: uppercase;
        box-shadow: 0 8px 18px rgba(0, 0, 0, 0.12);
    }

    .uni-hero h1 {
        color: #ffffff !important;
        font-size: clamp(2rem, 4vw, 3.3rem);
        line-height: 1.12;
        font-weight: 900;
        letter-spacing: -0.04em;
        margin: 1.15rem 0 .8rem 0;
        max-width: 980px;
        text-shadow: 0 3px 12px rgba(0, 0, 0, 0.22);
    }

    .uni-hero p {
        max-width: 900px;
        color: #f8fff5 !important;
        font-size: 1.08rem;
        line-height: 1.65;
        margin: 0;
        font-weight: 500;
    }

    .uni-hero strong {
        color: #fff3b0 !important;
        font-weight: 900;
    }

    .uni-tags {
        display: flex;
        flex-wrap: wrap;
        gap: .65rem;
        margin-top: 1.5rem;
        position: relative;
        z-index: 2;
    }

    .uni-tag {
        color: #ffffff;
        background: rgba(255, 255, 255, 0.15);
        border: 1px solid rgba(255, 255, 255, 0.28);
        border-radius: 12px;
        padding: .48rem .82rem;
        font-size: .84rem;
        font-weight: 700;
        backdrop-filter: blur(8px);
    }

    /* ============================================================
       PANEL INTRODUCTORIO
    ============================================================ */
    .uni-panel {
        border-radius: 20px;
        border: 1px solid var(--u-border);
        background: rgba(255, 255, 255, 0.96);
        box-shadow: var(--u-shadow-soft);
        padding: 1.45rem 1.55rem;
        margin: 1rem 0 1.5rem 0;
        border-left: 6px solid var(--u-green-800);
    }

    .uni-panel strong {
        color: var(--u-green-900);
        font-weight: 900;
    }

    /* ============================================================
       TÍTULOS
    ============================================================ */
    h1, h2, h3, h4 {
        color: var(--u-ink) !important;
        letter-spacing: -0.025em;
        font-weight: 900;
    }

    h2 {
        display: flex;
        align-items: center;
        gap: .7rem;
        font-size: 1.55rem;
        margin-top: 2.3rem;
        margin-bottom: 1rem;
        padding: .72rem 1rem;
        border-radius: 15px;
        border: 1px solid var(--u-border);
        background: linear-gradient(90deg, #ffffff 0%, #edf7ea 100%);
        box-shadow: var(--u-shadow-soft);
    }

    h2::before {
        content: "";
        width: 7px;
        height: 26px;
        border-radius: 999px;
        background: linear-gradient(180deg, #357C29, #81C86E);
        flex: 0 0 auto;
    }

    h3 {
        color: var(--u-green-900) !important;
        font-size: 1.22rem;
        font-weight: 900;
    }

    hr {
        border: none;
        height: 1px;
        background: var(--u-border);
        margin: 2rem 0;
    }

    /* ============================================================
       SIDEBAR / NAV
    ============================================================ */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #357C29 0%, #488F3A 58%, #2f6f25 100%);
        border-right: 1px solid rgba(255, 255, 255, 0.15);
        box-shadow: 10px 0 34px rgba(53, 124, 41, 0.22);
    }

    section[data-testid="stSidebar"] > div {
        padding: 2rem 1.15rem;
    }

    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] label span,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span {
        color: #f8fafc !important;
        font-weight: 500 !important;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #ffffff !important;
        background: transparent !important;
        border: 0 !important;
        box-shadow: none !important;
        padding-left: 0 !important;
    }

    section[data-testid="stSidebar"] h2::before {
        display: none;
    }

    section[data-testid="stSidebar"] hr {
        background: rgba(255, 255, 255, 0.25);
    }

    /* ============================================================
       INPUTS Y SELECTS
    ============================================================ */
    div[data-baseweb="input"] input,
    div[data-baseweb="select"] > div,
    div[data-baseweb="textarea"] textarea {
        background: #ffffff !important;
        border: 1px solid #c8dcbc !important;
        border-radius: 12px !important;
        color: var(--u-ink) !important;
        font-weight: 600 !important;
        box-shadow: 0 1px 2px rgba(31, 41, 51, 0.06);
        transition: all .2s ease;
    }

    div[data-baseweb="input"] input:focus,
    div[data-baseweb="textarea"] textarea:focus {
        border-color: var(--u-green-800) !important;
        box-shadow: 0 0 0 4px rgba(72, 143, 58, 0.18) !important;
    }

    div[data-baseweb="select"] span {
        color: var(--u-ink) !important;
        font-weight: 600 !important;
    }

    section[data-testid="stSidebar"] div[data-baseweb="input"] input,
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div,
    section[data-testid="stSidebar"] div[data-baseweb="textarea"] textarea {
        background: rgba(255, 255, 255, 0.96) !important;
        border: 1px solid rgba(255, 255, 255, 0.42) !important;
        color: #1f2933 !important;
    }

    section[data-testid="stSidebar"] div[data-baseweb="select"] span,
    section[data-testid="stSidebar"] div[data-baseweb="input"] input {
        color: #1f2933 !important;
    }

    section[data-testid="stSidebar"] small {
        color: rgba(255, 255, 255, 0.85) !important;
    }

    /* ============================================================
       FILE UPLOADER
    ============================================================ */
    section[data-testid="stFileUploader"] {
        background: rgba(255, 255, 255, 0.96);
        border: 1px dashed var(--u-green-800);
        border-radius: 14px;
        padding: .75rem;
    }

    section[data-testid="stFileUploader"] * {
        color: var(--u-ink) !important;
    }

    /* ============================================================
       BOTONES
    ============================================================ */
    .stButton > button {
        width: 100%;
        min-height: 46px;
        border: 0;
        border-radius: 12px;
        font-size: .96rem;
        font-weight: 900;
        color: #ffffff;
        background: linear-gradient(135deg, #488F3A 0%, #357C29 100%);
        box-shadow:
            0 10px 22px rgba(53, 124, 41, 0.30),
            inset 0 1px 0 rgba(255, 255, 255, 0.18);
        transition: all .2s ease;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        background: linear-gradient(135deg, #5BA24B 0%, #357C29 100%);
        box-shadow: 0 14px 28px rgba(53, 124, 41, 0.38);
    }

    .stButton > button:active {
        transform: translateY(1px);
    }

    .stDownloadButton > button {
        width: 100%;
        min-height: 44px;
        border-radius: 12px;
        border: 1px solid #b77900;
        background: linear-gradient(135deg, #f2b705 0%, #facc15 100%);
        color: #1f2933 !important;
        font-weight: 900;
        box-shadow: 0 8px 18px rgba(242, 183, 5, 0.25);
    }

    /* ============================================================
       MÉTRICAS
    ============================================================ */
    div[data-testid="stMetric"] {
        position: relative;
        overflow: hidden;
        padding: 1.25rem;
        border-radius: 18px;
        border: 1px solid var(--u-border);
        background: rgba(255, 255, 255, 0.97);
        box-shadow: var(--u-shadow-soft);
        transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
    }

    div[data-testid="stMetric"]::before {
        content: "";
        position: absolute;
        inset: 0 auto 0 0;
        width: 5px;
        background: linear-gradient(180deg, #357C29, #81C86E);
    }

    div[data-testid="stMetric"]::after {
        content: "";
        position: absolute;
        right: -36px;
        top: -36px;
        width: 90px;
        height: 90px;
        border-radius: 999px;
        background: rgba(91, 162, 75, 0.10);
    }

    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: #b6d5aa;
        box-shadow: var(--u-shadow);
    }

    div[data-testid="stMetric"] label {
        color: var(--u-muted) !important;
        font-size: .82rem !important;
        font-weight: 900 !important;
        text-transform: uppercase;
        letter-spacing: .035em;
    }

    div[data-testid="stMetricValue"] {
        color: var(--u-green-900) !important;
        font-size: 1.75rem !important;
        font-weight: 900 !important;
        letter-spacing: -0.04em;
    }

    div[data-testid="stMetricDelta"] {
        color: var(--u-success) !important;
        font-weight: 900 !important;
    }

    /* ============================================================
       EXPANDERS
    ============================================================ */
    div[data-testid="stExpander"] {
        border-radius: 16px;
        border: 1px solid var(--u-border);
        background: rgba(255, 255, 255, 0.97);
        box-shadow: var(--u-shadow-soft);
        overflow: hidden;
    }

    .streamlit-expanderHeader {
        color: var(--u-ink) !important;
        font-weight: 900 !important;
        background: linear-gradient(90deg, #ffffff, #edf7ea) !important;
    }

    .streamlit-expanderContent {
        background: #ffffff !important;
    }

    /* ============================================================
       TABLAS Y DATAFRAMES
    ============================================================ */
    div[data-testid="stDataFrame"],
    .dataframe {
        border-radius: 16px;
        border: 1px solid var(--u-border);
        overflow: hidden;
        box-shadow: var(--u-shadow-soft);
    }

    .dataframe th {
        background: linear-gradient(90deg, #e8f3e2, #f7fbf5);
        color: var(--u-ink) !important;
        font-weight: 900;
        padding: 12px;
        border-bottom: 2px solid var(--u-border);
    }

    .dataframe td {
        padding: 10px;
        color: var(--u-text);
        border-bottom: 1px solid var(--u-border);
    }

    .dataframe tbody tr:hover {
        background-color: #f5faf3;
    }

    /* ============================================================
       ALERTAS
    ============================================================ */
    div[data-testid="stAlert"] {
        border-radius: 14px;
        border: 1px solid transparent;
        box-shadow: var(--u-shadow-soft);
    }

    .stSuccess {
        background-color: #ecfdf3 !important;
        color: #14532d !important;
        border-color: #86efac !important;
    }

    .stError {
        background-color: #fef2f2 !important;
        color: #7f1d1d !important;
        border-color: #fecaca !important;
    }

    .stWarning {
        background-color: #fffbeb !important;
        color: #78350f !important;
        border-color: #fde68a !important;
    }

    .stInfo {
        background-color: #eff6ff !important;
        color: #1e3a8a !important;
        border-color: #bfdbfe !important;
    }

    .stSuccess *,
    .stError *,
    .stWarning *,
    .stInfo * {
        font-weight: 600;
    }

    section[data-testid="stSidebar"] .stSuccess,
    section[data-testid="stSidebar"] .stError,
    section[data-testid="stSidebar"] .stWarning,
    section[data-testid="stSidebar"] .stInfo {
        background: rgba(255, 255, 255, 0.12) !important;
        border: 1px solid rgba(255, 255, 255, 0.22) !important;
    }

    section[data-testid="stSidebar"] .stSuccess *,
    section[data-testid="stSidebar"] .stError *,
    section[data-testid="stSidebar"] .stWarning *,
    section[data-testid="stSidebar"] .stInfo * {
        color: #ffffff !important;
    }

    /* ============================================================
       PROGRESS, CÓDIGO Y MAPAS
    ============================================================ */
    div[data-testid="stProgress"] > div > div {
        background: linear-gradient(90deg, #357C29, #81C86E);
    }

    code {
        background: #edf7ea !important;
        color: var(--u-green-900) !important;
        border-radius: 6px;
        padding: .2rem .4rem;
        font-weight: 700;
    }

    pre {
        background: #1f2933 !important;
        color: #f8fafc !important;
        border-radius: 14px !important;
        border: 1px solid #374151 !important;
    }

    iframe {
        border-radius: 16px !important;
        border: 1px solid var(--u-border) !important;
        box-shadow: var(--u-shadow-soft);
        background: #ffffff;
    }

    /* ============================================================
       RESPONSIVE
    ============================================================ */
    @media (max-width: 900px) {
        .block-container {
            padding: 1.5rem 1rem 3rem 1rem;
        }

        .uni-hero {
            padding: 1.6rem;
            border-radius: 18px;
        }

        .uni-hero h1 {
            font-size: 2rem;
        }

        h2 {
            font-size: 1.25rem;
            padding: .65rem .85rem;
        }

        div[data-testid="stMetricValue"] {
            font-size: 1.45rem !important;
        }
    }
</style>
""", unsafe_allow_html=True)




def mostrar_portada_universitaria():
    """Portada visual. Solo mejora presentacion; no modifica la logica."""
    st.markdown(
        f"""
        <div class="uni-hero">
            <div class="uni-kicker">UNASAM · Investigación aplicada · Optimización combinatoria</div>
            <h1>{NOMBRE_PROYECTO}</h1>
            <p>
                Sistema académico para la planificación de rutas de recolección de residuos sólidos
                mediante OpenStreetMap, NetworkX y Búsqueda Tabú, aplicado al distrito de
                <strong style="color:#fffdf4;">{DISTRITO}, {PROVINCIA} - {REGION}</strong>.
            </p>
            <div class="uni-tags">
                <span class="uni-tag"> Gestión municipal</span>
                <span class="uni-tag"> Rutas óptimas</span>
                <span class="uni-tag"> Análisis geoespacial</span>
                <span class="uni-tag"> Residuos sólidos</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def mostrar_panel_introductorio():
    """Panel descriptivo inicial. No altera variables ni calculos."""
    st.markdown(
        """
        <div class="uni-panel">
            <strong>Propósito del sistema:</strong> evaluar la distribución de puntos de recolección,
            dividir rutas según la flota disponible, calcular distancias por red vial o aproximación,
            ejecutar la metaheurística de Búsqueda Tabú y presentar resultados comparativos para
            la toma de decisiones operativas.
        </div>
        """,
        unsafe_allow_html=True
    )


def mostrar_sidebar_institucional():
    """Encabezado visual del panel lateral. No cambia controles ni parametros."""
    st.sidebar.markdown(
        """
        <div style="padding:1rem 1rem 1.05rem 1rem;border-radius:22px;
                    background:rgba(255,255,248,.08);border:1px solid rgba(255,255,255,.14);
                    margin-bottom:1rem;">
            <div style="font-size:.78rem;font-weight:900;letter-spacing:.06em;color:#d8c9aa;
                        text-transform:uppercase;margin-bottom:.4rem;">Panel de control</div>
            <div style="font-size:1.1rem;font-weight:900;color:#fffdf4;line-height:1.25;">
                Parámetros de simulación y operación
            </div>
            <div style="font-size:.84rem;color:rgba(255,253,244,.70);line-height:1.55;margin-top:.45rem;">
                Ajusta la flota, restricciones, turnos y modo de distancia sin modificar la lógica del algoritmo.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

# ---------------------------------------------------------------------------
# FUNCIONES AUXILIARES
# ---------------------------------------------------------------------------

def generar_mapa_puntos_iniciales(puntos, archivo_salida="outputs/mapa_puntos_iniciales.html"):
    """
    Genera un mapa interactivo con todos los puntos de recoleccion y el deposito.
    Se ejecuta antes de la optimizacion para visualizar la distribucion geografica.
    """
    _asegurar_carpeta_salida(archivo_salida)

    lat_centro = puntos["latitud"].mean()
    lon_centro = puntos["longitud"].mean()

    mapa = folium.Map(
        location=[lat_centro, lon_centro],
        zoom_start=14,
        control_scale=True
    )

    deposito = puntos[puntos["tipo"] == "deposito"]
    puntos_recoleccion = puntos[puntos["tipo"] != "deposito"]

    for _, punto in deposito.iterrows():
        folium.Marker(
            location=[punto["latitud"], punto["longitud"]],
            popup=f"<b>{punto['nombre']}</b><br>Tipo: {punto['tipo']}<br>DEPOSITO PRINCIPAL",
            tooltip=f"{punto['nombre']} (DEPOSITO)",
            icon=folium.Icon(color="red", icon="home", prefix="fa")
        ).add_to(mapa)

    for _, punto in puntos_recoleccion.iterrows():
        color_map = {
            "punto_basura": "darkred",
            "sector": "blue",
            "referencia": "green",
            "recicladora": "purple"
        }
        color = color_map.get(punto["tipo"], "orange")

        demanda = punto.get("demanda_estimada_m3", 0)
        popup_text = f"{punto['nombre']}<br>Tipo: {punto['tipo']}<br>Demanda: {demanda} m3"

        if "sector" in punto and pd.notna(punto["sector"]):
            popup_text += f"<br>Sector: {punto['sector']}"

        if "prioridad" in punto and pd.notna(punto["prioridad"]):
            popup_text += f"<br>Prioridad: {punto['prioridad']}"

        folium.Marker(
            location=[punto["latitud"], punto["longitud"]],
            popup=popup_text,
            tooltip=f"{punto['nombre']} ({punto['tipo']})",
            icon=folium.Icon(color=color, icon="trash", prefix="fa")
        ).add_to(mapa)

    for _, punto in puntos_recoleccion.iterrows():
        demanda = punto.get("demanda_estimada_m3", 0)
        radio = min(50 + (demanda * 20), 300)
        folium.Circle(
            location=[punto["latitud"], punto["longitud"]],
            radius=radio,
            color="blue",
            fill=True,
            fill_opacity=0.1,
            weight=1,
            popup=f"Area de influencia: {radio}m"
        ).add_to(mapa)

    heat_data = [[row["latitud"], row["longitud"]] for _, row in puntos_recoleccion.iterrows()]
    HeatMap(heat_data, min_opacity=0.3, radius=15, blur=10).add_to(mapa)

    folium.LayerControl().add_to(mapa)

    legend_html = '''
    <div style="position: fixed; bottom: 50px; right: 50px; z-index: 1000; background-color: white; padding: 10px; border-radius: 5px; border: 1px solid gray; font-size: 12px;">
        <b>Leyenda</b><br>
        <span style="color:red;">●</span> Deposito<br>
        <span style="color:darkred;">●</span> Punto de basura<br>
        <span style="color:blue;">●</span> Sector<br>
        <span style="color:green;">●</span> Referencia<br>
        <span style="color:purple;">●</span> Recicladora<br>
        <span style="color:blue;">○</span> Area de influencia
    </div>
    '''
    mapa.get_root().html.add_child(folium.Element(legend_html))

    mapa.save(archivo_salida)
    return archivo_salida, mapa


def generar_mapa_solo_ruta(puntos, ruta, nombre_ruta, archivo_salida, grafo=None, color="blue", distancia_km=None):
    """
    Genera un mapa interactivo con una sola ruta (inicial o optimizada).
    Util para comparar antes/despues.
    """
    _asegurar_carpeta_salida(archivo_salida)

    lat_centro = puntos["latitud"].mean()
    lon_centro = puntos["longitud"].mean()

    mapa = folium.Map(location=[lat_centro, lon_centro], zoom_start=13, control_scale=True)

    for _, punto in puntos.iterrows():
        color_marker = "red" if punto["tipo"] == "deposito" else "blue"
        folium.Marker(
            location=[punto["latitud"], punto["longitud"]],
            popup=f"{punto['nombre']} ({punto['tipo']})",
            tooltip=punto["nombre"],
            icon=folium.Icon(color=color_marker)
        ).add_to(mapa)

    if grafo is not None:
        from src.visualizacion import obtener_coordenadas_ruta_osm
        coordenadas = obtener_coordenadas_ruta_osm(grafo, puntos, ruta)
    else:
        coordenadas = [[puntos.loc[idx, "latitud"], puntos.loc[idx, "longitud"]] for idx in ruta]

    folium.PolyLine(
        coordenadas,
        color=color,
        weight=5,
        opacity=0.9,
        tooltip=nombre_ruta
    ).add_to(mapa)

    for orden, idx in enumerate(ruta):
        punto = puntos.loc[idx]
        folium.Marker(
            location=[punto["latitud"], punto["longitud"]],
            icon=folium.DivIcon(
                icon_size=(30, 30),
                icon_anchor=(15, 15),
                html=f'<div style="background-color:white;border:2px solid {color};border-radius:50%;width:24px;height:24px;text-align:center;font-weight:bold;font-size:12px;line-height:20px;">{orden}</div>'
            )
        ).add_to(mapa)

    distancia_texto = f" - Distancia: {distancia_km:.2f} km" if distancia_km is not None else ""
    titulo_html = f'''
    <div style="position: fixed; top: 10px; left: 50px; z-index: 1000; background-color: white; padding: 8px 15px; border-radius: 8px; border: 2px solid {color}; font-weight: bold;">
        {nombre_ruta}{distancia_texto}
    </div>
    '''
    mapa.get_root().html.add_child(folium.Element(titulo_html))

    mapa.save(archivo_salida)
    return archivo_salida, mapa


# ---------------------------------------------------------------------------
# FUNCIONES CACHEADAS
# ---------------------------------------------------------------------------

@st.cache_data(show_spinner=False)
def dividir_puntos_cacheado(puntos_serializado, cantidad_rutas):
    from io import StringIO
    puntos = pd.read_csv(StringIO(puntos_serializado))
    return dividir_puntos_por_rutas(puntos, cantidad_rutas)


@st.cache_resource(show_spinner=False)
def descargar_grafo_cacheado(puntos_serializado):
    from io import StringIO
    puntos = pd.read_csv(StringIO(puntos_serializado))
    grafo = descargar_grafo_desde_puntos(puntos)
    grafo = aplicar_restricciones_viales(grafo)
    grafo = aplicar_restricciones_por_coordenadas(grafo)
    return grafo


# ---------------------------------------------------------------------------
# CARGA Y VALIDACION
# ---------------------------------------------------------------------------

def cargar_puntos():
    archivo_subido = st.sidebar.file_uploader(
        "Cargar archivo CSV de puntos",
        type=["csv"]
    )

    if archivo_subido is not None:
        puntos = pd.read_csv(archivo_subido)
        st.sidebar.success("Archivo CSV cargado correctamente.")
    else:
        puntos = pd.read_csv("data/puntos_recoleccion.csv")
        st.sidebar.info("Usando archivo por defecto: data/puntos_recoleccion.csv")

    return puntos


def validar_puntos(puntos):
    columnas_requeridas = ["id", "nombre", "latitud", "longitud", "tipo"]

    for columna in columnas_requeridas:
        if columna not in puntos.columns:
            st.error(f"Falta la columna obligatoria: {columna}")
            st.stop()

    if puntos.empty:
        st.error("El archivo CSV no contiene puntos.")
        st.stop()

    if not (puntos["tipo"] == "deposito").any():
        st.error("Debe existir al menos un punto con tipo 'deposito'.")
        st.stop()

    if "demanda_estimada_m3" in puntos.columns:
        puntos["demanda_estimada_m3"] = pd.to_numeric(
            puntos["demanda_estimada_m3"],
            errors="coerce"
        ).fillna(0)
    else:
        puntos["demanda_estimada_m3"] = 0

    cantidad_depositos = len(puntos[puntos["tipo"] == "deposito"])

    if cantidad_depositos > 1:
        st.warning(
            "Se detecto mas de un deposito. Por ahora el sistema usara el primero."
        )


# ---------------------------------------------------------------------------
# CALCULOS AUXILIARES
# ---------------------------------------------------------------------------

def calcular_capacidad_total_flota(
        vehiculos_antiguos,
        vehiculos_nuevos,
        vehiculos_fuera_servicio,
        capacidad_antiguos,
        capacidad_nuevos
):
    capacidad_total_antiguos = vehiculos_antiguos * capacidad_antiguos
    capacidad_total_nuevos = vehiculos_nuevos * capacidad_nuevos
    capacidad_total = capacidad_total_antiguos + capacidad_total_nuevos

    total_vehiculos = vehiculos_antiguos + vehiculos_nuevos

    if total_vehiculos > 0 and vehiculos_fuera_servicio > 0:
        capacidad_promedio = capacidad_total / total_vehiculos
        capacidad_total -= vehiculos_fuera_servicio * capacidad_promedio

    return max(0, capacidad_total)


def asignar_vehiculos_por_demanda(rutas_divididas, vehiculos_nuevos):
    demandas = [
        (i, puntos_ruta["demanda_estimada_m3"].sum())
        for i, puntos_ruta in enumerate(rutas_divididas)
    ]

    demandas.sort(key=lambda x: x[1], reverse=True)

    asignacion = {}
    for posicion, (indice_ruta, _) in enumerate(demandas):
        asignacion[indice_ruta] = "Nuevo" if posicion < vehiculos_nuevos else "Antiguo"

    return asignacion


# ---------------------------------------------------------------------------
# APLICACION PRINCIPAL
# ---------------------------------------------------------------------------

def main():
    mostrar_portada_universitaria()
    mostrar_panel_introductorio()

    with st.expander("📄 Formato requerido del archivo CSV"):
        st.markdown(
            """
            El archivo CSV debe tener las siguientes columnas:

            | id | nombre | latitud | longitud | tipo |
            |---|---|---|---|---|
            | 0 | Planta Pongor | -9.5270 | -77.5700 | deposito |
            | 1 | Punto 1 | -9.5220 | -77.5290 | punto_basura |

            Tipos recomendados: deposito, punto_basura, sector, referencia, recicladora
            """
        )

    st.markdown(
        """
        Este sistema permite optimizar rutas de recolección de residuos sólidos
        utilizando OpenStreetMap, NetworkX y el algoritmo de Búsqueda Tabú.
        """
    )

    # Sidebar
    mostrar_sidebar_institucional()
    st.sidebar.header("Configuración del sistema")

    iteraciones = st.sidebar.number_input(
        "Iteraciones de Búsqueda Tabú",
        min_value=10, max_value=1000, value=ITERACIONES_TABU, step=10
    )

    tamano_lista_tabu = st.sidebar.number_input(
        "Tamaño de lista tabú",
        min_value=2, max_value=50, value=TAMANO_LISTA_TABU, step=1
    )

    vehiculos_antiguos = st.sidebar.number_input(
        "Vehículos antiguos",
        min_value=0, max_value=20, value=VEHICULOS_ANTIGUOS, step=1
    )

    vehiculos_nuevos = st.sidebar.number_input(
        "Vehículos nuevos",
        min_value=0, max_value=20, value=VEHICULOS_NUEVOS, step=1
    )

    vehiculos_fuera_servicio = st.sidebar.number_input(
        "Vehículos fuera de servicio",
        min_value=0, max_value=20, value=VEHICULOS_FUERA_SERVICIO, step=1
    )

    capacidad_vehiculos_nuevos = st.sidebar.number_input(
        "Capacidad vehículo nuevo (m³)",
        min_value=1, max_value=30, value=CAPACIDAD_VEHICULOS_NUEVOS, step=1
    )

    capacidad_vehiculos_antiguos = st.sidebar.number_input(
        "Capacidad vehículo antiguo (m³)",
        min_value=1, max_value=30, value=CAPACIDAD_VEHICULOS_ANTIGUOS, step=1
    )

    vehiculos_disponibles = max(
        0, vehiculos_antiguos + vehiculos_nuevos - vehiculos_fuera_servicio
    )

    capacidad_total_flota = calcular_capacidad_total_flota(
        vehiculos_antiguos=vehiculos_antiguos,
        vehiculos_nuevos=vehiculos_nuevos,
        vehiculos_fuera_servicio=vehiculos_fuera_servicio,
        capacidad_antiguos=capacidad_vehiculos_antiguos,
        capacidad_nuevos=capacidad_vehiculos_nuevos
    )

    if vehiculos_disponibles <= 0:
        st.sidebar.error("No hay vehiculos disponibles para realizar la recoleccion.")
    else:
        st.sidebar.success(f"Vehículos disponibles: {vehiculos_disponibles}")

    cantidad_rutas = st.sidebar.number_input(
        "Cantidad de rutas / vehículos a utilizar",
        min_value=1, max_value=max(1, vehiculos_disponibles), value=1, step=1
    )

    turno = st.sidebar.selectbox(
        "Turno", ["manana", "noche"],
        index=0 if TURNO == "manana" else 1
    )

    tiempo_maximo_ruta = st.sidebar.number_input(
        "Tiempo máximo de ruta en horas",
        min_value=1, max_value=8, value=TIEMPO_MAXIMO_RUTA_HORAS, step=1
    )

    velocidad_promedio_kmh = st.sidebar.number_input(
        "Velocidad promedio del vehículo (km/h)",
        min_value=5, max_value=40, value=15, step=5
    )

    tiempo_servicio_por_punto_min = st.sidebar.number_input(
        "Tiempo de servicio por punto (min)",
        min_value=1, max_value=30, value=5, step=1
    )

    lunes_doble_recorrido = st.sidebar.checkbox(
        "Lunes doble recorrido",
        value=LUNES_DOBLE_RECORRIDO,
        help="Si esta activo, se duplica la distancia y el tiempo."
    )

    modo_distancia = st.sidebar.selectbox(
        "Modo de cálculo de distancias",
        ["Red vial OpenStreetMap", "Distancia aproximada"]
    )

    mostrar_diagnostico = st.sidebar.checkbox(
        "Mostrar diagnóstico técnico",
        value=False,
        help="Util para depurar problemas de mapeo o conectividad."
    )

    # Carga de datos
    puntos = cargar_puntos()
    validar_puntos(puntos)

    puntos_csv = puntos.to_csv(index=False)
    cantidad_puntos_recoleccion = len(puntos[puntos["tipo"] != "deposito"])

    if cantidad_rutas == 1 and cantidad_puntos_recoleccion > 15:
        st.warning(
            "Hay muchos puntos para una sola ruta. "
            "Se recomienda usar mas vehiculos o dividir por sectores."
        )

    st.header("1. Puntos de recolección cargados")
    st.dataframe(puntos)

    # Mapa de puntos iniciales
    st.header("1.5 Mapa de ubicación de puntos")
    st.markdown("Visualización geográfica de todos los puntos de recolección y el depósito.")

    with st.spinner("Generando mapa de ubicacion de puntos..."):
        archivo_mapa_inicial, _ = generar_mapa_puntos_iniciales(
            puntos,
            archivo_salida="outputs/mapa_puntos_iniciales.html"
        )

    with open(archivo_mapa_inicial, "r", encoding="utf-8") as archivo:
        mapa_inicial_html = archivo.read()

    st.components.v1.html(mapa_inicial_html, height=500, scrolling=True)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total puntos", len(puntos))
    with col2:
        st.metric("Puntos de recoleccion", len(puntos[puntos["tipo"] != "deposito"]))
    with col3:
        st.metric("Depositos", len(puntos[puntos["tipo"] == "deposito"]))
    with col4:
        demanda_total = puntos["demanda_estimada_m3"].sum()
        st.metric("Demanda total", f"{demanda_total:.1f} m3")

    with st.expander("Ver distribución por tipo de punto"):
        tipos_counts = puntos["tipo"].value_counts()
        st.dataframe(tipos_counts.reset_index().rename(columns={"index": "Tipo", "tipo": "Cantidad"}))

    # Division de rutas
    st.header("2. Vista previa de división de rutas")

    try:
        rutas_divididas = dividir_puntos_cacheado(puntos_csv, cantidad_rutas)

        with st.expander("Ver distribución de puntos por ruta"):
            for i, ruta_df in enumerate(rutas_divididas, start=1):
                st.subheader(f"Ruta {i}")
                st.dataframe(ruta_df)

    except Exception as error:
        st.error(f"No se pudo dividir los puntos en rutas: {error}")
        st.stop()

    # Configuracion operativa
    st.header("3. Configuración operativa")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Vehiculos disponibles", vehiculos_disponibles)
        st.metric("Turno", turno)

    with col2:
        st.metric("Tiempo maximo de ruta", f"{tiempo_maximo_ruta} h")
        st.metric("Velocidad promedio", f"{velocidad_promedio_kmh} km/h")
        st.metric("Servicio por punto", f"{tiempo_servicio_por_punto_min} min")
        st.metric("Lunes doble recorrido", "Si" if lunes_doble_recorrido else "No")

    with col3:
        st.metric("Iteraciones", iteraciones)
        st.metric("Lista tabu", tamano_lista_tabu)
        st.metric("Rutas / vehiculos usados", cantidad_rutas)

    with col4:
        st.metric("Capacidad total flota", f"{capacidad_total_flota:.1f} m3")
        st.metric("Generacion estimada diaria", f"{GENERACION_TOTAL_TON_DIA:.2f} t/dia")

    with st.expander("Datos referenciales"):
        st.write(f"Poblacion: **{POBLACION_INDEPENDENCIA:,} habitantes**")
        st.write(f"Generacion per capita: **{GENERACION_PER_CAPITA_KG_DIA} kg/hab/dia**")
        st.write(f"Generacion total: **{GENERACION_TOTAL_TON_DIA:.2f} t/dia**")
        st.write(f"Capacidad nuevo: **{capacidad_vehiculos_nuevos} m3**")
        st.write(f"Capacidad antiguo: **{capacidad_vehiculos_antiguos} m3**")

    # Optimizacion
    st.header("4. Optimización de ruta")

    if st.button("Ejecutar optimización"):

        if vehiculos_disponibles <= 0:
            st.error("No hay vehiculos disponibles.")
            st.stop()

        asignacion_vehiculos = asignar_vehiculos_por_demanda(
            rutas_divididas, vehiculos_nuevos
        )

        resultados_rutas = []
        distancia_inicial_total = 0
        distancia_optimizada_total = 0

        st.info(f"Se optimizaran {len(rutas_divididas)} ruta(s).")

        grafo_global = None
        if modo_distancia == "Red vial OpenStreetMap":
            try:
                with st.spinner("Descargando red vial desde OpenStreetMap..."):
                    grafo_global = descargar_grafo_cacheado(puntos_csv)
                st.success(
                    f"Red vial lista: {len(grafo_global.nodes)} nodos, "
                    f"{len(grafo_global.edges)} aristas."
                )
            except Exception as error:
                st.warning("No se pudo descargar OSM. Se usara distancia aproximada.")
                st.text(f"Detalle: {error}")
                grafo_global = None

        for indice_ruta, puntos_ruta in enumerate(rutas_divididas):
            numero_ruta = indice_ruta + 1
            st.subheader(f"Procesando Ruta {numero_ruta}")

            demanda_ruta_m3 = puntos_ruta["demanda_estimada_m3"].sum()
            tipo_vehiculo_asignado = asignacion_vehiculos.get(indice_ruta, "Antiguo")
            capacidad_vehiculo_ruta = (
                capacidad_vehiculos_nuevos if tipo_vehiculo_asignado == "Nuevo"
                else capacidad_vehiculos_antiguos
            )

            ocupacion_porcentaje = (
                (demanda_ruta_m3 / capacidad_vehiculo_ruta) * 100
                if capacidad_vehiculo_ruta > 0 else 0
            )

            # Matriz de distancias
            matriz_distancias = None
            grafo_ruta = None

            if grafo_global is not None:
                try:
                    with st.spinner(f"Calculando matriz OSM para Ruta {numero_ruta}..."):
                        matriz_distancias = generar_matriz_distancias_osm(
                            puntos_ruta, grafo_global
                        )
                    grafo_ruta = grafo_global

                    if not validar_matriz_distancias(matriz_distancias):
                        st.warning(
                            f"Ruta {numero_ruta}: la matriz tiene pares sin ruta. "
                            "Se reparan con Haversine, pero el mapa conserva el grafo OSM."
                        )
                        matriz_distancias = reparar_matriz_osm_con_haversine(
                            matriz_distancias, puntos_ruta
                        )

                except Exception as error:
                    st.warning(f"Error con OSM en Ruta {numero_ruta}: {error}")
                    matriz_distancias = generar_matriz_distancias(puntos_ruta)
                    grafo_ruta = None
            else:
                with st.spinner(f"Calculando matriz Haversine para Ruta {numero_ruta}..."):
                    matriz_distancias = generar_matriz_distancias(puntos_ruta)

            if mostrar_diagnostico:
                st.info(
                    f"Diagnostico Ruta {numero_ruta}\n\n"
                    f"- Grafo: {'OSM (' + str(len(grafo_ruta.nodes)) + ' nodos)' if grafo_ruta else 'None (Haversine)'}\n"
                    f"- Matriz tiene inf: {bool(np.isinf(matriz_distancias).any())}\n"
                    f"- Distancia maxima en matriz: {matriz_distancias.max():.2f} km"
                )

            # Ruta inicial y Tabu
            ruta_inicial = generar_ruta_inicial(len(puntos_ruta))
            distancia_inicial = calcular_distancia_ruta(ruta_inicial, matriz_distancias)
            nombres_ruta_inicial = obtener_nombres_ruta(ruta_inicial, puntos_ruta)

            with st.spinner(f"Ejecutando Busqueda Tabu para Ruta {numero_ruta}..."):
                mejor_ruta, mejor_distancia, historial = busqueda_tabu(
                    matriz_distancias=matriz_distancias,
                    cantidad_puntos=len(puntos_ruta),
                    iteraciones=iteraciones,
                    tamano_lista_tabu=tamano_lista_tabu
                )

            nombres_mejor_ruta = obtener_nombres_ruta(mejor_ruta, puntos_ruta)
            mejora_km = distancia_inicial - mejor_distancia

            # Tiempos
            distancia_para_tiempos = mejor_distancia
            distancia_reportada = mejor_distancia

            if lunes_doble_recorrido:
                distancia_para_tiempos *= 2
                distancia_reportada *= 2

            puntos_recoleccion_ruta = len(puntos_ruta[puntos_ruta["tipo"] != "deposito"])

            tiempo_traslado_horas = (
                distancia_para_tiempos / velocidad_promedio_kmh
                if velocidad_promedio_kmh > 0 else 0
            )

            tiempo_servicio_horas = (puntos_recoleccion_ruta * tiempo_servicio_por_punto_min) / 60

            if lunes_doble_recorrido:
                tiempo_servicio_horas *= 2

            tiempo_total_horas = tiempo_traslado_horas + tiempo_servicio_horas
            cumple_tiempo = tiempo_total_horas <= tiempo_maximo_ruta

            mejora_porcentaje = (
                (mejora_km / distancia_inicial) * 100
                if distancia_inicial > 0 else 0
            )

            # Guardado
            archivo_resultados = f"outputs/resultados_ruta_{numero_ruta}.csv"

            guardar_resultados_csv(
                ruta_inicial=ruta_inicial,
                ruta_optimizada=mejor_ruta,
                nombres_ruta_inicial=nombres_ruta_inicial,
                nombres_ruta_optimizada=nombres_mejor_ruta,
                distancia_inicial=distancia_inicial,
                distancia_optimizada=mejor_distancia,
                mejora_km=mejora_km,
                mejora_porcentaje=mejora_porcentaje,
                archivo_salida=archivo_resultados
            )

            archivo_mapa, _ = generar_mapa_rutas(
                puntos=puntos_ruta,
                ruta_inicial=ruta_inicial,
                ruta_optimizada=mejor_ruta,
                archivo_salida=f"outputs/mapa_ruta_{numero_ruta}.html",
                grafo=grafo_ruta
            )

            guardar_historial_tabu_csv(
                historial=historial,
                numero_ruta=numero_ruta,
                archivo_salida=f"outputs/historial_tabu_ruta_{numero_ruta}.csv"
            )

            # Generar mapas separados para comparacion visual (uno debajo del otro)
            archivo_mapa_inicial_solo, _ = generar_mapa_solo_ruta(
                puntos=puntos_ruta,
                ruta=ruta_inicial,
                nombre_ruta="RUTA INICIAL (antes de optimizar)",
                archivo_salida=f"outputs/mapa_ruta_{numero_ruta}_inicial.html",
                grafo=grafo_ruta,
                color="gray",
                distancia_km=distancia_inicial
            )

            archivo_mapa_optimizada_solo, _ = generar_mapa_solo_ruta(
                puntos=puntos_ruta,
                ruta=mejor_ruta,
                nombre_ruta="RUTA OPTIMIZADA (despues de Tabu)",
                archivo_salida=f"outputs/mapa_ruta_{numero_ruta}_optimizada.html",
                grafo=grafo_ruta,
                color="green",
                distancia_km=mejor_distancia
            )

            # Mostrar comparativa visual (uno debajo del otro, grandes)
            st.markdown(f"### Comparativa visual Ruta {numero_ruta}")
            st.markdown(f"**Mejora:** {mejora_km:.2f} km ({mejora_porcentaje:.1f}%)")

            st.markdown("---")
            st.markdown("#### Ruta Inicial (antes de optimizar)")
            with open(archivo_mapa_inicial_solo, "r", encoding="utf-8") as f:
                st.components.v1.html(f.read(), height=550, scrolling=True)

            st.markdown("#### Ruta Optimizada (despues de Tabu)")
            with open(archivo_mapa_optimizada_solo, "r", encoding="utf-8") as f:
                st.components.v1.html(f.read(), height=550, scrolling=True)

            st.markdown("---")

            distancia_inicial_total += distancia_inicial
            distancia_optimizada_total += mejor_distancia

            resultados_rutas.append({
                "ruta": numero_ruta,
                "puntos": len(puntos_ruta) - 1,
                "distancia_inicial_km": round(distancia_inicial, 2),
                "distancia_optimizada_km": round(mejor_distancia, 2),
                "distancia_reportada_km": round(distancia_reportada, 2),
                "mejora_km": round(mejora_km, 2),
                "mejora_porcentaje": round(mejora_porcentaje, 2),
                "demanda_m3": round(demanda_ruta_m3, 2),
                "tipo_vehiculo": tipo_vehiculo_asignado,
                "capacidad_vehiculo_m3": capacidad_vehiculo_ruta,
                "ocupacion_porcentaje": round(ocupacion_porcentaje, 2),
                "ruta_inicial": " -> ".join(nombres_ruta_inicial),
                "ruta_optimizada": " -> ".join(nombres_mejor_ruta),
                "archivo_resultados": archivo_resultados,
                "archivo_mapa": archivo_mapa,
                "historial": historial,
                "puntos_df": puntos_ruta,
                "ruta_inicial_indices": ruta_inicial,
                "ruta_optimizada_indices": mejor_ruta,
                "nombres_ruta_inicial": nombres_ruta_inicial,
                "nombres_ruta_optimizada": nombres_mejor_ruta,
                "distancia_inicial": distancia_inicial,
                "distancia_optimizada": mejor_distancia,
                "grafo": grafo_ruta,
                "tiempo_traslado_horas": round(tiempo_traslado_horas, 2),
                "tiempo_servicio_horas": round(tiempo_servicio_horas, 2),
                "tiempo_total_horas": round(tiempo_total_horas, 2),
                "cumple_tiempo": cumple_tiempo
            })

        # Consolidados
        guardar_resultados_multi_rutas_csv(
            resultados_rutas, archivo_salida="outputs/resultados_multi_rutas.csv"
        )
        guardar_detalle_rutas_csv(
            resultados_rutas, archivo_salida="outputs/detalle_rutas.csv"
        )

        # Resultados generales
        mejora_total_km = distancia_inicial_total - distancia_optimizada_total
        mejora_total_porcentaje = (
            (mejora_total_km / distancia_inicial_total) * 100
            if distancia_inicial_total > 0 else 0
        )

        st.success("Optimización finalizada.")
        st.header("5. Resultados generales")

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.metric("Distancia inicial total", f"{distancia_inicial_total:.2f} km")
        with c2:
            st.metric("Distancia optimizada total", f"{distancia_optimizada_total:.2f} km")
        with c3:
            st.metric("Mejora total", f"{mejora_total_km:.2f} km")
        with c4:
            st.metric("Mejora porcentual", f"{mejora_total_porcentaje:.2f} %")

        rutas_no_cumplen = [r for r in resultados_rutas if not r["cumple_tiempo"]]
        if rutas_no_cumplen:
            st.error(
                f"{len(rutas_no_cumplen)} ruta(s) NO cumplen el tiempo maximo: " +
                ", ".join(f"Ruta {r['ruta']} ({r['tiempo_total_horas']} h)" for r in rutas_no_cumplen)
            )
        else:
            st.success(f"Todas las rutas cumplen el tiempo maximo de {tiempo_maximo_ruta} h.")

        st.info(f"Modo de distancia: {modo_distancia}")
        if lunes_doble_recorrido:
            st.info("Modo lunes doble recorrido ACTIVO.")

        # Resumen tabular
        st.subheader("Resumen de rutas optimizadas")
        df_resumen = pd.DataFrame([
            {
                "Ruta": r["ruta"],
                "Puntos": r["puntos"],
                "Vehiculo": r["tipo_vehiculo"],
                "Capacidad (m3)": r["capacidad_vehiculo_m3"],
                "Demanda (m3)": r["demanda_m3"],
                "Ocupacion (%)": r["ocupacion_porcentaje"],
                "Dist. inicial (km)": r["distancia_inicial_km"],
                "Dist. optimizada (km)": r["distancia_optimizada_km"],
                "Mejora (km)": r["mejora_km"],
                "Mejora (%)": r["mejora_porcentaje"],
                "T. total (h)": r["tiempo_total_horas"],
                "Cumple tiempo": "Si" if r["cumple_tiempo"] else "No"
            }
            for r in resultados_rutas
        ])
        st.dataframe(df_resumen)
        df_resumen.to_csv("outputs/resumen_rutas.csv", index=False, encoding="utf-8-sig")

        # Mapa general
        archivo_mapa_general, _ = generar_mapa_general_rutas(
            resultados_rutas, archivo_salida="outputs/mapa_general_rutas.html"
        )
        st.subheader("Mapa general de rutas optimizadas")
        with open(archivo_mapa_general, "r", encoding="utf-8") as archivo:
            mapa_general_html = archivo.read()
        components.html(mapa_general_html, height=650, scrolling=True)

        # Detalle por ruta
        st.header("6. Detalle por ruta")

        for resultado in resultados_rutas:
            numero_ruta = resultado["ruta"]

            with st.expander(f"Ver detalle de Ruta {numero_ruta}"):
                col_t1, col_t2, col_t3, col_t4 = st.columns(4)

                with col_t1:
                    st.metric("T. traslado", f"{resultado['tiempo_traslado_horas']} h")

                with col_t2:
                    st.metric("T. servicio", f"{resultado['tiempo_servicio_horas']} h")

                with col_t3:
                    st.metric("T. total", f"{resultado['tiempo_total_horas']} h")

                with col_t4:
                    st.metric("Cumple", "Sí" if resultado["cumple_tiempo"] else "No")

                st.write(f"**Ruta inicial:** {resultado['ruta_inicial']}")
                st.write(f"**Ruta optimizada:** {resultado['ruta_optimizada']}")
                st.write(f"Resultados CSV: `{resultado['archivo_resultados']}`")
                st.write(f"Mapa HTML: `{resultado['archivo_mapa']}`")

                df_historial = pd.DataFrame(resultado["historial"])

                if not df_historial.empty:
                    st.line_chart(
                        df_historial.set_index("iteracion")[
                            ["distancia_actual", "mejor_distancia"]
                        ]
                    )

                with open(resultado["archivo_mapa"], "r", encoding="utf-8") as archivo:
                    mapa_html = archivo.read()

                components.html(mapa_html, height=600, scrolling=True)

                # Botón único para descargar CSV de cada ruta
                with open(resultado["archivo_resultados"], "rb") as archivo_csv_ruta:
                    st.download_button(
                        label=f"Descargar resultados CSV Ruta {numero_ruta}",
                        data=archivo_csv_ruta,
                        file_name=f"resultados_ruta_{numero_ruta}.csv",
                        mime="text/csv",
                        key=f"download_csv_ruta_{numero_ruta}"
                    )

                # Botón único para descargar mapa HTML de cada ruta
                with open(resultado["archivo_mapa"], "rb") as archivo_html_ruta:
                    st.download_button(
                        label=f"Descargar mapa HTML Ruta {numero_ruta}",
                        data=archivo_html_ruta,
                        file_name=f"mapa_ruta_{numero_ruta}.html",
                        mime="text/html",
                        key=f"download_mapa_ruta_{numero_ruta}"
                    )

        # ============================================================
        # REPORTE PDF GENERAL
        # IMPORTANTE:
        # Esta parte debe estar FUERA del for de resultados_rutas.
        # Si se deja dentro del for, Streamlit crea varios botones iguales
        # y aparece StreamlitDuplicateElementId.
        # ============================================================

        archivo_pdf = generar_reporte_pdf(
            resultados_rutas=resultados_rutas,
            distancia_inicial_total=distancia_inicial_total,
            distancia_optimizada_total=distancia_optimizada_total,
            archivo_salida="outputs/reporte_optimizacion_rutas.pdf"
        )

        st.header("7. Descarga de resultados")

        col_descarga_1, col_descarga_2, col_descarga_3, col_descarga_4 = st.columns(4)

        with col_descarga_1:
            with open("outputs/resumen_rutas.csv", "rb") as archivo_resumen:
                st.download_button(
                    label="⬇Descargar resumen CSV",
                    data=archivo_resumen,
                    file_name="resumen_rutas.csv",
                    mime="text/csv",
                    key="download_resumen_rutas_csv"
                )

        with col_descarga_2:
            with open("outputs/resultados_multi_rutas.csv", "rb") as archivo_multi:
                st.download_button(
                    label="Descargar resultados multi-rutas",
                    data=archivo_multi,
                    file_name="resultados_multi_rutas.csv",
                    mime="text/csv",
                    key="download_resultados_multi_rutas_csv"
                )

        with col_descarga_3:
            with open("outputs/detalle_rutas.csv", "rb") as archivo_detalle:
                st.download_button(
                    label="⬇ Descargar detalle de rutas",
                    data=archivo_detalle,
                    file_name="detalle_rutas.csv",
                    mime="text/csv",
                    key="download_detalle_rutas_csv"
                )

        with col_descarga_4:
            with open(archivo_pdf, "rb") as pdf_file:
                st.download_button(
                    label=" Descargar reporte PDF",
                    data=pdf_file,
                    file_name="reporte_optimizacion_rutas.pdf",
                    mime="application/pdf",
                    key="download_reporte_pdf_general"
                )

        # Descargar mapa general
        with open("outputs/mapa_general_rutas.html", "rb") as archivo_mapa_general_html:
            st.download_button(
                label=" Descargar mapa general HTML",
                data=archivo_mapa_general_html,
                file_name="mapa_general_rutas.html",
                mime="text/html",
                key="download_mapa_general_html"
            )



if __name__ == "__main__":
    main()

















