"""CSS customizado — estética neumorphism / Soft UI.

Aplica estilos globais: fundo, cards arredondados com sombras duplas,
scrollbar em pílula, tipografia e cores do design guide.
"""

import streamlit as st

FONTE = "'Inter', 'Segoe UI', Roboto, 'Open Sans', sans-serif"

CSS = f"""
<style>
/* ---------- Base ---------- */
html, body, [class*="css"] {{
    font-family: {FONTE};
}}

.stApp {{
    background: #EEEEEE;
}}

.block-container {{
    padding-top: 1.2rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}}

h1, h2, h3, h4 {{
    color: #0F4C81;
    letter-spacing: 0.5px;
}}

/* ---------- Header ---------- */
.app-header {{
    background: #FFFFFF;
    border-radius: 20px;
    box-shadow: 8px 8px 16px rgba(174, 174, 192, 0.3),
                -8px -8px 16px rgba(255, 255, 255, 0.9);
    padding: 1.1rem 2rem;
    margin-bottom: 1.4rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
}}
.app-header .h-title {{
    text-align: center;
    flex: 1;
}}
.app-header .h-title .t1 {{
    font-size: 24px;
    font-weight: 800;
    color: #00428B;
    letter-spacing: 1px;
}}
.app-header .h-title .t2 {{
    font-size: 15px;
    font-weight: 600;
    color: #0F4C81;
    letter-spacing: 2px;
    margin-top: 2px;
}}
.app-header .h-left {{
    min-width: 190px;
}}
.app-header .h-right {{
    min-width: 150px;
    text-align: right;
}}

/* ---------- Navegação (abas topo) ---------- */
.nav-tabs {{
    display: flex;
    gap: 10px;
    margin-bottom: 1.4rem;
}}
.nav-tabs button {{
    border: none;
    background: #E2E5EA;
    color: #555555;
    font-family: {FONTE};
    font-weight: 700;
    font-size: 15px;
    letter-spacing: 0.5px;
    padding: 10px 26px;
    border-radius: 14px;
    cursor: pointer;
    box-shadow: inset 2px 2px 5px rgba(174,174,192,0.35),
                inset -2px -2px 5px rgba(255,255,255,0.9);
    transition: all 0.15s ease;
}}
.nav-tabs button:hover {{
    color: #00428B;
}}
.nav-tabs button.active {{
    background: #FFFFFF;
    color: #00428B;
    box-shadow: 6px 6px 12px rgba(174,174,192,0.35),
                -6px -6px 12px rgba(255,255,255,0.95);
}}

/* ---------- Cards ---------- */
.card {{
    background: #FFFFFF;
    border-radius: 20px;
    box-shadow: 8px 8px 16px rgba(174, 174, 192, 0.28),
                -8px -8px 16px rgba(255, 255, 255, 0.95);
    padding: 14px 18px 12px 18px;
    margin-bottom: 1.1rem;
    height: 100%;
}}
.card .card-title {{
    font-size: 13px;
    font-weight: 700;
    color: #333333;
    margin-bottom: 8px;
    letter-spacing: 0.5px;
}}

/* Título e campo como uma única unidade visual */
.card-tight .card-title {{
    margin-bottom: 6px;
}}

/* Remove bordas/fundos que separam widget do card */
.card div[data-testid="stCheckbox"] label {{
    font-size: 12.5px;
    color: #444444;
}}
.card div[data-testid="stCheckbox"] {{
    padding: 1px 0;
}}

/* ---------- Scrollbar (pílula) ---------- */
::-webkit-scrollbar {{
    width: 12px;
    height: 12px;
}}
::-webkit-scrollbar-track {{
    background: #F1F2F4;
    border-radius: 10px;
}}
::-webkit-scrollbar-thumb {{
    background: #C7CBD1;
    border-radius: 10px;
    border: 2px solid #F1F2F4;
}}
::-webkit-scrollbar-thumb:hover {{
    background: #A9AEB6;
}}

/* Seletor multiselect do Streamlit ganha a mesma pílula */
div[data-baseweb="select"] > div {{
    border-radius: 12px !important;
}}
ul[role="listbox"]::-webkit-scrollbar {{ width: 10px; }}

/* ---------- Widgets ---------- */
.stButton > button, .stDownloadButton > button {{
    border-radius: 12px;
    background: #FFFFFF;
    color: #0F4C81;
    font-weight: 600;
    border: 1px solid #E5E7EB;
    box-shadow: 4px 4px 10px rgba(174,174,192,0.30),
                -4px -4px 10px rgba(255,255,255,0.9);
    transition: all 0.15s ease;
}}
.stButton > button:hover {{
    color: #00428B;
    border-color: #00428B;
    box-shadow: 2px 2px 6px rgba(174,174,192,0.35);
}}

div[data-baseweb="select"] > div,
div[data-testid="stSelectbox"] > div,
div[data-testid="stMultiSelect"] > div {{
    border-radius: 12px !important;
    border-color: #E5E7EB !important;
}}

/* Radio (segmented de ano) */
div[data-testid="stRadio"] > div {{
    gap: 6px;
}}
div[data-testid="stRadio"] label {{
    background: #E8EAEE;
    border-radius: 999px;
    padding: 4px 16px;
    font-weight: 600;
    color: #555555;
    cursor: pointer;
}}
div[data-testid="stRadio"] label:has(input:checked) {{
    background: #00428B;
    color: #FFFFFF;
}}
div[data-testid="stRadio"] label:hover {{
    color: #00428B;
}}
div[data-testid="stRadio"] label:has(input:checked):hover {{
    color: #FFFFFF;
}}

/* ---------- Tabelas ---------- */
.dataframe {{
    border-radius: 14px;
    overflow: hidden;
}}
.stDataFrame {{ border-radius: 14px; overflow: hidden; }}
div[data-testid="stDataFrame"] {{ border-radius: 14px; overflow: hidden; }}

/* ---------- Metricas ---------- */
div[data-testid="stMetric"] {{
    background: #FFFFFF;
    border-radius: 16px;
    padding: 12px 14px;
    box-shadow: 6px 6px 12px rgba(174,174,192,0.25),
                -6px -6px 12px rgba(255,255,255,0.95);
}}
div[data-testid="stMetric"] label {{
    color: #555555;
    font-weight: 600;
    font-size: 12px;
}}
div[data-testid="stMetricValue"] {{
    color: #0F4C81;
    font-weight: 700;
    font-size: 15px;
}}

/* ---------- Textos em tabelas/captions (descritivo) ---------- */
div[data-testid="stDataFrame"] {{ font-size: 12px; }}
div[data-testid="stDataFrame"] td, div[data-testid="stDataFrame"] th {{
    font-size: 12px;
    padding: 4px 8px !important;
}}
div[data-testid="stCaptionContainer"] p, .stCaption {{
    font-size: 11px;
    color: #6B7280;
}}
.stMarkdown p {{
    font-size: 13px;
}}

/* ---------- Ajustes diversos ---------- */
#MainMenu, footer {{ visibility: hidden; }}
hr {{ border-color: #E5E7EB; }}
.expanderCard > details {{
    background: #FFFFFF;
    border-radius: 16px;
    box-shadow: 6px 6px 12px rgba(174,174,192,0.22);
}}
</style>
"""


def inject() -> None:
    """Injeta o CSS global no app."""
    st.markdown(CSS, unsafe_allow_html=True)


def card_open(title: str) -> None:
    """Abre um card HTML com título."""
    st.markdown(
        f'<div class="card"><div class="card-title">{title}</div>',
        unsafe_allow_html=True,
    )


def card_close() -> None:
    """Fecha o card HTML aberto por card_open."""
    st.markdown("</div>", unsafe_allow_html=True)
