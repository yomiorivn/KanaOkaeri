# 08 — Teste Experimental de Tradução (Amostras Separadas)

> Tradução experimental feita **exclusivamente neste documento**, sem alterar nenhum script do jogo, para validar tom, caracterização, fidelidade e limites antes da Fase 1.

---

## Amostra 1 — Abertura / Escolha Inicial (`EV00.ISF`)
- **Original (`title`)**: `The Beginning`
  - **Experimental**: `O Começo` *(8 bytes — dentro do limite de 79 bytes)*
- **Original (`choice`)**: `I had a little sister.`
  - **Experimental**: `Eu tinha uma irmã mais nova.`
- **Original (`choice`)**: `I have a little sister.`
  - **Experimental**: `Eu tenho uma irmã mais nova.`
- **Avaliação**: Direto, natural e preserva o contraste temporal entre os dois enquadramentos da história.

---

## Amostra 2 — Prólogo / Diálogo entre Irmãos (`EV11.ISF` / `ED1.ISF`)
- **Original (`EV11.ISF`)**:
  - `My little sister, Kana, just turned 18 this year.`
  - `Taka:"Kana, it's me."`
  - `Kana:"......"`
  - `I open the door and the white world of a hospital room stings my eyes.`
- **Experimental**:
  - `Minha irmã mais nova, Kana, acabou de fazer 18 anos.`
  - `Taka:"Kana, sou eu."`
  - `Kana:"......"`
  - `Abro a porta e o mundo branco de um quarto de hospital arde nos meus olhos.`
- **Original (`ED1.ISF`)**:
  - `Kana:"Oniichan?"`
  - `Taka:"Good morning, Kana."`
  - `Taka:"You had trouble breathing at one point. You had us worried."`
- **Experimental**:
  - `Kana:"Oniichan?"` *(sujeito à decisão do glossário)*
  - `Taka:"Bom dia, Kana."`
  - `Taka:"Você teve dificuldade para respirar em um momento. Deixou a gente preocupado."`
- **Avaliação**: *"a gente"* em vez de *"nós"* na fala de Taka deixa o diálogo fraternal mais natural sem perder seriedade.

---

## Amostra 3 — Humor Escolar na Infância (`EV23.ISF`)
- **Original**:
  - `Masa:"Were you stung on your dick?"`
  - `Tomoki:"You tried to play with bee's nest, didn't you?"`
  - `Ikuro:"Oh, it sounds so painful."`
- **Experimental**:
  - `Masa:"Te picaram no pau?"`
  - `Tomoki:"Você tentou mexer numa colmeia, não foi?"`
  - `Ikuro:"Nossa, parece ter doído muito."`
- **Avaliação**: Mantém exatamente o registro escrachado de Masa, o tom provocador de Tomoki e a reação mais contida de Ikuro.

---

## Amostra 4 — Diálogo Médico (`ED3.ISF` / `ED5.ISF`)
- **Original (`ED3.ISF`)**:
  - `Doctor:"The immune repression medicine I gave her to prevent her body from rejecting the kidney weakens her defenses against other bacteria. Bacterial infection is the biggest worry after an organ transplant."`
- **Experimental**:
  - `Médico:"O imunossupressor que dei a ela para evitar que o corpo rejeite o rim enfraquece as defesas contra outras bactérias. Infecção bacteriana é a maior preocupação após um transplante de órgão."`
- **Avaliação**: Termo clínico ajustado para *"imunossupressor"* (mais natural que "remédio de repressão imune"), mantendo clareza e precisão.

---

## Amostra 5 — Registro Infantil (`ED4.ISF` / `ED5.ISF` — Cana Kirihara)
- **Original**:
  - `Cana:"Please don't die!"`
  - `Cana:"Taka, let's play!"`
  - `Cana:"I want to go maple leaf hunting!"`
- **Experimental**:
  - `Cana:"Por favor, não morre!"` *(ou `"Por favor, não morra!"` — ver ajuste)*
  - `Cana:"Taka, vamos brincar!"`
  - `Cana:"Quero ir catar folhas de bordo!"` *(ou `"folhas de outono"`, dependendo do contexto visual da cena)*
- **Ajuste identificado**: Para uma criança de 5–6 anos, *"não morre!"* soa mais espontâneo em PT-BR do que a 2ª/3ª pessoa formal *"não morra!"*.

---

## Conclusão do Teste
- **Naturalidade / Gramática / Caracterização**: Funcionam muito bem em PT-BR com `cp1252`.
- **Ajustes necessários antes da Fase 1**: Definir as pendências listadas em `09_unresolved_questions.md` (especialmente `Oniichan`, nomes de falantes e separador de títulos `・`).
