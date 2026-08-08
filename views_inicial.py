"""Tela inicial do dashboard — layout padrão do design guide.

Header (título + ano + exportar), grade 2x2: filtro de órgão, donut chart,
filtro de programa e painel descritivo.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import data_utils as du
import pdf_export as pe
import style
from style import card_close, card_open

# Paleta de cores para o donut
CORES = [
    "#0F4C81", "#2E86AB", "#4CAF50", "#F5A623", "#E86A6A",
    "#9B59B6", "#16A085", "#F06292", "#5D6D7E", "#E67E22",
    "#7FB3D5", "#AF601A", "#839192", "#C0392B", "#2980B9",
]


def _donut(df: pd.DataFrame, col: str) -> go.Figure:
    """Donut chart do gasto por uma coluna (órgão ou programa)."""
    agg = du.agregar(df, [col])
    agg = agg.head(8)
    outros = df[~df[col].isin(agg[col])]
    if not outros.empty:
        soma_outros = outros[du.VALOR_COLS].sum()
        soma_outros[col] = "OUTROS"
        agg = pd.concat([agg, pd.DataFrame([soma_outros])], ignore_index=True)

    valores = agg[du.COL_ATUALIZADO].astype(float)
    nomes = agg[col].astype(str)
    total = float(valores.sum()) or 1.0
    pcts = (100 * valores / total).round(1)

    fig = go.Figure(
        go.Pie(
            labels=nomes,
            values=valores,
            hole=0.55,
            sort=False,
            marker=dict(colors=CORES[: len(nomes)]),
            textinfo="percent",
            textposition="auto",
            texttemplate="%{percent:.1%}",
            textfont=dict(size=13, color="#FFFFFF"),
            insidetextorientation="horizontal",
            hovertemplate="<b>%{label}</b><br>%{value:,.0f}<extra></extra>",
        )
    )
    fig.update_layout(
        showlegend=True,
        legend=dict(
            orientation="v",
            font=dict(size=11, color="#333333"),
            itemclick="toggleothers",
        ),
        margin=dict(l=10, r=10, t=10, b=10),
        height=400,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=style.FONTE),
    )
    return fig


def _header(df: pd.DataFrame, anos: list[int]) -> list[int]:
    """Linha de controles: checkboxes de ano (esquerda) e exportar (direita)."""
    ano_col, spacer_col, export_col = st.columns([1.4, 2.6, 1], gap="medium")
    with ano_col:
        st.markdown(
            '<div class="card-tight" style="padding:0.7rem 1rem;">'
            '<div class="card-title" style="margin-bottom:6px;font-size:12px;">Exercício</div>',
            unsafe_allow_html=True,
        )
        cols = st.columns(len(anos))
        selecionados = []
        if "ini_anos" not in st.session_state:
            st.session_state["ini_anos"] = [anos[-1]]
        for i, a in enumerate(anos):
            if f"ini_ano_{a}" not in st.session_state:
                st.session_state[f"ini_ano_{a}"] = a in st.session_state["ini_anos"]
            with cols[i]:
                if st.checkbox(
                    str(a),
                    key=f"ini_ano_{a}",
                    help=f"Exercício {a}",
                ):
                    selecionados.append(a)
        st.markdown("</div>", unsafe_allow_html=True)
    with spacer_col:
        st.write("")
    with export_col:
        st.markdown(
            '<div style="display:flex;justify-content:flex-end;align-items:center;height:100%;gap:8px;">',
            unsafe_allow_html=True,
        )
        anos_sel = selecionados or [anos[-1]]
        # Lê a seleção atual diretamente do estado dos checkboxes (reflete o filtro em tempo real)
        df_sel = du.filtrar(df, ano=anos_sel)
        orgaos_exp = [
            op for op in du.opcoes(df_sel, du.COL_ORGAO)
            if st.session_state.get(f"ini_orgaos_{op}", False)
        ]
        programas_exp = [
            op for op in du.opcoes(df_sel, du.COL_PROGRAMA)
            if st.session_state.get(f"ini_programas_{op}", False)
        ]
        sufixo_arquivo = "_".join(str(a) for a in anos_sel)
        col_csv, col_pdf = st.columns(2)
        with col_csv:
            st.download_button(
                "⬆ CSV",
                data=du.filtrar(
                    df, ano=anos_sel, orgaos=orgaos_exp, programas=programas_exp
                ).to_csv(index=False, sep=";").encode("utf-8-sig"),
                file_name=f"recorte_orcamento_{sufixo_arquivo}.csv",
                mime="text/csv",
                key="dlg_csv_header",
            )
        with col_pdf:
            col_grafico = du.COL_PROGRAMA if orgaos_exp else du.COL_ORGAO
            st.download_button(
                "📄 PDF",
                data=pe.gerar_pdf(
                    df,
                    anos_sel,
                    orgaos_exp,
                    programas_exp,
                    col_grafico,
                ),
                file_name=f"resumo_orcamento_{sufixo_arquivo}.pdf",
                mime="application/pdf",
                key="dlg_pdf_header",
            )
        st.markdown("</div>", unsafe_allow_html=True)
    st.session_state["ini_anos"] = anos_sel or [anos[-1]]
    return anos_sel or [anos[-1]]


def _checkbox_list(df: pd.DataFrame, col: str, key_base: str, altura: int = 260) -> list[str]:
    """Lista de checkboxes com busca por nome, scroll e botões 'marcar todos'/'limpar'.

    O estado vive nas próprias chaves dos checkboxes no session_state;
    os botões setam cada chave individualmente para que a interface
    acompanhe a seleção em lote.
    """
    opcoes = du.opcoes(df, col)

    busca = st.text_input(
        "Buscar por nome",
        key=f"{key_base}_busca",
        placeholder="Digite para filtrar…",
        label_visibility="collapsed",
    ).strip()
    busca_norm = du.normalizar(busca)
    visiveis = [op for op in opcoes if busca_norm in du.normalizar(op)]

    col_all, col_none = st.columns(2)
    with col_all:
        if st.button("Marcar todos", key=f"{key_base}_all", use_container_width=True):
            for op in visiveis:
                st.session_state[f"{key_base}_{op}"] = True
            st.rerun()
    with col_none:
        if st.button("Limpar", key=f"{key_base}_clear", use_container_width=True):
            for op in visiveis:
                st.session_state[f"{key_base}_{op}"] = False
            st.rerun()

    # Inicializa chaves inexistentes (ex.: ao trocar o ano, surgem novas opções)
    for op in visiveis:
        chave = f"{key_base}_{op}"
        if chave not in st.session_state:
            st.session_state[chave] = False

    selecionados: list[str] = []
    lista = st.container(height=altura, border=False)
    with lista:
        for op in visiveis:
            if st.checkbox(op, key=f"{key_base}_{op}", label_visibility="visible"):
                selecionados.append(op)

    st.markdown(
        f"<div class='card-tight' style='font-size:11px;color:#6B7280;text-align:right;'>"
        f"{len(selecionados)} selecionado(s) de {len(opcoes)}</div>",
        unsafe_allow_html=True,
    )
    # Persiste a seleção para o botão de exportação do header
    st.session_state[f"{key_base}_selecionados"] = selecionados
    return selecionados


def _metric_card(rotulo: str, valor: float, sub: str | None = None) -> None:
    """Card de métrica com valor exato (sem arredondar) e aprox. compacta abaixo."""
    valor_cheio = du.formatar_br(valor)
    aprox = du.formatar_br_curto(valor)
    if sub is None:
        sub = f"≈ {aprox}"
    st.markdown(
        f"""
        <div style="background:#FFFFFF;border-radius:16px;padding:12px 14px;
                    box-shadow:6px 6px 12px rgba(174,174,192,0.25),
                               -6px -6px 12px rgba(255,255,255,0.95);margin-bottom:10px;">
            <div style="font-size:11px;font-weight:600;color:#555555;">{rotulo}</div>
            <div style="font-size:15px;font-weight:700;color:#0F4C81;line-height:1.35;
                        word-break:break-word;margin-top:2px;">{valor_cheio}</div>
            <div style="font-size:10.5px;color:#6B7280;margin-top:2px;">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _tabela_descritivo(df: pd.DataFrame, orgaos: list[str], programas: list[str]) -> None:
    """Painel descritivo: tabela agregada por unidade orçamentária e métricas."""
    recorte = du.filtrar(
        df, ano=None, orgaos=orgaos, programas=programas
    )
    if recorte.empty:
        st.info("Nenhum dado para os filtros selecionados.")
        return

    met = du.metricas_totais(recorte)
    col_a, col_b = st.columns(2)
    with col_a:
        _metric_card("Orçamento Inicial", met["inicial"])
        _metric_card("Empenhado", met["empenhado"])
    with col_b:
        _metric_card("Orçamento Atualizado", met["atualizado"])
        pct = f"{met['pct_execucao']:.2f}%"
        st.markdown(
            f"""
            <div style="background:#FFFFFF;border-radius:16px;padding:12px 14px;
                        box-shadow:6px 6px 12px rgba(174,174,192,0.25),
                                   -6px -6px 12px rgba(255,255,255,0.95);margin-bottom:10px;">
                <div style="font-size:11px;font-weight:600;color:#555555;">% Executado</div>
                <div style="font-size:15px;font-weight:700;color:#0F4C81;margin-top:2px;">{pct}</div>
                <div style="font-size:10.5px;color:#6B7280;margin-top:2px;">
                    Realizado ÷ Atualizado × 100
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div style="background:#FFFFFF;border-radius:16px;padding:12px 14px;
                        box-shadow:6px 6px 12px rgba(174,174,192,0.25),
                                   -6px -6px 12px rgba(255,255,255,0.95);margin-bottom:10px;">
                <div style="font-size:11px;font-weight:600;color:#555555;">Realizado</div>
                <div style="font-size:15px;font-weight:700;color:#0F4C81;line-height:1.35;
                            word-break:break-word;margin-top:2px;">{du.formatar_br(met["realizado"])}</div>
                <div style="font-size:10.5px;color:#6B7280;margin-top:2px;">≈ {du.formatar_br_curto(met["realizado"])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("**Detalhamento por Unidade Orçamentária**")
    agg = du.agregar(recorte, [du.COL_UNIDADE])
    agg = agg.head(8).copy()
    agg["% exec."] = (100 * agg[du.COL_REALIZADO] / agg[du.COL_ATUALIZADO]).round(1)
    # Trunca nomes longos para caber no card
    agg[du.COL_UNIDADE] = agg[du.COL_UNIDADE].astype(str).apply(
        lambda x: x[:42] + "…" if len(x) > 42 else x
    )
    tabela = agg[
        [du.COL_UNIDADE, du.COL_ATUALIZADO, du.COL_REALIZADO, "% exec."]
    ].copy()
    tabela.columns = ["Unidade", "Atualizado (R$)", "Realizado (R$)", "% exec."]
    st.dataframe(
        tabela.style.format(
            {"Atualizado (R$)": "{:,.2f}", "Realizado (R$)": "{:,.2f}", "% exec.": "{:.1f}%"}
        ),
        use_container_width=True,
        hide_index=True,
        height=230,
        column_config={
            "Atualizado (R$)": st.column_config.NumberColumn(format="R$ %,.2f"),
            "Realizado (R$)": st.column_config.NumberColumn(format="R$ %,.2f"),
            "% exec.": st.column_config.NumberColumn(format="%.1f%%"),
        },
    )
    if len(agg) > 8:
        st.caption(f"Exibindo as 8 maiores de {len(du.agregar(recorte, [du.COL_UNIDADE]))} unidades.")

    if orgaos:
        st.markdown("**Discriminação por Programa Orçamentário**")
        prog = du.agregar(recorte, [du.COL_PROGRAMA]).copy()
        prog["% exec."] = (100 * prog[du.COL_REALIZADO] / prog[du.COL_ATUALIZADO]).round(1)
        prog[du.COL_PROGRAMA] = prog[du.COL_PROGRAMA].astype(str).apply(
            lambda x: x[:44] + "…" if len(x) > 44 else x
        )
        t_prog = prog[
            [du.COL_PROGRAMA, du.COL_ATUALIZADO, du.COL_REALIZADO, "% exec."]
        ].copy()
        t_prog.columns = ["Programa", "Atualizado (R$)", "Realizado (R$)", "% exec."]
        st.dataframe(
            t_prog.style.format(
                {"Atualizado (R$)": "{:,.2f}", "Realizado (R$)": "{:,.2f}", "% exec.": "{:.1f}%"}
            ),
            use_container_width=True,
            hide_index=True,
            height=300,
            column_config={
                "Atualizado (R$)": st.column_config.NumberColumn(format="R$ %,.2f"),
                "Realizado (R$)": st.column_config.NumberColumn(format="R$ %,.2f"),
                "% exec.": st.column_config.NumberColumn(format="%.1f%%"),
            },
        )
        st.caption(f"{len(prog)} programa(s) no recorte selecionado.")


def render(df: pd.DataFrame) -> None:
    """Renderiza a tela inicial."""
    anos = du.ANOS
    anos_sel = _header(df, anos)

    df_ano = du.filtrar(df, ano=anos_sel)

    col_esq, col_dir = st.columns([1, 1.6], gap="large")

    # --- Coluna esquerda: filtros ---
    with col_esq:
        card_open("Órgão / Ministério")
        orgao_sel = _checkbox_list(df_ano, du.COL_ORGAO, "ini_orgaos", altura=300)
        card_close()

        card_open("Programa Orçamentário")
        programas = du.opcoes(df_ano, du.COL_PROGRAMA)
        prog_sel = _checkbox_list(df_ano, du.COL_PROGRAMA, "ini_programas", altura=300)
        card_close()

    # --- Coluna direita: donut + descritivo ---
    with col_dir:
        card_open("Distribuição do Gasto")
        recorte = du.filtrar(df_ano, orgaos=orgao_sel, programas=prog_sel)
        col_destino = du.COL_PROGRAMA if orgao_sel else du.COL_ORGAO
        if recorte.empty:
            st.info("Selecione filtros para ver o gráfico.")
        else:
            fig = _donut(recorte, col_destino)
            st.plotly_chart(fig, use_container_width=True)
        card_close()

        card_open("Descritivo")
        _tabela_descritivo(df_ano, orgao_sel, prog_sel)
        card_close()
