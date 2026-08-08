# Especificação de Design e Requisitos Visuais - Dashboard: Programa Orçamentários e Ações

Este documento serve como um guia técnico e especificação UI/UX detalhada para o desenvolvimento do dashboard de **Programa Orçamentários e Ações (Governo Federal 2024-2026)**. Ele foi elaborado para que agentes de IA de programação ou desenvolvedores possam replicar fielmente a interface, componentes e comportamentos.

---

## 1. Visão Geral da Interface (Layout & Grid)

* **Estilo Visual**: *Soft UI / Modern Dashboard* com visual limpo, bordas bastante arredondadas e sombras suaves para separar os cards do fundo.
* **Cor de Fundo da Tela**: Cinza claro neutro (`#EFEFEF` / `#E5E7EB`).
* **Estrutura de Layout**:
  * **Header Superior**: Título principal centralizado, seletor de ano à esquerda e botão de ação (compartilhar/exportar) no canto superior direito.
  * **Grade de Conteúdo (Grid de 2 Colunas / 2 Linhas)**:
    * **Coluna 1 (Esquerda - 35% a 40% da largura)**:
      * Card 1 (Topo): Filtro de *Órgão/Ministério*
      * Card 3 (Base): Filtro de *Programa Orçamentário*
    * **Coluna 2 (Direita - 60% a 65% da largura)**:
      * Card 2 (Topo): Gráfico Principal de Rosca (*Donut Chart*)
      * Card 4 (Base): Painel de Detalhes (*Descritivo*)

---

## 2. Paleta de Cores e Tipografia

### 2.1. Tipografia
* **Família Tipográfica**: Sans-serif moderna e legível (ex: *Inter*, *Roboto*, *Open Sans* ou *Segoe UI*).
* **Pesos de Fonte**:
  * Título Principal: **Bold / Extra-Bold (700-800)**, em caixa alta.
  * Subtítulo: **Semi-Bold / Bold (600-700)**, em caixa alta.
  * Rótulos de Seção: **Bold (700)**, misto ou caixa alta/baixa.
  * Itens de Lista/Texto: **Regular / Medium (400-500)**.

### 2.2. Paleta de Cores (Design System)
* **Fundo do Dashboard**: `#EEEEEE` / `#E9ECEF`
* **Fundo dos Cards**: `#FFFFFF` (Branco puro)
* **Texto Principal / Títulos do Header**: Azul Escuro / Azul Marinho (`#00428B` ou `#0F4C81`)
* **Texto Secundário / Labels**: Cinza Escuro (`#333333` / `#4A5568`)
* **Ícone de Ação (Compartilhar)**: Cinza Médio (`#6B7280`)



## 3. Especificação Detalhada dos Componentes

### 3.1. Cabeçalho (Header)
* **Título Centralizado**:
  * Linha 1: `PROGRAMA ORÇAMENTÁRIOS E AÇÕES` (Azul Escuro, Fonte ~22px a 26px, Bold)
  * Linha 2: `GOVERNO FEDERAL 2024-2026` (Azul Escuro, Fonte ~14px a 16px, Medium/Bold)
* **Filtro de Ano (Top-Left)**:
  * Componente: Radio Buttons ou Segmented Control em formato circular.
  * Opções: `2024`, `2025`, `2026`.
  * Estado Selecionado: Círculo preenchido/destacado com texto em azul escuro e negrito.
* **Botão de Exportação/Compartilhamento (Top-Right)**:
  * Ícone: Seta curva para a direita (Share/Export).
  * Cor: Cinza escuro/médio (`#555555`).

### 3.2. Cards/Painéis (Estilo Base)
* **Fundo**: `#FFFFFF`
* **Border Radius**: `16px` a `24px` (Cantos bastante arredondados).
* **Sombras (Box Shadow)**: Sombra suave e espalhada (ex: `0 10px 25px -5px rgba(0, 0, 0, 0.08)`).
* **Padding Interno**: `20px` a `24px`.

### 3.3. Painel 1: Filtro "Órgão / ministério" (Topo Esquerdo)
* **Título do Card**: `Órgão/ministério` (Alinhado à esquerda, tom cinza/preto escuro).
* **Barra de Rolagem Customizada**:
  * Scrollbar vertical espessa com cantos arredondados (pílula).
  * Trilho (*track*) em tom cinza muito claro.
  * Puxador (*thumb*) destacado em cinza claro/médio arredondado.

### 3.4. Painel 2: Gráfico Principal (Topo Direito)
* **Tipo**: Gráfico de Rosca (*Donut Chart*).
* **Orifício Central**: Diâmetro interno de aproximadamente 50% a 60% do raio total.
* **Rótulos (Labels)**:
  * Percentuais exibidos diretamente dentro das fatias maiores (`27.5%`, `23.5%`, `18.7%`, `14.7%`).
  * Fonte das porcentagens: Pequena, cor escura para contraste ou branca dependendo da fatia.

### 3.5. Painel 3: Filtro "Programa orçamentário" (Base Esquerda)
* **Título do Card**: `Programa orçamentário`
* **Lista de Itens**:
  * `Operações`
  * `programa X`
  * `bolsas de auxílio`
  * `enfrentamento`
* Possui a mesma barra de rolagem customizada em pílula na lateral direita.

### 3.6. Painel 4: "Descritivo" (Base Direita)
* **Título do Card**: `Descritivo`
* **Área de Conteúdo**: Espaço reservado (*placeholder*) para exibir informações detalhadas, textos explicativos ou tabelas com base nos filtros selecionados nos outros painéis.
* Possui a mesma barra de rolagem estilizada.

---


## 4. Instruções de Prompt / Diretrizes para o Agente de IA


1. **Estilização dos Cards**: Garanta que todos os cards tenham `background-color: #ffffff`, `border-radius: 20px` e sombra `box-shadow: 0 4px 20px rgba(0,0,0,0.06)`.
2. **Scrollbar Estilizada**: Aplique estilos customizados para `::-webkit-scrollbar` e `::-webkit-scrollbar-thumb` para obter a aparência de pílula cinza arredondada e espessa visível na imagem.
3. **Interatividade**:
   * O seletor de ano (`2024`, `2025`, `2026`) deve filtrar os dados globalmente.
   * Selecionar um item da lista *Órgão/ministério* deve atualizar o gráfico de rosca e o filtro de *Programa orçamentário*.
