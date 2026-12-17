# 09 — Questões em Aberto e Decisões Pendentes

Antes de iniciar a tradução efetiva (Fase 1), os pontos abaixo precisam de definição:

1. **Tradução de `Oniichan` (68+ ocorrências)**
   - **Opções**: Manter `Oniichan` (padrão comum em visual novels para preservar o vínculo/identidade japonesa) **ou** adaptar para `Maninho` / `Irmãozão` / `Taka`.
   - **Impacto**: Afeta diretamente a caracterização de Kana e o tom emocional de cenas-chave.

2. **Nomes de falantes genéricos nos prefixos (`Dad:`, `Mom:`, `Teacher:`, `Doctor:`, `Boy A:`, `Girl A:`, `Voice:`, `Employee:`, `Announcer:`)**
   - **Dúvida**: Traduzir os rótulos antes dos dois-pontos (ex.: `Pai:`, `Mãe:`, `Médico:`, `Professor:`, `Garoto A:`) ou manter em inglês?
   - **Recomendação**: Traduzir os rótulos genéricos para PT-BR (`Pai:`, `Mãe:`, `Médico:`, `Professor:`, etc.) e manter nomes próprios intactos (`Taka:`, `Kana:`, `Yumi:`, etc.).

3. **Termo `Hospice` (`EV342.ISF`)**
   - **Dúvida**: Usar `"Hospice"` (termo já adotado na área médica brasileira), `"Casa de Cuidados Paliativos"` ou `"Clínica de Cuidados Paliativos"`? (Atenção ao limite de `79` bytes no título `Early Teens・The Hospice`).

4. **Separador Shift-JIS `\x81E` (`・`) nos títulos de capítulo (`op 0xf7`)**
   - **Fato observado**: Os títulos internos usam `\x81\x45` (ex.: `Childhood\x81EEarly Summer Day`), que aparece como `Childhood・Early Summer Day` ou caractere especial dependendo do contexto.
   - **Dúvida**: Substituir `\x81E` por ` - ` ou `: ` em `cp1252` (ex.: `Infância - Dia de Início de Verão`) ou manter o separador?

5. **Marcadores `Date:` vazios em `ED5.ISF`**
   - **Fato observado**: Existem 8 entradas `dialogue` contendo exatamente `Date:` sem data visível após os dois-pontos.
   - **Dúvida**: Verificar em execução no jogo como `ED5.ISF` exibe essas linhas (se há concatenação dinâmica de data ou se são rótulos literais para traduzir como `Data:`).

6. **Linha residual japonesa em `TITLE.ISF` (`@34965`)**
   - **Fato observado**: Existe 1 string `op 0x2b` em Shift-JIS sem `\x7f` (`ＧＤＬ内部でエラーが発生しました。終了します。` — *"Ocorreu um erro interno na GDL. Encerrando."*).
   - **Decisão**: Traduzir para PT-BR (em `cp1252` com `\x7f`) ou deixar intacta por ser mensagem de erro interno?

7. **Textos fora da pasta `ISF` (UI do executável e imagens)**
   - **Fato observado**: Menus/mensagens de sistema (*"No save data."*, *"Failed to play music."*) estão em `KANAOKA.EXE`; botões gráficos e tela título estão no pacote `GGD` (`.GGP`).
   - **Dúvida**: O escopo do projeto cobrirá apenas os scripts (`ISF`) ou também a localização de `KANAOKA.EXE` e imagens de `GGD`?
