# 01 — Inventário e Auditoria do Projeto (*Kana ~Okaeri~*)

## 1. Visão Geral dos Arquivos do Jogo

| Arquivo / Pasta | Tipo / Formato | Tamanho | Função |
| :--- | :--- | ---: | :--- |
| `KANAOKA.EXE` | PE32 x86 (Windows) | 806.912 B | Motor do jogo (System M2), compilado em modo `.US` (`cp1252`, `ANSI_CHARSET = 0`, fonte `Times New Roman`). |
| `ISF` | Contêiner `SM2MPX10` | 4.075.136 B | Pacote com todos os **60** scripts `.ISF` do jogo. |
| `ISF.bak` | Cópia de segurança | 4.075.136 B | Backup intacto criado na preparação. |
| `GGD` | Contêiner `SM2MPX10` | 284.790.000 B | Imagens, fundos, sprites, CGs e gráficos de interface (`.GGP`). |
| `DATA` | Contêiner `SM2MPX10` | 14.523.152 B | Dados auxiliares e efeitos (`EFF00.BIN`, `EFF01.BIN`, etc.). |
| `SE` | Contêiner | 2.600.464 B | Efeitos sonoros. |
| `VOICE` | Contêiner | 136.491.184 B | Dublagem em japonês (referenciada por `0x13 <arquivo>\x00` nos scripts). |
| `WMSC` | Contêiner | 342.391.952 B | Músicas de fundo (`.ogg` referenciadas por `op 0x70`). |
| `DOLOGO.mpg` / `KANAOKA.mpg` | Vídeo MPEG | 2,3 MB / 125,8 MB | Logotipo D.O. e vídeo de abertura. |
| `lua5.1.dll` | DLL | 329.944 B | Presente na pasta, porém **não referenciada** por `KANAOKA.EXE`. |

---

## 2. Totais do Pacote `ISF`

- **Scripts totais**: `60` arquivos `.ISF`
- **Diálogos / blocos narrativos (`op 0x2b`)**: `16.325` linhas extraídas (de `18.263` instruções `0x2b`, sendo `1.938` apenas comandos de controle sem texto `0xff`).
- **Escolhas (`op 0x15`)**: `105` opções interativas distribuídas em 17 arquivos.
- **Títulos de capítulo / save (`op 0xf7`)**: `96` títulos.
- **Opcodes distintos usados no bytecode**: `104` opcodes (`0x00` a `0xff`).

---

## 3. Inventário Completo dos 60 Scripts `.ISF`

### 3.1 Scripts de Sistema, Roteamento e Extras
| Arquivo | Tam. Bruto (B) | Bytecode (B) | Ponteiros | Diálogos | Escolhas | Títulos | Função / Dependências |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `START.ISF` | 591 | 583 | 0 | 0 | 0 | 1 | Inicialização; define título `\x81@` e chama `TITLE` (`0x01`). |
| `TITLE.ISF` | 42.429 | 37.973 | 1.112 | 1 | 0 | 0 | Tela título; chama `MAIN` (`0x01`) ou `Omake` (`0x02`). Contém 1 string de erro JP (`@34965`). |
| `MAIN.ISF` | 41.280 | 36.624 | 1.162 | 0 | 0 | 0 | Controlador mestre da história; chama `EV00`–`EV4A`, `ED1`–`ED6`, `STAFF_K`, `STAFF_C` via `0x02` e retorna a `TITLE`. |
| `LOAD.ISF` | 31.082 | 27.162 | 978 | 1 | 0 | 0 | Menu de carregamento; contém chamadas legadas não usadas da engine (`YUKA`, `AYAME`, etc.). |
| `OMAKE.ISF` | 30.168 | 27.404 | 689 | 0 | 0 | 0 | Menu Extras; chama `MUSIC` e permite rever `ED1`–`ED6` + créditos. |
| `MUSIC.ISF` | 639 | 547 | 21 | 0 | 0 | 0 | Reprodutor de trilha sonora (`op 0x70`). |
| `STAFF_K.ISF` | 1.808 | 1.744 | 14 | 0 | 0 | 0 | Créditos (versão K, usa imagens `0x56` e BGM `0x70`). |
| `STAFF_C.ISF` | 1.808 | 1.744 | 14 | 0 | 0 | 0 | Créditos (versão C, usada em `ED4`/`ED5`). |

### 3.2 Prólogo e Infância (`EV00` – `EV26`)
| Arquivo | Tam. Bruto (B) | Bytecode (B) | Ponteiros | Diálogos | Escolhas | Títulos | Títulos / Arcos |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `EV00.ISF` | 39.164 | 34.868 | 1.072 | 1 | 2 | 1 | *The Beginning* (escolha inicial de enquadramento) |
| `EV01.ISF` | 70.036 | 65.240 | 1.197 | 273 | 0 | 0 | Prólogo A ("I had a little sister.") |
| `EV11.ISF` | 54.066 | 49.682 | 1.094 | 123 | 0 | 0 | Prólogo B ("I have a little sister.") |
| `EV21.ISF` | 101.447 | 96.699 | 1.185 | 590 | 2 | 7 | *Childhood*: Early Summer Day, Milk, A Garland, Lost in the Mountains, Lunch at the Waterfall, In the Forest, When I wake up... |
| `EV22.ISF` | 56.082 | 51.678 | 1.099 | 158 | 0 | 2 | *Childhood*: Peeling an Apple, Discharge and a Promise |
| `EV23.ISF` | 84.297 | 79.669 | 1.155 | 379 | 2 | 5 | *Childhood*: Old Friends, The Daring Yumi, Yumi's Kindness, On My Way Home, Leaving Yumi |
| `EV24.ISF` | 51.350 | 46.962 | 1.095 | 109 | 3 | 1 | *Childhood*: Visiting Days |
| `EV242.ISF` | 50.464 | 46.072 | 1.096 | 98 | 2 | 1 | *Childhood*: A Mysterious Present |
| `EV25.ISF` | 63.278 | 58.790 | 1.120 | 226 | 2 | 2 | *Childhood*: Looking up at the Window, An Apology and a Hug |
| `EV26.ISF` | 75.814 | 71.254 | 1.138 | 342 | 0 | 3 | *Childhood*: Special Attendance, The Big Four's Havoc, The Cat |

### 3.3 Pré-adolescência e Ensino Médio (`EV31` – `EV41`)
| Arquivo | Tam. Bruto (B) | Bytecode (B) | Ponteiros | Diálogos | Escolhas | Títulos | Títulos / Arcos |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `EV31.ISF` | 146.904 | 141.720 | 1.294 | 980 | 17 | 5 | *Early Teens*: Bicycle Commute, Meeting Yuta, At the Park, At the Aquarium, At the Bookstore |
| `EV32.ISF` | 100.491 | 95.715 | 1.192 | 575 | 12 | 4 | *Early Teens*: Summer, At the Cafe, At the Library, At the Arcade |
| `EV33.ISF` | 84.375 | 79.683 | 1.171 | 430 | 8 | 3 | *Early Teens*: A Summer Festival, Meeting Yumi Again, After the Festival |
| `EV341.ISF` | 57.081 | 52.657 | 1.104 | 150 | 2 | 1 | *Early Teens*: Yuta's Comeback |
| `EV341A.ISF` | 63.599 | 59.095 | 1.124 | 220 | 0 | 1 | *Early Teens*: Kana and Yuta go to School |
| `EV341B.ISF` | 56.320 | 51.872 | 1.110 | 162 | 0 | 1 | *Early Teens*: Back to the Hospital |
| `EV342.ISF` | 164.794 | 158.574 | 1.553 | 982 | 4 | 7 | *Early Teens*: Sumako Kirihara, The Hospice, Days with Sumako, Cana's Attack, Don't Try This at Home, Sumako's Death, Cana's Secret |
| `EV36.ISF` | 57.822 | 53.370 | 1.111 | 152 | 2 | 1 | *Early Teens*: Futaba High School |
| `EV37.ISF` | 94.016 | 89.188 | 1.205 | 472 | 5 | 1 | *Early Teens*: Yumi's Confession |
| `EV40A.ISF` | 72.990 | 68.126 | 1.214 | 302 | 2 | 2 | *High School*: Part-Time Job, Hospital Visit |
| `EV40B.ISF` | 68.309 | 63.541 | 1.190 | 260 | 0 | 1 | *High School*: Days of Lamentation |
| `EV41.ISF` | 145.475 | 139.727 | 1.435 | 813 | 14 | 3 | *High School*: Yumi and Graduation, School Tour, Remaining Days |

### 3.4 Universidade e Reta Final (`EV42` – `EV4A`)
| Arquivo | Tam. Bruto (B) | Bytecode (B) | Ponteiros | Diálogos | Escolhas | Títulos | Títulos / Arcos |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `EV42.ISF` | 79.231 | 74.255 | 1.242 | 369 | 0 | 1 | *College*: Party |
| `EV43.ISF` | 47.192 | 42.840 | 1.086 | 76 | 0 | 1 | *College*: Kana's Gaze |
| `EV432.ISF` | 71.180 | 66.456 | 1.179 | 296 | 0 | 4 | *College*: Date with Yumi, The Yumi Doll, After the Date, Burying the Past |
| `EV44.ISF` | 88.881 | 83.617 | 1.314 | 444 | 2 | 3 | *College*: Sweet Days with Yumi, Found Out, Kana's Album |
| `EV45.ISF` | 71.140 | 66.248 | 1.221 | 283 | 2 | 2 | *College*: Visiting with Yuta, Love Affair with Yumi |
| `EV46.ISF` | 113.864 | 108.424 | 1.358 | 667 | 8 | 3 | *College*: Together with Kana..., Going Out with Kana, Forbidden Love |
| `EV462A.ISF` | 62.807 | 58.187 | 1.153 | 207 | 0 | 1 | *College*: Kana in Gym Clothes |
| `EV462B.ISF` | 60.874 | 56.182 | 1.171 | 206 | 0 | 1 | *College*: Looking at Albums |
| `EV463.ISF` | 57.826 | 53.190 | 1.157 | 159 | 0 | 1 | *College*: Kana's Masturbation |
| `EV472.ISF` | 47.232 | 42.812 | 1.103 | 72 | 0 | 1 | *College*: Thinking About Kana |
| `EV473.ISF` | 72.235 | 67.443 | 1.196 | 254 | 2 | 2 | *College*: Estranged from Yumi, Kana's Hysterics |
| `EV47A.ISF` | 67.438 | 62.754 | 1.169 | 241 | 2 | 1 | *College*: Apoptosis |
| `EV47B.ISF` | 52.173 | 47.705 | 1.115 | 104 | 0 | 1 | *College*: Reconciliation |
| `EV48.ISF` | 49.033 | 44.609 | 1.104 | 79 | 0 | 1 | *College*: Family |
| `EV482A.ISF` | 49.995 | 45.583 | 1.101 | 88 | 0 | 0 | (Cena em família / Yumi) |
| `EV482B.ISF` | 107.838 | 102.550 | 1.320 | 577 | 4 | 5 | *College*: My Uncle, Until the End, Breaking up with Yumi, Family Chaos, The Promised Ocean |
| `EV494.ISF` | 43.996 | 39.608 | 1.095 | 40 | 0 | 1 | *College*: Returning to the Hospital |
| `EV49A.ISF` | 91.070 | 85.946 | 1.279 | 437 | 2 | 3 | *College*: A Walk with Kana, Discharge Celebration, With Kana... |
| `EV49B.ISF` | 62.949 | 58.273 | 1.167 | 183 | 2 | 1 | *College*: Kana's Unexpected Return |
| `EV49B2.ISF` | 57.633 | 53.061 | 1.141 | 165 | 0 | 1 | *College*: To the Ocean |
| `EV49B3.ISF` | 104.411 | 98.959 | 1.361 | 536 | 2 | 2 | *College*: Alone in the House, A Shared Night |
| `EV4A.ISF` | 63.154 | 58.538 | 1.152 | 211 | 0 | 1 | *College*: Transplant |

### 3.5 Finais (`ED1` – `ED6`)
| Arquivo | Tam. Bruto (B) | Bytecode (B) | Ponteiros | Diálogos | Escolhas | Títulos | Título do Final |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `ED1.ISF` | 126.563 | 120.915 | 1.410 | 845 | 0 | 1 | *The First Farewell* |
| `ED2.ISF` | 67.652 | 62.976 | 1.167 | 243 | 0 | 1 | *Recollection* |
| `ED3.ISF` | 129.749 | 124.085 | 1.414 | 730 | 0 | 1 | *Out of the Maze* |
| `ED4.ISF` | 78.337 | 73.345 | 1.246 | 340 | 0 | 1 | *Snow* |
| `ED4B.ISF` | 42.053 | 37.705 | 1.085 | 23 | 0 | 0 | Epílogo do Final 4 |
| `ED5.ISF` | 106.900 | 101.656 | 1.309 | 535 | 0 | 0 | Final 5 (chama `STAFF_C`) |
| `ED5B.ISF` | 40.451 | 36.127 | 1.079 | 11 | 0 | 1 | *Memories* (epílogo do Final 5) |
| `ED6.ISF` | 51.658 | 47.178 | 1.118 | 105 | 0 | 1 | *Live Now* |

---

## 4. Personagens Identificados (por Contagem de Falas e Prefixos de Voz)

- **Narração / Pensamentos (sem prefixo)**: `8.737` blocos
- **Principais**: `Taka` (`3.331`), `Kana` (`2.241`, voz `Kan`: `2.420`), `Yumi` (`753`, voz `Yum`: `765`)
- **Secundários recorrentes**: `Miki` (`205`, voz `Mik`: `206`), `Yuta` (`191`, voz `Yut`: `200`), `Dad` (`159`), `Sumako` (`125`, voz `Sum`: `125`), `Mom` (`92`), `Cana` (`76`, voz `Kou`: `78`), `Teacher` (`61`), `Doctor` (`45`), `Ikuro` (`39`, voz `Iku`: `42`), `Tomoki` (`28`, voz `Tom`: `30`), `Masa` (`28`, voz `Mas`: `30`), `Ogasa` (`22`).
- **Figuração / Pontuais**: `Boy A/B/C`, `Girl A/B/C`, `Voice`, `Employee`, `Announcer`, `Child A`, `?`, além de marcadores `Date:` (`ED5.ISF`, não é personagem).
