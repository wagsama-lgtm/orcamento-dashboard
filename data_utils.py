"""Camada de dados do dashboard de orçamento público.

Carrega o CSV (cacheado), normaliza os tipos e fornece agregações
hierárquicas e busca por tema para todas as visões do dashboard.
"""

from __future__ import annotations

import os
import unicodedata

import pandas as pd
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "Orçamento Total.csv")
PARQUET_PATH = os.path.join(BASE_DIR, "orcamento.parquet")

# Constantes de colunas (evita erros de digitação e facilita manutenção)
COL_ANO = "EXERCÍCIO"
COL_ORGAO = "NOME ÓRGÃO SUPERIOR"
COL_SUB = "NOME ÓRGÃO SUBORDINADO"
COL_UNIDADE = "NOME UNIDADE ORÇAMENTÁRIA"
COL_FUNCAO = "NOME FUNÇÃO"
COL_SUBFUNCAO = "NOME SUBFUNÇÃO"
COL_PROGRAMA = "NOME PROGRAMA ORÇAMENTÁRIO"
COL_ACAO = "NOME AÇÃO"
COL_CAT_ECON = "NOME CATEGORIA ECONÔMICA"
COL_GRUPO = "NOME GRUPO DE DESPESA"
COL_ELEMENTO = "NOME ELEMENTO DE DESPESA"

COL_INICIAL = "ORÇAMENTO INICIAL (R$)"
COL_ATUALIZADO = "ORÇAMENTO ATUALIZADO (R$)"
COL_EMPENHADO = "ORÇAMENTO EMPENHADO (R$)"
COL_REALIZADO = "ORÇAMENTO REALIZADO (R$)"

VALOR_COLS = [COL_INICIAL, COL_ATUALIZADO, COL_EMPENHADO, COL_REALIZADO]

COL_LABELS = {
    COL_INICIAL: "Inicial",
    COL_ATUALIZADO: "Atualizado",
    COL_EMPENHADO: "Empenhado",
    COL_REALIZADO: "Realizado",
}

ANOS = [2024, 2025, 2026]

# Nomes de colunas que variam por acento/codepage no console — não usar.
_TEXT_COLS = [
    COL_ORGAO,
    COL_SUB,
    COL_UNIDADE,
    COL_FUNCAO,
    COL_SUBFUNCAO,
    COL_PROGRAMA,
    COL_ACAO,
    COL_CAT_ECON,
    COL_GRUPO,
    COL_ELEMENTO,
]


@st.cache_data(show_spinner=False)
def _read_raw_csv() -> pd.DataFrame:
    """Lê o CSV bruto uma única vez (cacheado em memória)."""
    return pd.read_csv(CSV_PATH, sep=";", encoding="utf-8-sig", decimal=",")


def _normalize(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza tipos, textos e colunas derivadas."""
    df = df.copy()
    for col in _TEXT_COLS:
        df[col] = df[col].astype("string").str.strip()
    for col in VALOR_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
    # Coluna derivada: percentual de execução calculado (evita depender da coluna texto)
    df["% EXECUÇÃO"] = (
        100 * df[COL_REALIZADO] / df[COL_ATUALIZADO]
    ).replace([float("inf")], float("nan")).round(2)
    return df


@st.cache_data(show_spinner="Carregando dados do orçamento...")
def load_data() -> pd.DataFrame:
    """Carrega e normaliza o dataframe completo de orçamento.

    Usa o Parquet otimizado quando disponível (mais rápido no deploy Cloud);
    caso contrário, lê o CSV e o converte.
    """
    if os.path.exists(PARQUET_PATH):
        try:
            if os.path.getmtime(PARQUET_PATH) >= os.path.getmtime(CSV_PATH):
                return _normalize(pd.read_parquet(PARQUET_PATH))
        except Exception:
            pass
    df = _normalize(_read_raw_csv())
    try:
        df.to_parquet(PARQUET_PATH, index=False)
    except Exception:
        pass  # falha em gerar Parquet não impede o app
    return df


def build_parquet() -> None:
    """Gera o arquivo Parquet otimizado a partir do CSV (para deploy Cloud)."""
    df = _normalize(_read_raw_csv())
    df.to_parquet(PARQUET_PATH, index=False)


def opcoes(df: pd.DataFrame, col: str) -> list[str]:
    """Lista ordenada de valores únicos de uma coluna de texto."""
    return sorted(df[col].dropna().unique().tolist())


def normalizar(texto: str) -> str:
    """Remove acentos e normaliza para minúsculas (busca tolerante)."""
    return "".join(
        c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn"
    ).lower()


def filtrar(
    df: pd.DataFrame,
    ano: int | list[int] | None = None,
    orgaos: list[str] | None = None,
    programas: list[str] | None = None,
    temas: list[str] | None = None,
    acoes: list[str] | None = None,
) -> pd.DataFrame:
    """Aplica filtros combinados sobre o dataframe.

    ``ano`` pode ser um valor único ou uma lista de exercícios.
    """
    out = df
    if ano is not None:
        anos = ano if isinstance(ano, (list, tuple, set)) else [ano]
        out = out[out[COL_ANO].isin(anos)]
    if orgaos:
        out = out[out[COL_ORGAO].isin(orgaos)]
    if programas:
        out = out[out[COL_PROGRAMA].isin(programas)]
    if temas:
        mask = out[COL_PROGRAMA].fillna("").str.upper().str.contains(
            "|".join([t.upper() for t in temas]), regex=True
        )
        out = out[mask]
    if acoes:
        out = out[out[COL_ACAO].isin(acoes)]
    return out


def agregar(df: pd.DataFrame, colunas: list[str]) -> pd.DataFrame:
    """Agrega por uma ou mais colunas somando as quatro métricas de valor."""
    return (
        df.groupby(colunas, dropna=False)[VALOR_COLS]
        .sum()
        .reset_index()
        .sort_values(COL_ATUALIZADO, ascending=False)
    )


def formatar_br(valor: float) -> str:
    """Formata valor em R$ no padrão brasileiro (R$ 12.345,67)."""
    if pd.isna(valor) or valor == 0:
        return "R$ 0,00"
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_br_curto(valor: float) -> str:
    """Formata valor em unidades compactas (1,2 bi / 345 mi / 12,3 mil)."""
    if pd.isna(valor) or valor == 0:
        return "R$ 0"
    negativo = valor < 0
    v = abs(valor)
    if v >= 1e12:
        txt = f"R$ {v/1e12:,.2f} tri"
    elif v >= 1e9:
        txt = f"R$ {v/1e9:,.2f} bi"
    elif v >= 1e6:
        txt = f"R$ {v/1e6:,.1f} mi"
    elif v >= 1e3:
        txt = f"R$ {v/1e3:,.0f} mil"
    else:
        txt = f"R$ {v:,.0f}"
    txt = txt.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"-{txt}" if negativo else txt


def buscar_tema(df: pd.DataFrame, termos: list[str]) -> pd.DataFrame:
    """Filtra por palavra-chave em programa, ação e subfunção.

    Retorna dataframe filtrado e é usado na visão 'Tema Agregado'.
    """
    if not termos:
        return df
    padrao = "|".join([t.strip().upper() for t in termos if t.strip()])
    if not padrao:
        return df
    mask = (
        df[COL_PROGRAMA].fillna("").str.upper().str.contains(padrao, regex=True)
        | df[COL_ACAO].fillna("").str.upper().str.contains(padrao, regex=True)
        | df[COL_SUBFUNCAO].fillna("").str.upper().str.contains(padrao, regex=True)
        | df[COL_ORGAO].fillna("").str.upper().str.contains(padrao, regex=True)
        | df[COL_SUB].fillna("").str.upper().str.contains(padrao, regex=True)
    )
    return df[mask]


def metricas_totais(df: pd.DataFrame) -> dict[str, float]:
    """Resumo das quatro métricas + % de execução para um recorte."""
    s = df[VALOR_COLS].sum()
    pct = (100 * s[COL_REALIZADO] / s[COL_ATUALIZADO]) if s[COL_ATUALIZADO] else 0.0
    return {
        "inicial": s[COL_INICIAL],
        "atualizado": s[COL_ATUALIZADO],
        "empenhado": s[COL_EMPENHADO],
        "realizado": s[COL_REALIZADO],
        "pct_execucao": round(pct, 2),
    }
