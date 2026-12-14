"""Estilos visuales de Genovesa Optimiza: fondo, tarjetas, anillos de progreso y logo.
Todo está incrustado en el código (sin imágenes ni enlaces externos para el logo)."""
import base64
import itertools
import streamlit as st

_ids = itertools.count()

LOGO_SVG = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 220 120'>
<defs><linearGradient id='lg' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#e53935'/><stop offset='1' stop-color='#b71c1c'/></linearGradient></defs>
<polygon points='30,8 190,8 214,60 190,112 30,112 6,60' fill='url(#lg)' stroke='#fff' stroke-width='5'/>
<polygon points='34,16 186,16 206,60 186,104 34,104 14,60' fill='none' stroke='#ffffff66' stroke-width='1.5'/>
<text x='110' y='52' text-anchor='middle' font-family='Georgia,serif' font-size='26' font-weight='700' fill='#fff'>LA</text>
<text x='110' y='84' text-anchor='middle' font-family='Georgia,serif' font-size='28' font-weight='700' fill='#fff' letter-spacing='1'>GENOVESA</text>
</svg>"""

_FONDO_NO_USADO = """<svg xmlns='http://www.w3.org/2000/svg' width='1600' height='1000' viewBox='0 0 1600 1000'>
<defs><radialGradient id='g' cx='.75' cy='.1' r='.9'><stop offset='0' stop-color='#1e3a66'/><stop offset='1' stop-color='#0b1630'/></radialGradient></defs>
<rect width='1600' height='1000' fill='url(#g)'/>
<circle cx='1450' cy='80' r='260' fill='#ffffff08'/><circle cx='120' cy='930' r='300' fill='#ffffff06'/>
<circle cx='820' cy='1050' r='220' fill='#ffffff05'/>
<path d='M1050 -20 C1200 150 1400 120 1620 260' stroke='#d4af37' stroke-width='2.5' fill='none' opacity='.7'/>
<path d='M-20 700 C200 640 300 900 560 1020' stroke='#d4af37' stroke-width='2.5' fill='none' opacity='.6'/>
<path d='M1300 1020 C1380 860 1500 820 1620 860' stroke='#d4af37' stroke-width='2' fill='none' opacity='.5'/>
<g stroke='#ffffff14' stroke-width='6'><line x1='430' y1='0' x2='430' y2='140'/><line x1='450' y1='0' x2='450' y2='180'/><line x1='470' y1='0' x2='470' y2='120'/>
<line x1='1300' y1='860' x2='1300' y2='1000'/><line x1='1320' y1='820' x2='1320' y2='1000'/><line x1='1340' y1='880' x2='1340' y2='1000'/></g>
<g fill='none' stroke='#ffffff18' stroke-width='2'><polygon points='1530,430 1560,447 1560,482 1530,499 1500,482 1500,447'/>
<polygon points='1560,500 1590,517 1590,552 1560,569 1530,552 1530,517'/><polygon points='340,150 370,167 370,202 340,219 310,202 310,167'/></g>
</svg>"""


def _b64(svg):
    return base64.b64encode(svg.encode()).decode()


def estilo():
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
html { font-size: 17.5px; }
html, body, .stApp, .stMarkdown, button, input, textarea, select, label, p, li { font-family: 'Poppins', 'Segoe UI', Arial, sans-serif !important; }
[data-testid="stIconMaterial"], .material-symbols-rounded, span[role="img"][aria-label$="icon"] { font-family: 'Material Symbols Rounded' !important; }
.stApp { background: #f1f4f9; }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1280px; padding-top: 2.2rem !important; }
/* texto oscuro y legible */
.stApp p, .stApp li, .stApp label, .stApp span { color: #0f172a; }
[data-testid="stWidgetLabel"] p { font-size: 1.02rem !important; font-weight: 600; color: #0f172a !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color: #1e293b !important; font-size: 1rem !important; font-weight: 500; opacity: 1 !important; }
h1 { font-weight: 800 !important; color: #0b1630 !important; font-size: 2.3rem !important; }
h2 { font-weight: 800 !important; color: #0b1630 !important; font-size: 1.9rem !important; }
h3 { font-weight: 700 !important; color: #13254a !important; font-size: 1.35rem !important; }
/* barra superior */
.topbar { background: #fff; border-radius: 16px; padding: .9rem 1.3rem; display: flex; align-items: center; gap: 1rem;
   box-shadow: 0 4px 14px rgba(11,22,48,.08); border: 1px solid #e2e8f0; margin-bottom: 1.4rem; }
.topbar .nm { font-size: 1.45rem; font-weight: 800; color: #0b1630; }
.topbar .sb { font-size: .95rem; color: #334155; }
.chip { display:inline-block; padding:.2rem .7rem; border-radius:999px; font-size:.82rem; font-weight:700; margin-left:.5rem; vertical-align: middle; }
.chip.or { background:#fde9c8; color:#8a4b00; } .chip.gr { background:#e2e8f0; color:#1e293b; }
.chip.am { background:#fef08a; color:#713f12; } .chip.vd { background:#bbf7d0; color:#14532d; }
/* barra lateral */
[data-testid="stSidebar"] { background: #0f1e3d; }
[data-testid="stSidebar"] p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] label, [data-testid="stSidebar"] div { color: #f1f5f9; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: .35rem; width: 100%; align-items: stretch !important; }
[data-testid="stSidebar"] [data-testid="stRadio"], [data-testid="stSidebar"] [data-testid="stRadio"] > div { width: 100% !important; }
[data-testid="stSidebar"] [data-testid="stRadioOption"] { display: flex; width: 100%; box-sizing: border-box; padding: .7rem 1rem; border-radius: 12px; transition: .2s; }
[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover { background: #ffffff14; }
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:not([data-testid="stMarkdownContainer"]) { display: none; }
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] { background: linear-gradient(90deg,#e53935,#c62828); box-shadow: 0 4px 14px #e5393555; }
[data-testid="stSidebar"] [role="radiogroup"] p { font-size: 1.12rem !important; font-weight: 600; color: #fff !important; }
[data-testid="stSidebar"] button { background: #ffffff10 !important; border: 1px solid #ffffff40 !important; }
[data-testid="stSidebar"] button p { color: #fff !important; font-size: .9rem !important; font-weight: 500 !important; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"], [data-testid="stSidebar"] [data-testid="stCaptionContainer"] * { color: #cbd5e1 !important; font-size: .85rem !important; }
/* botones */
div.stButton > button { min-height: 3rem; border-radius: 12px; font-weight: 600; transition: .15s; }
div.stButton > button p { font-size: 1.05rem !important; font-weight: 600; }
div.stButton > button:hover { transform: translateY(-1px); box-shadow: 0 6px 16px rgba(11,22,48,.15); }
div.stButton > button[kind="primary"] { background: linear-gradient(90deg,#e53935,#c62828); border: 0; }
div.stButton > button[kind="primary"] p { color: #fff !important; }
/* tarjetas de módulos en el inicio */
[class*="st-key-mod_"] { background: #fff; border: 1px solid #e2e8f0; border-radius: 16px; padding: 1.2rem 1.3rem 1rem;
   box-shadow: 0 4px 14px rgba(11,22,48,.07); transition: .2s; }
[class*="st-key-mod_"]:hover { box-shadow: 0 10px 24px rgba(11,22,48,.14); transform: translateY(-2px); }
[class*="st-key-mod_"] button { min-height: 2.2rem !important; padding: .2rem 1rem; background: #eef2f7; border: 1px solid #d5dde8; border-radius: 10px; }
[class*="st-key-mod_"] button p { font-size: .95rem !important; color: #0f172a !important; }
.mod { display:flex; gap:1rem; align-items:flex-start; }
.mod .ic { width: 3.4rem; height: 3.4rem; min-width: 3.4rem; border-radius: 12px; display:flex; align-items:center; justify-content:center; }
.mod .ic span { font-family: 'Material Symbols Rounded' !important; font-size: 2rem; color: #fff !important; }
.mod .tt { font-size: 1.25rem; font-weight: 700; color: #0b1630; line-height: 1.3; }
.mod .ds { font-size: 1rem; color: #334155; margin-top: .15rem; }
/* tarjetas de cifras */
.tarjeta-k { background: #fff; border-radius: 16px; padding: 1.1rem 1.3rem; box-shadow: 0 4px 14px rgba(11,22,48,.08);
   border: 1px solid #e2e8f0; height: 100%; }
.tarjeta-k .fila { display:flex; justify-content: space-between; align-items: center; }
.tarjeta-k .t { font-size: 1.08rem; color: #0b1630; font-weight: 700; line-height: 1.3; }
.tarjeta-k .s { font-size: .92rem; color: #334155; margin-top: .1rem; }
.tarjeta-k .v { font-size: 2.6rem; font-weight: 800; color: #0b1630; line-height: 1.15; margin-top: .5rem; }
.anillo { background: #fff; border-radius: 16px; padding: 1.1rem .8rem 1rem; text-align: center; box-shadow: 0 4px 14px rgba(11,22,48,.08);
   border: 1px solid #e2e8f0; }
.anillo .lbl { font-size: 1.08rem; font-weight: 700; color: #0b1630; margin-top: .4rem; min-height: 2.6em; line-height: 1.3; }
.anillo .sub { font-size: .92rem; color: #334155; }
[data-testid="stExpander"] { background:#fff; border-radius: 12px; box-shadow: 0 4px 12px rgba(11,22,48,.06); }
[data-testid="stExpander"] summary p { font-size: 1.05rem !important; font-weight: 600; }
[data-testid="stTabs"] button p { font-size: 1.05rem !important; font-weight: 600; }
[data-testid="stAlert"] p { font-size: 1.02rem !important; color: inherit; }
[data-testid="stDataFrame"] { background:#fff; border-radius: 12px; }
</style>""", unsafe_allow_html=True)


def logo_sidebar():
    st.sidebar.markdown(
        f"<div style='text-align:center;margin:-2.2rem 0 1rem'><img src='data:image/svg+xml;base64,{_b64(LOGO_SVG)}' width='165'></div>",
        unsafe_allow_html=True)


def barra_superior():
    st.markdown(
        f"<div class='topbar'><img src='data:image/svg+xml;base64,{_b64(LOGO_SVG)}' width='92'>"
        "<div><div class='nm'>Genovesa Optimiza <span class='chip or'>INTERNO</span></div>"
        "<div class='sb'>Mostrador de carnes y embutidos · Av. Bolognesi, Tacna · Uso interno del personal</div></div></div>",
        unsafe_allow_html=True)


def modulo(icono, color, titulo, desc):
    st.markdown(f"<div class='mod'><div class='ic' style='background:{color}'><span>{icono}</span></div>"
                f"<div><div class='tt'>{titulo}</div><div class='ds'>{desc}</div></div></div>", unsafe_allow_html=True)


def anillo_svg(frac, centro, arriba="AVANCE", tam=165):
    i = next(_ids)
    f = 0 if frac is None else max(0.0, min(1.0, float(frac)))
    r = 58; cir = 2 * 3.14159 * r
    return f"""<svg width='{tam}' height='{tam}' viewBox='0 0 150 150'>
<defs><linearGradient id='ring{i}' x1='1' y1='0' x2='0' y2='0'><stop offset='0' stop-color='#e91e8c'/><stop offset='.5' stop-color='#8e24d9'/><stop offset='1' stop-color='#2a2ee8'/></linearGradient></defs>
<circle cx='75' cy='75' r='{r}' fill='none' stroke='#c7cad9' stroke-width='16'/>
<circle cx='75' cy='75' r='{r}' fill='none' stroke='url(#ring{i})' stroke-width='16' stroke-linecap='round'
 stroke-dasharray='{cir * f:.1f} {cir:.1f}' transform='rotate(-90 75 75)'/>
<text x='75' y='64' text-anchor='middle' font-family='Poppins,Arial' font-size='12' font-weight='600' fill='#475569' letter-spacing='1'>{arriba}</text>
<text x='75' y='92' text-anchor='middle' font-family='Poppins,Arial' font-size='{30 if len(centro) <= 4 else 22}' font-weight='800' fill='#2430c8'>{centro}</text>
</svg>"""


def anillo(col, frac, centro, etiqueta, sub="", arriba="AVANCE"):
    col.markdown(f"<div class='anillo'>{anillo_svg(frac, centro, arriba)}<div class='lbl'>{etiqueta}</div><div class='sub'>{sub}</div></div>",
                 unsafe_allow_html=True)


def tarjeta(col, titulo, valor, sub="", color="#0b1630", chip=None, chip_cls="gr", ring=None):
    chip_html = f"<span class='chip {chip_cls}' style='margin-left:.6rem'>{chip}</span>" if chip else ""
    ring_html = anillo_svg(ring, "", "", 92) if ring is not None else ""
    col.markdown(f"<div class='tarjeta-k'><div class='t'>{titulo}</div><div class='s'>{sub}</div>"
                 f"<div class='fila'><div class='v' style='color:{color}'>{valor}{chip_html}</div>{ring_html}</div></div>",
                 unsafe_allow_html=True)


def avance(base, meta, actual):
    """Fracción del camino recorrido desde la línea base hasta la meta (0 a 1)."""
    if actual is None or base is None or meta is None or base == meta:
        return None
    return max(0.0, min(1.0, (base - actual) / (base - meta)))
