# 06 — Documentação Técnica dos Scripts e Motor (`KANAOKA.EXE` / `ISF`)

## 1. Arquitetura do Motor (`KANAOKA.EXE`)
- **Engine**: System M2 (`SM2MPX10`).
- **Modo de Idioma Ativo**: `0x404744` retorna `1` fixo, ativando o modo `.US` (`0x4b8d20 = 1`) em `0x45241c`:
  - **Codepage**: `1252` (`0x4e4` — Windows-1252 / Latin-1)
  - **Charset GDI**: `0` (`ANSI_CHARSET`)
  - **Fonte padrão**: `Times New Roman` (com largura proporcional ativada em `0x4b2754 = 1`)
  - **Quebra de linha automática**: ativada em `0x41c1c9..0x41c243` usando `GetTextExtentPoint32A` por palavra.

---

## 2. Formato do Contêiner `ISF` (`SM2MPX10`)
- **Cabeçalho (32 bytes)**:
  - `0x00..0x07`: `SM2MPX10`
  - `0x08..0x0B`: `count` (`uint32` = `60`)
  - `0x0C..0x0F`: `data_start` (`uint32` = `0x4d0`, alinhado a 16 bytes)
  - `0x10..0x1B`: `_ISF\0...`
  - `0x1C..0x1F`: `0x20` (`uint32`)
- **Tabela de Entradas (`count × 20` bytes)**:
  - `12 bytes`: nome ASCII terminado em `\0`
  - `4 bytes`: `offset` (`uint32`, alinhado a 16 bytes)
  - `4 bytes`: `size` (`uint32`)

---

## 3. Formato Interno e Criptografia dos `.ISF`
- **Cabeçalho do `.ISF` (8 bytes)**:
  - `0x00..0x03` (`d0`): `uint32` indicando o início da seção de bytecode.
  - `0x04..0x05`: modo de criptografia (`0x95 0x97` em todos os 60 arquivos).
  - `0x06..0x07`: chave XOR (se modo `0x89ce`) / reservado (`0x00`).
- **Criptografia (`0x447b1d`)** aplicada aos bytes `[8:]`:
  - `0x9597`: **ROR 2 bits** para decodificar (`((b << 6) | (b >> 2)) & 0xff`); **ROL 2 bits** para recodificar (`((b << 2) | (b >> 6)) & 0xff`).
  - `0x89ce`: XOR com `raw[6]`.
  - `0x97d1`: NOT (`~b & 0xff`).
  - `0x8df7`: sem criptografia (usa cabeçalho de 16 bytes em `0x447c27` — não usar ao reempacotar arquivos de 8 bytes).
- **Tabela de Ponteiros (`[0x08 .. d0-1]`)**:
  - `(d0 - 8) / 4` entradas `uint32` com offsets relativos a `d0`.
  - Todos os saltos (`0x04`), chamadas (`0x05`) e switches (`0x07`, `0x08`) usam índices nessa tabela (`0x448ac0`).

---

## 4. Estrutura das Instruções e Comandos de Texto

Toda instrução no bytecode inicia com:
- `1 byte`: `opcode`
- `1 ou 2 bytes`: tamanho total `len` (`b1` se `< 0x80`; `((b1 & 0x7f) << 8) | b2` se `b1 >= 0x80`).

### 4.1 `op 0x2b` — Diálogo / Narração
Formato do payload:
`[subparam 0x00] [prefixo de controle] [0xff] [texto] [0x00] [sufixo de controle]`

- **Códigos de controle internos (`0x41be72`)**:
  - `0x03`: limpa/reseta janela de texto.
  - `0x08 <4 bytes>`: define caixa/falante (ex.: `08 0b 00 00 00`).
  - `0x13 <nome>\x00`: reproduz arquivo de voz (ex.: `13 Kan5001\x00`).
  - `0xff`: inicia o texto visível até o próximo `0x00`.
  - `0x06`: aguarda clique do jogador.
  - `0x02`: pausa / erro crítico.
- **Codificação de caracteres (`0x41c2fd`)**:
  - Cada caractere visível em Windows-1252 (`0x20..0xFF`) **deve** ser precedido por `0x7f` (`\x7f<byte>`).
  - **Caractere reservado (`0x5c`)**: `\` atua como sequência de escape em `0x41c29c` mesmo após `0x7f` — não usar `\` literal nos diálogos.

### 4.2 `op 0x15` — Botões de Escolha
- Payload: `[2B id] [16B retângulo x1,y1,x2,y2] [texto cp1252 direto, SEM \x7f]`.

### 4.3 `op 0xf7` — Título do Capítulo / Save
- Payload: `[texto cp1252 direto, SEM \x7f] [\x00]`.
- Observação: títulos compostos usam o separador Shift-JIS `\x81\x45` (`・`, que aparece como `\x81E` em `cp1252`).

---

## 5. Limites Técnicos
- **Máximo por instrução**: `32.767` bytes (`0x7FFF`, campo de 15 bits).
- **Título de capítulo (`op 0xf7`)**: truncado em **`79` bytes (`0x4f`)** por `0x447440` (buffer de 80 bytes).
- **Escolhas simultâneas (`AddChoice`, `0x41b4e0`)**: máximo de **`32`** opções na tela, limitadas ao retângulo `(x1, y1, x2, y2)`.
- **Caixa de diálogo**: quebra de linha horizontal é automática, mas o limite vertical (quantidade de linhas visíveis antes de transbordar a caixa) deve ser validado visualmente no jogo.
