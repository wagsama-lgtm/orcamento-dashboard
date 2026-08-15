"""CSS customizado — estética neumorphism / Soft UI com tema claro e escuro.

As cores usam CSS variables definidas conforme o tema ativo
(``st.session_state["dark_mode"]``). As views devem usar as variáveis
``var(--...)`` em HTML inline e os helpers ``style.texto()``/``style.accent()``
nos gráficos Plotly.
"""

from __future__ import annotations

import streamlit as st

FONTE = "'Inter', 'Segoe UI', Roboto, 'Open Sans', sans-serif"


def is_dark() -> bool:
    """Retorna True se o tema escuro está ativo."""
    return bool(st.session_state.get("dark_mode", False))


def texto() -> str:
    return "#E7E9EE" if is_dark() else "#333333"


def muted() -> str:
    return "#9AA3B0" if is_dark() else "#6B7280"


def accent() -> str:
    return "#7FB3E0" if is_dark() else "#0F4C81"


def title() -> str:
    return "#9CC5E8" if is_dark() else "#00428B"


def _css(dark: bool) -> str:
    """Gera o CSS completo para o tema (claro ou escuro)."""
    if dark:
        bg = "#1A1D22"
        card_bg = "#262B32"
        text_c = "#E7E9EE"
        text_muted = "#9AA3B0"
        title_c = "#9CC5E8"
        accent_c = "#7FB3E0"
        border = "#3A414B"
        pill_bg = "#333A44"
        input_bg = "#2B313A"
        shadow_dark = "rgba(0, 0, 0, 0.55)"
        shadow_light = "rgba(255, 255, 255, 0.05)"
        stripe = "#23282F"
        scroll_track = "#2B313A"
        scroll_thumb = "#4A535F"
        scheme = "dark"
        checkbox_text = "#D5DAE2"
    else:
        bg = "#EEEEEE"
        card_bg = "#FFFFFF"
        text_c = "#333333"
        text_muted = "#6B7280"
        title_c = "#00428B"
        accent_c = "#0F4C81"
        border = "#E5E7EB"
        pill_bg = "#E8EAEE"
        input_bg = "#FFFFFF"
        shadow_dark = "rgba(174, 174, 192, 0.3)"
        shadow_light = "rgba(255, 255, 255, 0.95)"
        stripe = "#F8FAFC"
        scroll_track = "#F1F2F4"
        scroll_thumb = "#C7CBD1"
        scheme = "light"
        checkbox_text = "#444444"

    extra_dark_dataframe = (
        "\n"
        "/* Dark: tabelas do Streamlit herdam o tema do config; forca escuro */\n"
        'div[data-testid="stDataFrame"] { background-color: #1E2229 !important; }\n'
        "[data-testid=\"stDataFrame\"] canvas { color-scheme: dark; }\n"
        if dark
        else ""
    )

    css = f"""
<style>
/* ---------- Variáveis de tema (para HTML inline das views) ---------- */
.stApp {{
    --bg: {bg};
    --card-bg: {card_bg};
    --text-main: {text_c};
    --text-muted: {text_muted};
    --title: {title_c};
    --accent: {accent_c};
    --border: {border};
    --pill-bg: {pill_bg};
    --input-bg: {input_bg};
    --shadow-dark: {shadow_dark};
    --shadow-light: {shadow_light};
    --stripe: {stripe};
    --scroll-track: {scroll_track};
    --scroll-thumb: {scroll_thumb};
    --checkbox-text: {checkbox_text};
}}

/* ---------- Base ---------- */
html, body, [class*="css"] {{
    font-family: {FONTE};
}}

.stApp {{
    background: {bg};
    color: {text_c};
    color-scheme: {scheme};
}}

.block-container {{
    padding-top: 1.2rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}}

h1, h2, h3, h4 {{
    color: {title_c};
    letter-spacing: 0.5px;
}}
p, .stMarkdown p {{
    color: {text_c};
    font-size: 13px;
}}

/* ---------- Header ---------- */
.app-header {{
    background: {card_bg};
    border-radius: 20px;
    box-shadow: 8px 8px 16px {shadow_dark},
                -8px -8px 16px {shadow_light};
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
    color: {title_c};
    letter-spacing: 1px;
}}
.app-header .h-title .t2 {{
    font-size: 15px;
    font-weight: 600;
    color: {accent_c};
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

/* ---------- Botão de tema ---------- */
.theme-btn {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    border: none;
    background: {pill_bg};
    color: {text_c};
    font-family: {FONTE};
    font-weight: 600;
    font-size: 13px;
    padding: 8px 16px;
    border-radius: 999px;
    cursor: pointer;
    box-shadow: 4px 4px 10px {shadow_dark},
                -4px -4px 10px {shadow_light};
    transition: all 0.15s ease;
}}
.theme-btn:hover {{
    color: {accent_c};
}}

/* ---------- Cards ---------- */
.card {{
    background: {card_bg};
    border-radius: 20px;
    box-shadow: 8px 8px 16px {shadow_dark},
                -8px -8px 16px {shadow_light};
    padding: 14px 18px 12px 18px;
    margin-bottom: 1.1rem;
    height: 100%;
}}
.card .card-title {{
    font-size: 13px;
    font-weight: 700;
    color: {text_c};
    margin-bottom: 8px;
    letter-spacing: 0.5px;
}}

/* Título e campo como uma única unidade visual */
.card-tight {{
    background: {card_bg};
    border-radius: 16px;
    box-shadow: 6px 6px 12px {shadow_dark},
                -6px -6px 12px {shadow_light};
}}
.card-tight .card-title {{
    margin-bottom: 6px;
}}

/* Checkboxes dentro dos cards */
.card div[data-testid="stCheckbox"] label {{
    font-size: 12.5px;
    color: {checkbox_text};
}}
.card div[data-testid="stCheckbox"] {{
    padding: 1px 0;
}}
div[data-testid="stCheckbox"] label p {{
    color: {checkbox_text};
}}

/* ---------- Scrollbar (pílula) ---------- */
::-webkit-scrollbar {{
    width: 12px;
    height: 12px;
}}
::-webkit-scrollbar-track {{
    background: {scroll_track};
    border-radius: 10px;
}}
::-webkit-scrollbar-thumb {{
    background: {scroll_thumb};
    border-radius: 10px;
    border: 2px solid {scroll_track};
}}
::-webkit-scrollbar-thumb:hover {{
    background: {scroll_thumb};
}}

ul[role="listbox"]::-webkit-scrollbar {{ width: 10px; }}

/* ---------- Widgets ---------- */
.stButton > button, .stDownloadButton > button {{
    border-radius: 12px;
    background: {card_bg};
    color: {accent_c};
    font-weight: 600;
    border: 1px solid {border};
    box-shadow: 4px 4px 10px {shadow_dark},
                -4px -4px 10px {shadow_light};
    transition: all 0.15s ease;
}}
.stButton > button:hover {{
    color: {title_c};
    border-color: {title_c};
}}

div[data-baseweb="select"] > div,
div[data-testid="stSelectbox"] > div,
div[data-testid="stMultiSelect"] > div {{
    border-radius: 12px !important;
    border-color: {border} !important;
}}
div[data-baseweb="select"] > div {{
    background-color: {input_bg} !important;
}}
div[data-baseweb="select"] span, div[data-baseweb="select"] input {{
    color: {text_c} !important;
}}

/* Radio (segmented de ano) */
div[data-testid="stRadio"] > div {{
    gap: 6px;
}}
div[data-testid="stRadio"] label {{
    background: {pill_bg};
    border-radius: 999px;
    padding: 4px 16px;
    font-weight: 600;
    color: {text_muted};
    cursor: pointer;
}}
div[data-testid="stRadio"] label:has(input:checked) {{
    background: {accent_c};
    color: #FFFFFF;
}}
div[data-testid="stRadio"] label:hover {{
    color: {accent_c};
}}
div[data-testid="stRadio"] label:has(input:checked):hover {{
    color: #FFFFFF;
}}

/* Text inputs e expander */
div[data-testid="stTextInput"] input {{
    background-color: {input_bg} !important;
    color: {text_c} !important;
    border-color: {border} !important;
}}
div[data-testid="stExpander"] details {{
    background: {card_bg};
    border-radius: 16px;
    border-color: {border};
}}

/* ---------- Tabelas ---------- */
div[data-testid="stDataFrame"] {{
    border-radius: 14px;
    overflow: hidden;
}}
div[data-testid="stDataFrame"] td, div[data-testid="stDataFrame"] th {{
    font-size: 12px;
    padding: 4px 8px !important;
}}
DF_EXTRA_DARKDF_EXTRA_DARK

/* ---------- Metricas ---------- */
div[data-testid="stMetric"] {{
    background: {card_bg};
    border-radius: 16px;
    padding: 12px 14px;
    box-shadow: 6px 6px 12px {shadow_dark},
                -6px -6px 12px {shadow_light};
}}
div[data-testid="stMetric"] label {{
    color: {text_muted};
    font-weight: 600;
    font-size: 12px;
}}
div[data-testid="stMetricValue"] {{
    color: {accent_c};
    font-weight: 700;
    font-size: 15px;
}}

/* ---------- Card de métrica customizado ---------- */
.metric-card {{
    background: {card_bg};
    border-radius: 16px;
    padding: 12px 14px;
    box-shadow: 6px 6px 12px {shadow_dark},
                -6px -6px 12px {shadow_light};
    margin-bottom: 10px;
}}
.metric-card .m-label {{
    font-size: 11px;
    font-weight: 600;
    color: {text_muted};
}}
.metric-card .m-value {{
    font-size: 15px;
    font-weight: 700;
    color: {accent_c};
    line-height: 1.35;
    word-break: break-word;
    margin-top: 2px;
}}
.metric-card .m-sub {{
    font-size: 10.5px;
    color: {text_muted};
    margin-top: 2px;
}}

/* ---------- Textos/captions ---------- */
div[data-testid="stCaptionContainer"] p, .stCaption {{
    font-size: 11px;
    color: {text_muted};
}}

/* ---------- Ajustes diversos ---------- */
#MainMenu, footer {{ visibility: hidden; }}
hr {{ border-color: {border}; }}
div[data-testid="stAlert"] {{
    background: {card_bg};
    color: {text_c};
    border-radius: 12px;
}}
</style>
"""
    return css.replace("DF_EXTRA_DARK", extra_dark_dataframe)


def inject() -> None:
    """Injeta o CSS global no app conforme o tema ativo."""
    st.markdown(_css(is_dark()), unsafe_allow_html=True)


def card_open(title: str) -> None:
    """Abre um card HTML com título."""
    st.markdown(
        f'<div class="card"><div class="card-title">{title}</div>',
        unsafe_allow_html=True,
    )


def card_close() -> None:
    """Fecha o card HTML aberto por card_open."""
    st.markdown("</div>", unsafe_allow_html=True)
