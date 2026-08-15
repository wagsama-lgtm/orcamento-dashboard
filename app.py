"""Dashboard — Programas Orçamentários e Ações (Governo Federal).

Navegação: tela inicial (cards + donut) ⇄ aba 'Análise Completa' (7 visões).
"""

from __future__ import annotations

import streamlit as st

import data_utils as du
import style
import views_analise
import views_inicial

st.set_page_config(
    page_title="Programas Orçamentários e Ações",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Garante valor padrão do tema antes da injeção do CSS
if "dark_mode" not in st.session_state:
    st.session_state["dark_mode"] = False

style.inject()


def _toggle_tema() -> None:
    st.session_state["dark_mode"] = not st.session_state["dark_mode"]


def _render_header() -> None:
    """Header global: título centralizado + navegação + toggle de tema."""
    st.markdown(
        '<div class="app-header"><div class="h-left"></div>'
        '<div class="h-title">'
        '<div class="t1">PROGRAMA ORÇAMENTÁRIOS E AÇÕES</div>'
        '<div class="t2">GOVERNO FEDERAL 2024-2026</div>'
        "</div>"
        '<div class="h-right"></div></div>',
        unsafe_allow_html=True,
    )
    nav_col, tema_col = st.columns([4, 1])
    with nav_col:
        col1, col2 = st.columns(2)
        atual = st.session_state.get("pagina", "inicial")
        with col1:
            st.button(
                "Visão Geral",
                use_container_width=True,
                type="primary" if atual == "inicial" else "secondary",
                on_click=lambda: st.session_state.update(pagina="inicial"),
            )
        with col2:
            st.button(
                "Análise Completa",
                use_container_width=True,
                type="primary" if atual == "analise" else "secondary",
                on_click=lambda: st.session_state.update(pagina="analise"),
            )
    with tema_col:
        escuro = style.is_dark()
        rotulo = "🌙 Escuro" if not escuro else "☀️ Claro"
        st.button(rotulo, use_container_width=True, on_click=_toggle_tema, key="btn_tema")


def main() -> None:
    df = du.load_data()
    _render_header()
    pagina = st.session_state.get("pagina", "inicial")
    if pagina == "analise":
        views_analise.render(df)
    else:
        views_inicial.render(df)


if __name__ == "__main__":
    main()
