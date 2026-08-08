"""Exportação em PDF de um resumo do dashboard.

Gera um documento com: título, filtros aplicados, métricas (valores
integrais), gráfico de rosca (via matplotlib) e a lista de itens filtrados.
"""

from __future__ import annotations

import io
from datetime import datetime

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

import data_utils as du

CORES = ["#0F4C81", "#2E86AB", "#4CAF50", "#F5A623", "#E86A6A", "#9B59B6",
         "#16A085", "#F06292", "#5D6D7E", "#E67E22", "#7FB3D5", "#AF601A",
         "#839192", "#C0392B", "#2980B9"]

AZUL = colors.HexColor("#0F4C81")
CINZA = colors.HexColor("#4A5568")
LINHA = colors.HexColor("#E5E7EB")
BRANCO = colors.white


def _donut_img(df: pd.DataFrame, col: str, metrica: str) -> Image:
    """Gera imagem PNG do donut (matplotlib) preservando a proporção."""
    agg = df.groupby(col)[metrica].sum().sort_values(ascending=False).head(8)
    outros = df[~df[col].isin(agg.index)]
    if not outros.empty:
        agg = pd.concat([agg, pd.Series({f"OUTROS ({outros[metrica].sum():,.0f})": outros[metrica].sum()})])
    agg = agg[agg > 0]
    if agg.empty:
        raise ValueError("Sem dados para o gráfico.")

    # Figura quadrada: o donut é sempre circular (evita distorção)
    fig, ax = plt.subplots(figsize=(7.2, 5.6), dpi=140)
    cores = CORES[: len(agg)]
    wedges, _, autotexts = ax.pie(
        agg.values,
        labels=None,
        colors=cores,
        startangle=90,
        counterclock=False,
        autopct=lambda p: f"{p:.1f}%",
        pctdistance=0.75,
        wedgeprops=dict(width=0.45, edgecolor="#FFFFFF", linewidth=2),
        radius=1.0,
    )
    for at in autotexts:
        at.set_color("#FFFFFF")
        at.set_fontsize(8.5)
        at.set_fontweight("bold")
    ax.legend(
        wedges,
        [f"{k}" for k in agg.index],
        loc="center left",
        bbox_to_anchor=(1.04, 0.5),
        fontsize=8,
        frameon=False,
        borderaxespad=0.4,
    )
    ax.set_aspect("equal")
    ax.text(0, 0, f"{du.formatar_br_curto(agg.sum())}", ha="center", va="center",
            fontsize=12, color="#0F4C81", fontweight="bold")
    fig.subplots_adjust(left=0.02, right=0.68, top=0.98, bottom=0.02)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor="#FFFFFF")
    plt.close(fig)
    buf.seek(0)
    # Calcula a proporção real da imagem para não distorcer no PDF
    from PIL import Image as PILImage

    w_px, h_px = PILImage.open(buf).size
    largura = 160 * mm
    altura = largura * h_px / w_px
    buf.seek(0)
    return Image(buf, width=largura, height=altura)


def _estilos() -> dict:
    base = getSampleStyleSheet()
    return {
        "titulo": ParagraphStyle(
            "Titulo", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=17, textColor=AZUL, alignment=1, spaceAfter=4,
        ),
        "subtitulo": ParagraphStyle(
            "Subtitulo", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=10, textColor=AZUL, alignment=1, spaceAfter=10,
        ),
        "secao": ParagraphStyle(
            "Secao", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=12, textColor=AZUL, spaceBefore=10, spaceAfter=6,
        ),
        "normal": ParagraphStyle(
            "Normal", parent=base["Normal"], fontName="Helvetica",
            fontSize=9, textColor=CINZA, leading=12,
        ),
        "celula": ParagraphStyle(
            "Celula", parent=base["Normal"], fontName="Helvetica",
            fontSize=7.5, leading=9.5, wordWrap="CJK",
        ),
        "celula_bold": ParagraphStyle(
            "CelulaBold", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=7.5, leading=9.5, wordWrap="CJK",
        ),
        "rodape": ParagraphStyle(
            "Rodape", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=7.5, textColor=CINZA, alignment=1,
        ),
    }


def _tabela_filtros(anos, orgaos, programas, st_estilos: dict) -> Table:
    def linha(rotulo, itens):
        texto = "; ".join(itens) if itens else "Todos"
        return [
            Paragraph(rotulo, st_estilos["celula_bold"]),
            Paragraph(texto, st_estilos["celula"]),
        ]

    dados = [
        linha("Exercício(s)", [str(a) for a in anos]),
        linha("Órgão / Ministério", orgaos),
        linha("Programa Orçamentário", programas),
    ]
    t = Table(dados, colWidths=[42 * mm, 148 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF2F7")),
        ("GRID", (0, 0), (-1, -1), 0.4, LINHA),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [BRANCO, colors.HexColor("#F8FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def _tabela_metricas(met: dict, st_estilos: dict) -> Table:
    def v(texto):
        return Paragraph(texto, st_estilos["celula"])

    dados = [
        [Paragraph("Métrica", st_estilos["celula_bold"]), Paragraph("Valor", st_estilos["celula_bold"])],
        [Paragraph("Orçamento Inicial", st_estilos["celula_bold"]), v(du.formatar_br(met["inicial"]))],
        [Paragraph("Orçamento Atualizado", st_estilos["celula_bold"]), v(du.formatar_br(met["atualizado"]))],
        [Paragraph("Empenhado", st_estilos["celula_bold"]), v(du.formatar_br(met["empenhado"]))],
        [Paragraph("Realizado", st_estilos["celula_bold"]), v(du.formatar_br(met["realizado"]))],
        [Paragraph("% Execução", st_estilos["celula_bold"]), v(f"{met['pct_execucao']:.2f}%")],
    ]
    t = Table(dados, colWidths=[55 * mm, 75 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("TEXTCOLOR", (0, 0), (-1, 0), BRANCO),
        ("GRID", (0, 0), (-1, -1), 0.4, LINHA),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [BRANCO, colors.HexColor("#F8FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def _tabela_itens(df: pd.DataFrame, st_estilos: dict) -> Table:
    """Lista de itens filtrados agregados por unidade orçamentária.

    Valores integrais, nomes quebram linha e a tabela quebra páginas.
    """
    agg = du.agregar(df, [du.COL_UNIDADE]).head(20).copy()
    if agg.empty:
        return Table([["Nenhum item para os filtros selecionados."]])

    agg["% exec."] = (100 * agg[du.COL_REALIZADO] / agg[du.COL_ATUALIZADO]).round(1)
    agg["Atualizado"] = agg[du.COL_ATUALIZADO].map(du.formatar_br)
    agg["Realizado"] = agg[du.COL_REALIZADO].map(du.formatar_br)

    def P(texto):
        return Paragraph(texto, st_estilos["celula"])

    dados = [
        [
            Paragraph("Unidade Orçamentária", st_estilos["celula_bold"]),
            Paragraph("Atualizado (R$)", st_estilos["celula_bold"]),
            Paragraph("Realizado (R$)", st_estilos["celula_bold"]),
            Paragraph("% exec.", st_estilos["celula_bold"]),
        ]
    ]
    for _, r in agg.iterrows():
        dados.append([
            P(r[du.COL_UNIDADE]),
            P(r["Atualizado"]),
            P(r["Realizado"]),
            P(f"{r['% exec.']:.1f}%"),
        ])

    t = Table(dados, colWidths=[82 * mm, 38 * mm, 38 * mm, 22 * mm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("TEXTCOLOR", (0, 0), (-1, 0), BRANCO),
        ("GRID", (0, 0), (-1, -1), 0.4, LINHA),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [BRANCO, colors.HexColor("#F8FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def _tabela_programas(df: pd.DataFrame, st_estilos: dict) -> Table:
    """Discriminação por programa orçamentário (todas as linhas do recorte)."""
    agg = du.agregar(df, [du.COL_PROGRAMA]).copy()
    if agg.empty:
        return Table([["Nenhum programa para os filtros selecionados."]])

    agg["% exec."] = (100 * agg[du.COL_REALIZADO] / agg[du.COL_ATUALIZADO]).round(1)
    agg["Atualizado"] = agg[du.COL_ATUALIZADO].map(du.formatar_br)
    agg["Realizado"] = agg[du.COL_REALIZADO].map(du.formatar_br)

    def P(texto):
        return Paragraph(texto, st_estilos["celula"])

    dados = [
        [
            Paragraph("Programa Orçamentário", st_estilos["celula_bold"]),
            Paragraph("Atualizado (R$)", st_estilos["celula_bold"]),
            Paragraph("Realizado (R$)", st_estilos["celula_bold"]),
            Paragraph("% exec.", st_estilos["celula_bold"]),
        ]
    ]
    for _, r in agg.iterrows():
        dados.append([
            P(r[du.COL_PROGRAMA]),
            P(r["Atualizado"]),
            P(r["Realizado"]),
            P(f"{r['% exec.']:.1f}%"),
        ])

    t = Table(dados, colWidths=[82 * mm, 38 * mm, 38 * mm, 22 * mm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("TEXTCOLOR", (0, 0), (-1, 0), BRANCO),
        ("GRID", (0, 0), (-1, -1), 0.4, LINHA),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [BRANCO, colors.HexColor("#F8FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def gerar_pdf(
    df: pd.DataFrame,
    anos: list[int],
    orgaos: list[str],
    programas: list[str],
    col_grafico: str,
) -> bytes:
    """Gera o PDF do resumo atual e retorna os bytes."""
    rec = du.filtrar(df, ano=anos, orgaos=orgaos, programas=programas)
    met = du.metricas_totais(rec)

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="Resumo do Dashboard — Programas Orçamentários e Ações",
        allowSplitting=1,
    )
    s = _estilos()
    story = []

    story.append(Paragraph("PROGRAMA ORÇAMENTÁRIOS E AÇÕES", s["titulo"]))
    story.append(Paragraph("GOVERNO FEDERAL 2024-2026 — RESUMO EXECUTIVO", s["subtitulo"]))
    story.append(Paragraph(f"Gerado em {datetime.now().strftime('%d/%m/%Y às %H:%M')}", s["normal"]))
    story.append(Spacer(1, 6))

    story.append(Paragraph("Filtros aplicados", s["secao"]))
    story.append(_tabela_filtros(anos, orgaos, programas, s))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Valores do recorte", s["secao"]))
    story.append(_tabela_metricas(met, s))
    story.append(Spacer(1, 8))

    if not rec.empty:
        story.append(Paragraph("Distribuição do gasto", s["secao"]))
        try:
            story.append(_donut_img(rec, col_grafico, du.COL_ATUALIZADO))
        except Exception:
            story.append(Paragraph("Não foi possível gerar o gráfico.", s["normal"]))
        story.append(Spacer(1, 8))

    if orgaos:
        story.append(Paragraph("Discriminação por Programa Orçamentário", s["secao"]))
        story.append(_tabela_programas(rec, s))
        story.append(Spacer(1, 8))

    story.append(Paragraph("Lista de itens filtrados (por unidade orçamentária)", s["secao"]))
    story.append(_tabela_itens(rec, s))

    doc.build(story)
    buf.seek(0)
    return buf.getvalue()
