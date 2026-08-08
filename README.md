# Dashboard — Programas Orçamentários e Ações (Governo Federal 2024–2026)

Dashboard interativo para análise dos gastos públicos federais, com foco em correlações
entre ministérios (órgãos superiores), órgãos subordinados, unidades orçamentárias,
programas, ações e os valores orçamentários (inicial, atualizado, empenhado e realizado).

Construído com **Streamlit + pandas + Plotly** para uso local ou deploy gratuito no
**Streamlit Community Cloud**.

---

## Funcionalidades

### Visão Geral (tela inicial)
- Seletor de exercício (`2024`, `2025`, `2026`)
- Filtro de **Órgão / Ministério** e de **Programa Orçamentário**
- Gráfico de rosca com a distribuição do gasto
- Painel descritivo com métricas e detalhamento por unidade orçamentária
- Exportação do recorte atual em CSV

### Análise Completa (7 visões independentes)
Cada visão possui seus próprios filtros (não compartilham estado com a tela inicial):

1. **Matriz Órgão × Programa** — heatmap mostrando quem financia o quê
2. **Gap Inicial → Atualizado** — impacto de emendas parlamentares por órgão/programa
3. **Função × Grupo de Despesa** — investimento vs custeio (sunburst + barras)
4. **Análise de Execução** — ranking de subexecução (Realizado/Atualizado) e evolução 2024→2026
5. **Ação × Elemento de Despesa** — tree map de como o dinheiro é aplicado
6. **Concentração por Unidade** — funnel de onde o gasto de um tema realmente chega
7. **Tema Agregado (Busca)** — busca por palavras-chave (ex.: `sustent, aliment`) em
   programas, ações, subfunções e órgãos; soma os resultados como um tema rastreável

---

## Execução local

Pré-requisitos: Python 3.10+.

```bash
# 1. (opcional) criar ambiente virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux/macOS

# 2. instalar dependências
pip install -r requirements.txt

# 3. rodar o app
streamlit run app.py
```

O app abre em `http://localhost:8501`.

> **Dica de desempenho:** na primeira execução o app gera um arquivo `orcamento.parquet`
> (versão otimizada do CSV, ~3 MB) na raiz do projeto. Se o CSV for atualizado, o Parquet
> é regenerado automaticamente. Para regenerar manualmente: `python -c "import data_utils; data_utils.build_parquet()"`.

---

## Deploy no Streamlit Community Cloud (gratuito)

1. Crie um repositório no GitHub e envie os arquivos deste projeto
   (incluindo `Orçamento Total.csv` e `orcamento.parquet`).
2. Acesse <https://share.streamlit.io> e clique em **Create app**.
3. Conecte o repositório, escolha o branch e o arquivo principal (`app.py`).
4. Em **Advanced settings**, defina a versão do Python (3.11) e salve.
5. O app fica disponível em uma URL pública. Para limitar acesso aos 4 usuários,
   ative **Authentication** (login por email) nas configurações do app.
6. A cada `git push`, o Cloud faz o redeploy automaticamente.

### Dados e reprodutibilidade
- Fonte dos dados: arquivo `Orçamento Total.csv` (despesas do Governo Federal).
- A descrição de cada coluna está em `descrição dos dados.txt`.
- A visão **Tema Agregado (Busca)** documenta os programas componentes de cada tema,
  tornando os resultados replicáveis para o mestrado.

---

## Estrutura do projeto

```
app.py                 # Ponto de entrada e navegação (Visão Geral ⇄ Análise Completa)
views_inicial.py       # Tela inicial: cards de filtro, donut e descritivo
views_analise.py       # Aba 'Análise Completa' com as 7 visões
data_utils.py          # Carga cacheada, Parquet, agregações e busca por tema
style.py               # CSS customizado (neumorphism, scrollbar em pílula)
Orçamento Total.csv    # Dados brutos
descrição dos dados.txt# Documentação das colunas
dashboard_design_guide.md # Especificação de design e requisitos visuais
```
