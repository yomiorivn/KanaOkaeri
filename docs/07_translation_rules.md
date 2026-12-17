# 07 — Regras Operacionais de Tradução e Segurança Estrutural

## 1. Integridade dos Arquivos
1. **Nunca** editar manualmente os arquivos binários `ISF`, `ISF.bak` ou `KANAOKA.EXE`.
2. Toda edição de texto deve ser feita **exclusivamente** no campo `"translation"` dos arquivos JSON em `translation/json/*.json`.
3. **Nunca** alterar os campos `"id"`, `"offset"`, `"type"`, `"original"`, `"speaker_box"` ou `"voice"` nos arquivos JSON.
4. **Nunca** editar `translation/manifest.json` ou `translation/raw_isf/*`.

---

## 2. Regras de Caracteres e Formatação
1. **Codificação permitida**: apenas caracteres válidos em **Windows-1252 (`cp1252`)** (acentos PT-BR como `á, é, í, ó, ú, ã, õ, ç, â, ê, ô, à` são totalmente suportados).
   - **Proibido** usar caracteres fora de `cp1252` (ex.: `—` se convertido errado, aspas curvas se incompatíveis — usar `"` padrão `0x22`, travessão `cp1252` `0x97` apenas se testado visualmente na fonte `Times New Roman`, ou hífen `-`).
2. **Proibido usar barra invertida (`\`)** em textos de diálogo (`op 0x2b`), pois `0x5c` é interpretado como escape pelo motor.
3. **Prefixo de falante**: quando `"original"` começar com `Nome:"..."`, manter o mesmo formato de prefixo e aspas (ex.: `Kana:"..."`), mantendo consistência com o glossário.
4. **Reticências e pausas**: preservar `...` e `......` onde existirem para manter sincronia com pausas e áudio.
5. **Espaços finais em falas concatenadas**: sempre que `"original"` terminar com espaço (`" "`), preservar o espaço final exatamente igual em `"translation"`, pois o motor concatena caixas `0x2b` consecutivas na mesma linha sem inserir espaço automático.
6. **Zero censura**: proibido censurar, omitir, suavizar ou eufemizar qualquer trecho do original — seja sofrimento, linguagem chula, intenções perversas ou conteúdo sexual/adulto. Tudo deve ser transmitido integralmente com o mesmo peso do texto-fonte.

---

## 3. Limites e Validação Obrigatória
1. **Títulos (`"type": "title"`)**: máximo estrito de **79 bytes** em `cp1252`.
2. **Escolhas (`"type": "choice"`)**: manter textos curtos e objetivos para caber no botão (`644×36` px na maioria das cenas).
3. **Diálogos (`"type": "dialogue"`)**: evitar textos excessivamente mais longos que o original em uma única caixa para não transbordar a altura da janela de diálogo.
4. Após qualquer lote de tradução, executar obrigatoriamente:
   ```powershell
   python tools\kana_isf.py build --tr-dir translation --out ISF
   ```
   O script bloqueará automaticamente caracteres inválidos em `cp1252`, uso de `\` e títulos acima de 79 bytes, além de recalcular todos os ponteiros.

---

## 4. Fluxo Obrigatório de Tradução e Revisão em Duas Etapas
Sempre que for solicitada a tradução de um capítulo ou lote, seguir rigorosamente esta sequência **capítulo por capítulo**:

1. **Leitura prévia das regras**: consultar [04_glossary.csv](file:///c:/Users/Kassio/Downloads/KanaOkaeri/docs/04_glossary.csv), [05_style_guide.md](file:///c:/Users/Kassio/Downloads/KanaOkaeri/docs/05_style_guide.md) e [07_translation_rules.md](file:///c:/Users/Kassio/Downloads/KanaOkaeri/docs/07_translation_rules.md) antes de iniciar.
2. **Tradução individual por capítulo**: traduzir um capítulo por vez respeitando o glossário, prefixos de falante, espaços finais em falas concatenadas e zero censura.
3. **Isolamento obrigatório na revisão (zero contaminação)**: em lotes com múltiplos capítulos, **nunca** revisar vários capítulos juntos em uma única passada combinada. Cada capítulo deve passar pelas etapas de revisão **individualmente e em contexto limpo/isolado** (por exemplo, um revisor/subagente dedicado por capítulo, lendo apenas o JSON daquele capítulo e os guias), garantindo que decisões de um capítulo não contaminem outro.
4. **Revisão 1 — Regras, Gramática, Concordância, Enredo e Glossário**: em uma primeira passada dedicada, revisar o capítulo para garantir conformidade com todas as regras dos guias, ausência de erros gramaticais, concordância verbal/nominal/comparativa, consistência de enredo/personagens, adaptação de onomatopeias e validação técnica (`cp1252`, ausência de `\`, ausência de `pra`/`pro`/`tô`/`tá`/`tava`/`cê` e `tu`/`teu`/`tua`, contagem de aspas e prefixos pareados com `original`, espaços finais preservados, títulos com até 79 bytes). Aplicar todas as correções antes da etapa seguinte.
5. **Revisão 2 — Fidelidade + Naturalidade Final (Checagem Final de Leitura)**: em uma segunda passada independente sobre o JSON já corrigido pela Revisão 1, auditar cada linha frente ao `original` em inglês, verificando se está fiel ao sentido, sujeito, ação e intenção do texto-fonte **e** se a fala soa natural em português brasileiro (eliminando literalismos, ecos fonéticos/repetições acidentais, ambiguidades de pronomes e construções rígidas). O texto deve sair desta etapa pronto para leitura final, seguido de nova validação técnica em Python.
6. **Build e verificação**: somente após todos os capítulos do lote concluírem as etapas anteriores, executar o build em `ISF` e confirmar o alinhamento de todos os ponteiros.
