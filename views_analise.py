"""Aba 'Análise Completa' — sub-visões com filtros independentes.

1. Tipo de Ação × Elemento de Despesa
2. Concentração por Unidade Orçamentária
3. Tema Agregado (busca por palavra-chave)
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import data_utils as du
import style

CORES = ["#0F4C81", "#2E86AB", "#4CAF50", "#F5A623", "#E86A6A", "#9B59B6"]


def _filtros_comuns(df: pd.DataFrame, chave: str, multi_ano: bool = False) -> dict:
    """Widgets compartilhados (ano + órgão + programa) com chaves únicas.

    ``multi_ano=True`` usa multiselect de exercícios (múltiplos anos).
    """
    col1, col2, col3 = st.columns([1.2, 1.4, 1.4])
    with col1:
        if multi_ano:
            ano = st.multiselect(
                "Exercício(s)",
                du.ANOS,
                default=[du.ANOS[-1]],
                key=f"{chave}_ano",
            )
        else:
            ano = st.selectbox("Exercício", du.ANOS, key=f"{chave}_ano")
    with col2:
        orgaos = st.multiselect(
            "Órgão / Ministério",
            du.opcoes(df, du.COL_ORGAO),
            key=f"{chave}_orgaos",
            placeholder="Todos",
        )
    with col3:
        programas = st.multiselect(
            "Programa Orçamentário",
            du.opcoes(df, du.COL_PROGRAMA),
            key=f"{chave}_programas",
            placeholder="Todos",
        )
    return {"ano": ano, "orgaos": orgaos, "programas": programas}


def _apply(df: pd.DataFrame, f: dict) -> pd.DataFrame:
    return du.filtrar(df, ano=f["ano"], orgaos=f["orgaos"], programas=f["programas"])


def _metric_card(rotulo: str, valor: float) -> None:
    """Card de métrica com valor exato (sem arredondar) e aprox. compacta abaixo."""
    valor_cheio = du.formatar_br(valor)
    aprox = du.formatar_br_curto(valor)
    st.markdown(
        f"""
        <div style="background:#FFFFFF;border-radius:16px;padding:12px 14px;
                    box-shadow:6px 6px 12px rgba(174,174,192,0.25),
                               -6px -6px 12px rgba(255,255,255,0.95);margin-bottom:10px;">
            <div style="font-size:11px;font-weight:600;color:#555555;">{rotulo}</div>
            <div style="font-size:15px;font-weight:700;color:#0F4C81;line-height:1.35;
                        word-break:break-word;margin-top:2px;">{valor_cheio}</div>
            <div style="font-size:10.5px;color:#6B7280;margin-top:2px;">≈ {aprox}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------------------------------
# 5. Tipo de Ação × Elemento de Despesa
# --------------------------------------------------------------------------
def _v5_acao_elemento(df: pd.DataFrame) -> None:
    f = _filtros_comuns(df, "v5", multi_ano=True)
    rec = _apply(df, f)
    if rec.empty:
        st.info("Sem dados para os filtros.")
        return

    metrica = du.COL_REALIZADO if st.toggle("Usar realizado", value=True, key="v5_toggle") else du.COL_ATUALIZADO
    agg = rec.groupby([du.COL_ACAO, du.COL_ELEMENTO])[metrica].sum().reset_index()
    top_acoes = rec.groupby(du.COL_ACAO)[metrica].sum().nlargest(8).index
    agg = agg[agg[du.COL_ACAO].isin(top_acoes)]

    # Prepara hierarquia para o treemap com valores e textos formatados
    total = agg[metrica].sum() or 1
    linhas: list[dict] = []
    for acao in agg[du.COL_ACAO].drop_duplicates():
        sub = agg[agg[du.COL_ACAO] == acao]
        acao_total = sub[metrica].sum()
        linhas.append({
            "label": acao,
            "parent": "",
            "valor": acao_total,
            "texto": du.formatar_br(acao_total),
            "pct": 100 * acao_total / total,
        })
        for _, r in sub.iterrows():
            linhas.append({
                "label": r[du.COL_ELEMENTO],
                "parent": acao,
                "valor": r[metrica],
                "texto": du.formatar_br(r[metrica]),
                "pct": 100 * r[metrica] / total,
            })
    df_linhas = pd.DataFrame(linhas)

    fig = go.Figure(go.Treemap(
        labels=df_linhas["label"],
        parents=df_linhas["parent"],
        values=df_linhas["valor"],
        customdata=df_linhas[["texto", "pct"]],
        branchvalues="total",
        textinfo="none",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Valor: %{customdata[0]}<br>"
            "Participação: %{customdata[1]:.2f}%<extra></extra>"
        ),
        marker=dict(
            colors=CORES * 3,
            line=dict(color="#FFFFFF", width=1.5),
        ),
        tiling=dict(pad=2),
    ))
    fig.update_layout(
        height=580,
        margin=dict(l=10, r=10, t=30, b=10),
        font=dict(family=style.FONTE, color="#333333"),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        "Tree map: ação orçamentária → elemento de despesa. A área é proporcional ao valor; "
        "passe o mouse sobre os blocos para ver o valor total e a participação."
    )


# --------------------------------------------------------------------------
# 6. Concentração por Unidade Orçamentária
# --------------------------------------------------------------------------
def _v6_unidade(df: pd.DataFrame) -> None:
    f = _filtros_comuns(df, "v6")
    rec = _apply(df, f)
    if rec.empty:
        st.info("Sem dados para os filtros.")
        return

    nivel = st.selectbox(
        "Agrupar por",
        [du.COL_SUB, du.COL_UNIDADE],
        format_func=lambda c: "Órgão Subordinado" if c == du.COL_SUB else "Unidade Orçamentária",
        key="v6_nivel",
    )
    agg = du.agregar(rec, [du.COL_ORGAO, nivel]).head(20)
    total = agg[du.COL_ATUALIZADO].sum() or 1
    agg["% do total"] = (100 * agg[du.COL_ATUALIZADO] / total).round(2)
    agg["% cumulativo"] = agg["% do total"].cumsum().round(2)

    fig = go.Figure(go.Funnel(
        y=agg[nivel].astype(str),
        x=agg[du.COL_ATUALIZADO],
        textinfo="value+percent initial",
        marker_color=CORES[0],
    ))
    fig.update_layout(
        height=560,
        title="Concentração do gasto por unidade (funnel)",
        font=dict(family=style.FONTE, color="#333333"),
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=60, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)

    tabela = agg[[du.COL_ORGAO, nivel, du.COL_ATUALIZADO, "% do total", "% cumulativo"]].copy()
    tabela[du.COL_ATUALIZADO] = tabela[du.COL_ATUALIZADO].map(du.formatar_br_curto)
    tabela.columns = ["Órgão", "Unidade", "Atualizado", "% do total", "% acumulado"]
    st.dataframe(tabela, use_container_width=True, hide_index=True)


# --------------------------------------------------------------------------
# 7. Tema Agregado (busca por palavra-chave)
# --------------------------------------------------------------------------
TEMAS_SUGERIDOS = {
    "Produção sustentável de alimentos": ["sustent", "aliment", "agroecologia", "agricultura familiar"],
    "Segurança alimentar e combate à fome": ["segurança alimentar", "combate a fome", "alimentar"],
    "Meio ambiente e clima": ["ambiental", "mudança do clima", "biodiversidade", "desmatamento", "recursos hídricos"],
    "Ciência e inovação agropecuária": ["pesquisa", "inovação agropecuária", "desenvolvimento tecnológico"],
}


def _v7_tema(df: pd.DataFrame) -> None:
    st.markdown("Busque por **palavras-chave** em programas, ações, subfunções e órgãos. O resultado soma "
                "todos os itens encontrados como um **tema agregado**, com a lista de componentes para "
                "rastreabilidade (replicável na pesquisa).")

    col1, col2 = st.columns([1.4, 1])
    with col1:
        tema = st.text_input(
            "Busca por termos (separados por vírgula)",
            value="sustent, aliment",
            key="v7_termos",
            help="Ex.: sustent, aliment, agro, fome, clima, água, pesca",
        )
    with col2:
        pre = st.selectbox(
            "Ou use um tema pronto",
            ["—"] + list(TEMAS_SUGERIDOS.keys()),
            key="v7_pre",
        )

    termos = tema
    if pre != "—":
        termos = ", ".join(TEMAS_SUGERIDOS[pre])

    with st.expander("Filtros adicionais", expanded=False):
        f = _filtros_comuns(df, "v7")

    rec = _apply(df, f)
    rec = du.buscar_tema(rec, [t.strip() for t in termos.split(",") if t.strip()])
    if rec.empty:
        st.info("Nenhum item encontrado para esses termos.")
        return

    met = du.metricas_totais(rec)
    col_a, col_b = st.columns(2)
    with col_a:
        _metric_card("Orçamento Atualizado", met["atualizado"])
        _metric_card("Realizado", met["realizado"])
    with col_b:
        _metric_card("Empenhado", met["empenhado"])
        st.markdown(
            f"""
            <div style="background:#FFFFFF;border-radius:16px;padding:12px 14px;
                        box-shadow:6px 6px 12px rgba(174,174,192,0.25),
                                   -6px -6px 12px rgba(255,255,255,0.95);margin-bottom:10px;">
                <div style="font-size:11px;font-weight:600;color:#555555;">% Execução</div>
                <div style="font-size:15px;font-weight:700;color:#0F4C81;margin-top:2px;">{met['pct_execucao']:.2f}%</div>
                <div style="font-size:10.5px;color:#6B7280;margin-top:2px;">
                    Realizado ÷ Atualizado × 100
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("**Programas componentes do tema**")
    comp = rec.groupby([du.COL_PROGRAMA, du.COL_ORGAO])[du.VALOR_COLS].sum().reset_index()
    comp["% exec."] = (100 * comp[du.COL_REALIZADO] / comp[du.COL_ATUALIZADO]).round(1)
    comp = comp.sort_values(du.COL_ATUALIZADO, ascending=False)
    tabela = comp[[du.COL_PROGRAMA, du.COL_ORGAO, du.COL_ATUALIZADO, du.COL_REALIZADO, "% exec."]].copy()
    tabela.columns = ["Programa", "Órgão", "Atualizado (R$)", "Realizado (R$)", "% exec."]
    st.dataframe(
        tabela.style.format(
            {"Atualizado (R$)": "{:,.2f}", "Realizado (R$)": "{:,.2f}", "% exec.": "{:.1f}%"}
        ),
        use_container_width=True,
        hide_index=True,
    )

    st.download_button(
        "Exportar tema (CSV)",
        data=rec.to_csv(index=False, sep=";").encode("utf-8-sig"),
        file_name="tema_agregado.csv",
        mime="text/csv",
        key="v7_download",
    )


# --------------------------------------------------------------------------
# Renderizador principal
# --------------------------------------------------------------------------
SUB_VIEWS = [
    ("Ação × Elemento de Despesa", _v5_acao_elemento),
    ("Concentração por Unidade", _v6_unidade),
    ("Tema Agregado (Busca)", _v7_tema),
]


def render(df: pd.DataFrame) -> None:
    """Renderiza a aba 'Análise Completa' com sub-abas."""
    st.markdown(
        '<div class="card"><div class="card-title">ANÁLISE COMPLETA</div>'
        '<div class="card-title-line"></div></div>',
        unsafe_allow_html=True,
    )
    labels = [v[0] for v in SUB_VIEWS]
    aba = st.radio("Visões", labels, horizontal=True, label_visibility="collapsed")
    for nome, fn in SUB_VIEWS:
        if aba == nome:
            st.markdown("---")
            fn(df)
            break
