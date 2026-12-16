# Diário de resolução — SKB Re:Newal pt-BR

## 2026-12-15 — G0/G1 (recon somente leitura)
- Localizado o jogo em F:\SteamLibrary; AppID 889510; sem DRM; formato .cat decifrado em nível de container; texto UTF-8 sem criptografia.
- Fonte: glifos indexados por UTF-8 empacotado; faltam acentos pt-BR. Detalhes em `games/skb/profile.md`.
- Nada do jogo foi alterado. Scripts descartáveis de recon em `tools/recon/` (leem /mnt/user-data/uploads).
- Estado: aguardando aprovação do relatório para G2 (extração em cópia + ida e volta).

## 2026-12-15 — G2: leitor/empacotador dos .cat de texto
- **Sintoma/objetivo:** extrair e reempacotar `EN.cat`, `Sub.cat`, `AdvText.cat` sem perder bytes.
- **Formato:** container (cabeçalho, tabela de offsets/tamanhos, membros alinhados). Membro de texto = registros `[0,id,offset]` + pool UTF-8; membro do AdvText = tabela de cenas + registros de 48 bytes + pool. Detalhes na spec `.claude/specs/cat-container-skb.md`.
- **Solução:** `tools/skb_cat.py` (stdlib; `rt`, `dump`, `build`). Testes em `tests/test_skb_cat.py`.
- **Testes executados (Linux, cópias em /mnt/user-data/uploads):** ida e volta byte-idêntica (SHA-256) para EN.cat, EN Sub.cat, AdvText.cat, FR.cat, FR Sub.cat, JP.cat, JP Sub.cat; strings maior/menor reabertas corretamente; 5 testes unittest OK (4 sintéticos sem o jogo + 1 com os arquivos reais).
- **Achados:** IDs de EN, FR e JP alinhados 100% (8.382 e 9.702 registros) → JP serve de contexto. Strings únicas com letras latinas: EN 3.250 (~169 mil chars), Sub 5.873 (~149 mil), AdvText 4.070 (~431 mil). Total ≈ 13,2 mil / ≈ 750 mil caracteres.
- **NÃO testado:** o jogo carregando um .cat remontado com texto diferente (só no G7). Equivalente JP do AdvText (`GameData/Binary/Adv/AdvText.cat`) ainda não staged.
- **Corpus:** em `work/corpus/` (fora do git, ignorado). Cópia vai para `F:\Coisa do Claudin`.
- **Estado:** critérios de aceite da spec atendidos, exceto a validação in-game.

## 2026-12-15 — G2: idioma carregado e filename.bin (riscos 1 e 5 do G1)
- **Idioma:** o exe lê `config.ini` em `%USERPROFILE%\AppData\Local\Senran Kagura Burst ReNewal` (chaves `language_type`, `language_param`) e conhece os nomes da Steam `english/french/tchinese/schinese/japanese/koreana`; os caminhos `Localize/{EN,FR,KO,CH,CH2}/` são montados em runtime. O dono confirmou que o jogo roda e mostra inglês. Decisão: **substituir o pacote EN** (sem patch no exe). Não lemos o `config.ini` do dono (fora das pastas conectadas); verificar no G7.
- **filename.bin:** tabela de 16.427 caminhos (pares de 8 bytes + nomes); nenhum tamanho de .cat/.lds aparece nele nem no exe (acertos numéricos no exe são coincidências: deslocamento RIP no .text, .pdata). Logo, mudar o tamanho dos .cat não exige atualizar índice. **Isso é inferência por busca de bytes; só o teste in-game confirma.**
- **Fonte (risco 2):** não decifrada por completo; fica para a etapa "fonte com acentos". Já sabemos: glifo = registro de 56 bytes, código = UTF-8 empacotado em u32, atlas DDS RGBA8.
- **Corpus:** 6 arquivos .jsonl copiados para `F:\Coisa do Claudin\SKB_corpus\` (fora do git).

## 2026-12-15 — Fonte: acentos pt-BR nas 4 fontes EN
- **Sintoma/objetivo:** o EN só tem ASCII + `é Ō ō ū`; faltam `á à â ã ç ê í ó ô õ ú` e maiúsculas. Todas as células do atlas estavam ocupadas (as "livres" são glifos em branco usados pelo jogo, como `▽ ◇`).
- **Formato decifrado:** `.bin` = `[P,h1,h2,total]` + P blocos `[primeira,última,início,qtd]` + registros de 56 bytes (chave = UTF-8 empacotado em u32; campos float: largura/altura da tinta, tamanho nominal, u0,u1,v0,v1, deslocamentos). Bloco i usa a página i. `.lds` = `[off0,P,total,0,fins acumulados]` + texturas DDS DX10 (RGBA8 ou BC7). `h1/h2` dependem da fonte, não de P (P chega a 67 em CH).
- **Solução:** `tools/skb_font.py`. Divide o bloco da chave `0xC380` em baixo/médio/alto; o médio (`é Ō ō ū` + 23 novos) vai para uma **página nova**, o alto para uma cópia da página original. Acentos compostos a partir de letras do próprio EN (marca de `é`; grave = espelho; `^`, `~`, `,` do atlas; `í` = `i` sem ponto). Altura = base + (altura de `é` − altura de `e`), regra confirmada no FR.
- **Testes executados (Linux, cópias):** ida e volta byte-idêntica de .bin+.lds em EN 00/00a/01/02 e FR 00/01/02; `tests/test_skb_font.py`: 23 chaves presentes, ordem global preservada, todos os glifos antigos idênticos em métricas e pixels. Prévias em PNG avaliadas visualmente por mim: estilo coerente nas 4 fontes.
- **NÃO testado:** o jogo carregando as fontes novas (P passa de 2→4, 3→5, 9→11, 5→7). Indício a favor: fontes CH têm P=67. Teste in-game fica para o G7.
- **Saída:** `work/font_out/` (fora do git). Aguardando a tradução para instalar tudo junto.

## 2026-12-15 — Tradução automática offline (ADR-001)
- **Objetivo:** ferramenta de tradução para ≈13,2 mil strings sem enviar texto a terceiros.
- **Feito:** venv com ctranslate2 + transformers; modelo opus-mt-tc-big-en-pt baixado do Hugging Face e convertido (int8, 226 MB). `tools/mt/mt_teste.py`.
- **Erro e correção:** primeiro teste gerou lixo repetitivo (`>>pob ⁇ …`): a entrada não tinha `</s>` e `>>pob<<` não era token do vocabulário. Corrigido usando o tokenizer HF (`convert_ids_to_tokens(encode(...))`).
- **Teste executado:** 8 frases do jogo → pt-BR correto, 0,4 s. Observado: "Asuka, are you okay? You look pale." perdeu a 2ª sentença → segmentar por sentença.
- **NÃO feito:** glossário (G3), máscara de códigos, tradução em lote, QA.
- Obs.: o `pip` não alcança `download.pytorch.org` (proxy), o torch veio do PyPI (ok).

## 2026-12-15 — Tradução em lote das 3 tabelas (G3/G4, 1ª passada)
- **Feito:** `tools/skb_trad.py` (tags e ícones ①②, `[▽]`, `<w_N>`, `%s` preservados; frases separadas; reticências/!/? de borda reaplicados; unidade partida por `<w_N>` no meio da frase é unida) e `tools/skb_glossario.py` (itens/rótulos/onomatopeias que o MT deixou em inglês, normalização pt-PT→pt-BR, ex.: "Seleccionar"→"Selecionar").
- **Resultado:** EN 3.656, Sub 8.076, Adv 4.307 textos (16.039) traduzidos em ≈13 min; **0** divergências de códigos/tags. Saídas em `work/trad/*.final.jsonl` (fora do git).
- **Bugs corrigidos no caminho:** (1) ícones ①②⑥ viravam "1","2","6" → agora são tags; (2) `</s>` ausente → lixo repetido; (3) `!`/`…` perdidos; (4) aspas no fim de trecho impediam unir frase partida por `<w>`.
- **Sobras em inglês:** só nomes próprios, gagueiras (H-Homura.), feitiços em latim e "Lingerie N". Regra do dono: nada em outro idioma → itens, UI e onomatopeias traduzidos pelo glossário.
- **NÃO feito:** requebra por largura de pixel (texto vira 1 linha onde o EN tinha várias), revisão de qualidade da MT (qualidade média em falas longas), build dos .cat, instalação.

## 2026-12-15 — 1ª instalação pt-BR (texto + fontes) — G6/G8
- **Requebra:** `tools/skb_requebra.py` (largura = tinta+2 px, fonte 00; limite por arquivo = p99 das linhas EN de textos com 2+ linhas: EN 773, Sub 756, Adv 650). Textos de 1 linha curta não são quebrados (rótulos/botões).
- **Correções do glossário:** macrons (ō/ū) apagados pelo MT restaurados a partir do original; "Hey"→"Ei"; pt-PT→pt-BR ("fato de banho"→"maiô").
- **Build:** EN.cat, Sub.cat, AdvText.cat + 4 fontes (.bin/.lds). Releitura OK (ida e volta byte-idêntica), todos os caracteres dos textos existem nas 4 fontes.
- **Instalação (acesso de escrita só a `GameData\Localize\EN`, concedido pelo dono; dono avisado antes):** 11 `.original` gravados ao lado (cópias dos originais, SHA conferidos contra o perfil G0), depois 11 arquivos novos. Tamanhos no PC conferidos com o manifesto (`work/manifest/manifesto_texto_fonte.json`, cópia em `F:\Coisa do Claudin`).
- **Restaurar:** apagar o arquivo e renomear o `.original` (ou "Verificar arquivos" na Steam).
- **NÃO testado:** abrir o jogo (aguarda o dono). Riscos: fontes com páginas novas; caixas de diálogo podem estourar (limite de pixel é calibrado, não medido in-game).
- **Pendente (regra "nada em outro idioma"):** texturas de UI (`Ui/*.cat`) e `OpMovie.usm` ainda em inglês; revisão de qualidade da MT.

## 2026-12-15 — Teste in-game #1: glifos acentuados embaralhados → correção da fonte (reempacotamento)
- **Sintoma (prints do dono):** o jogo abre, menus em pt-BR, letras comuns perfeitas, mas todo glifo que eu havia movido para a página nova (`ã ç é á õ`, inclusive o `é` já existente) saía embaralhado (`ç`→"U", marcas empilhadas sobre `ã`).
- **Causa:** o jogo NÃO usa o par bloco→página nem o UV do registro como eu supunha: página e célula derivam da **posição do glifo na lista ordenada** (páginas cheias de N células em ordem de leitura: N=225/121/36/64 nas fontes 00/00a/01/02). Ao inserir glifos no meio, todos os seguintes mudam de posição.
- **Hipótese que a confirmou:** reempacotar a fonte original sem acréscimos reproduz o `.bin` byte a byte nas 4 fontes (e o `.lds` nas 00/00a). Limites de bloco = primeira/última chave real do bloco (não "próximo−1").
- **Solução:** `skb_font.repack()` reempacota TODOS os glifos em páginas cheias; páginas BC7 (01, 02) viram RGBA8 (células mudam de posição, BC7 não permite). Nº de páginas não mudou (P=2/3/9/5). Testes novos: identidade sem extras; layout por índice após acentos; glifos antigos idênticos em pixels/métricas.
- **2º defeito achado nos prints:** o MT descarta maiúsculas acentuadas fora do vocabulário (`À Â Ã Ê Í Ó Ô Õ Ú Ç`; "Última"→"ltima", "Às"→"s", "Óculos"→"culos") e ō/ū. Agora a tradução marca `<unk>` como `¤` e `skb_glossario.resolve_unk` o resolve pelo léxico do próprio corpus (0 pendências além de macrons, restaurados do original).
- **Outros:** `tools/skb_posproc.py` (resolver ¤ → glossário → termos → `tools/skb_manual_pt.json`); termos em inglês deixados pelo MT em títulos de opção ("Show Mudou Outfits…") corrigidos; "Ultimate Secret Ninja Art"→"Arte Ninja Secreta Suprema" etc.
- **Instalado:** 8 fontes + 3 .cat novos (releitura OK, cobertura de glifos OK). **NÃO testado ainda:** reabrir o jogo com as fontes corrigidas.
- **Pendente:** texturas de UI (`Hanzō National Academy`, "Ninja Room"…), revisão da MT, rótulo "Shinobi principal" sobreposto ao nome (a conferir).

## 2026-12-15 — Texturas de UI (G6/G8, 1ª leva)
- **Formato:** `Ui/*.cat` = cat aninhado em 3 níveis (arquivo → cat → folha). Folha = `[tam_cabeçalho, n, total]` + n deslocamentos + DDS concatenados (DXT1/3/5 e DX10 BC7/BC6H). 758 texturas nos 12 arquivos analisados. `tools/skb_ui.py` (varre/lista/PNG; ida e volta do container OK).
- **Localização do texto:** OCR (tesseract, só análise, fora do jogo) + folhas de contato revisadas por mim. Grupos com texto em inglês: títulos de resultado/ação (`kbr_action2_ui`), anos/escolas/títulos de história, brasões, nomes de escola sobre kanji, miniaturas de vídeo, capturas de tutorial (656×360 com texto embutido), `kbr_title_ui`, `kbr_top_menu_ui`.
- **Feito:** `tools/skb_uitext.py` redesenha o texto no estilo do original (gradiente, contorno e brilho amostrados da própria textura; fonte Crimson Text, OFL, só para o desenho local) e `tools/skb_ui_build.py` regrava no mesmo tamanho e formato DXT5 (cabeçalho DDS original preservado; variantes desfocadas geradas da nova). 38 texturas: Fracasso, Nível, Melhorar, Sucesso!, Começar!, Frenético (2), Batalha Final! (2), Vitória!, SUCESSO, 1º/2º/3º Ano, 6 nomes de escola/título de capítulo, 4 frases "Dance…" (2 variantes cada), 4 títulos "Código das Shinobi Modernas" (nítido+desfocado). Só esses bytes mudam (verificado por diff por textura).
- **Instalado:** `kbr_act_comb_num_tex`, `kbr_action2_ui`, `kbr_story_title_ui` (+ `.original` e manifesto). **NÃO testado in-game.**
- **Pendente (texto ainda em inglês):** brasões (Hanzō National Academy / Ninja Room…, precisam apagar o texto sobre fundo), nomes de escola sobre kanji (`kbr_schoolname_tex`), miniaturas de vídeo, `kbr_title_ui` (créditos/rótulos), `kbr_top_menu_ui`, `kbr_common2_ui`, capturas de tutorial, `OpMovie.usm`.

## 2026-12-15 — Revisão dos textos curtos (v4)
- **Sintoma:** rótulos de menu/opções/teclas com tradução ruim ("Direita Shin", "Obtido Roupa", "D-pad À", "Janelas", "Perv. À"), pt-PT ("em Stock"), ordinais "1o".
- **Causa:** o MT copia/estraga rótulos curtos; ♪ e outros símbolos viravam `¤` e depois "À".
- **Solução:** `tools/skb_manual_en.json` (≈400 rótulos por TEXTO-FONTE, vale para todas as ocorrências); `REGRAS` regex em `skb_glossario.py` (ordinais com `°`, Cut-In, Vids→Vídeos, Personagem…); `restaura_simbolos` devolve ♪♥… do original; textos com japonês (itens ocultos "【表示禁止】") ficam como no original; `º` não existe na fonte, usa-se `°`.
- **Verificação:** ida e volta dos 3 .cat OK; todos os glifos dos textos existem na fonte 00 (exceto o japonês original dos itens ocultos).
- **Instalado:** EN.cat (363392 B), Sub.cat (321728 B), AdvText.cat (680864 B); `.original` mantidos. NÃO testado in-game.
- **Pendente:** membros 1/2/4/5/8 só amostrados; texturas restantes; .exe; confirmação do dono (acentos, "Shinobi principal").

## 2026-12-15 — Título com "ConfiguraGqes" (v5)
- **Sintoma (print do dono):** o título grande da tela de Configurações mostrava ç→"G" e õ→"q" (a fonte pequena já estava certa).
- **Causa:** o campo `r[0]` de cada registro de glifo da fonte é o **índice da página** do glifo. O `repack` mantinha o valor antigo: os glifos acentuados novos herdavam o `r[0]` do glifo-base (c→página 1, o→página 2) e os glifos deslocados também ficavam com página velha. Na fonte 00/00a/02 quase tudo cabia nas páginas 0–1, por isso só a fonte 01 (36 glifos/página) denunciou.
- **Solução:** `repack` define `r[0] = índice da página`; teste `test_campo_pagina_igual_ao_bloco` (5 testes OK). Só os 4 `.bin` mudam (imagens `.lds` idênticas). Reinstalados os 4 `.bin`.
- **Também:** "Main Shinobi" → "Principal" (invadia o nome na Sala Ninja); ~30 rótulos longos encurtados (OFF, Repetir, Técnicas…). EN.cat reinstalado (363072 B).
- **NÃO testado in-game.** Pendente: texturas restantes (selo "Hanzō National Academy/Ninja Room", título, menu principal), .exe, instalador.

## 2026-12-15 — Selos das escolas (v6)
- **Sintoma:** selo "Hanzō National Academy / Ninja Room" em inglês em toda tela do menu (texto sobre emblema, não sobre fundo transparente).
- **Solução:** `tools/skb_ui_selo.py` — detecta o texto antigo por cor (creme + contorno marrom), apaga (cor dominante do emblema, alfa com borda dura por inpainting) e desenha o novo (gradiente creme + contorno, Crimson Text). Integrado em `skb_ui_build.py` (fonte="selo"). Textos: "Academia Nacional Hanzō", "Academia Clandestina Feminina de Hebijo" (selo verde e cinza), "Academia Feminina de Gessen", "-Sala Ninja-".
- **Instalado:** `kbr_shool_seal_tex.cat` (4 selos) e `kbr_top_menu_ui.cat` (selo do menu da Sala Ninja); `.original` criados antes (hashes: top_menu `c8cbcc1d…` orig → `552b1730…` novo; seal `e67f6c65…` → `a9304c3e…`); tamanhos idênticos ao original.
- **NÃO testado in-game.** Restam resíduos fracos do emblema atrás do texto. Pendente: `kbr_schoolname_tex` (nomes sobre kanji), `kbr_title_ui`, `kbr_common2_ui`, `kbr_sys_tutorial_tex`, `kbr_mov_thumbnail`, `.exe`, `OpMovie.usm`, instalador.
- 2026-12-15 (v6b): "lvl."→"nív." e "Lv."→"Nv." (EN.cat reinstalado). Print do dono: selo OK; "Nível" no tamanho pequeno parece sem acento (a prévia 3x mostra o í correto; checar in-game).

## 2026-12-15 — Prints do dono: reserva, "Lvl.", nomes das escolas (v7)
- **Prints:** Sala de vestir e seleção de história OK; tela de Status com "Shinobi de reserva" invadindo o nome, "Lvl." grande em inglês, legenda "Hanzo National Academy" sobre kanji em inglês, "lvl.1" (texto instalado depois do jogo aberto: precisa reiniciar o jogo), "Nível" no tamanho pequeno parece sem acento (prévia 3x/4x mostra í correto — verificar in-game).
- **Solução:** "Backup Shinobi" → "Reserva"; "Medicina do Crescimento" → "Remédio do Crescimento" (REGRAS); textura `Lvl.` → "Nív." (`kbr_top_menu_ui` 1/7); `tools/skb_ui_nome.py` refaz as 7 legendas inclinadas sobre kanji de `kbr_schoolname_tex` (detecta o creme, mede o ângulo com minAreaRect, tarja preta cobrindo o contorno antigo, texto novo girado). Tarja preta é decisão estética (o contorno grosso antigo não dá para separar do kanji).
- **Instalado:** `kbr_schoolname_tex.cat` (+`.original`), `kbr_top_menu_ui.cat` (sha `4a…` recalcular no manifesto), EN/Sub/AdvText. **NÃO testado in-game.**
- **Pendente:** `kbr_title_ui`, `kbr_common2_ui`, `kbr_sys_tutorial_tex`, `kbr_mov_thumbnail`, `.exe`, `OpMovie.usm`, instalador; investigar "Nível" sem acento se persistir.

## 2026-12-15 — Prints de cena/tutorial/resultado (v8)
- **Prints:** diálogos e resultado de missão OK. Defeitos: "Nivel" (í) sem acento nas fontes pequenas; "Hanzpara" (nome colado, sem macron/espaço); "Pressione ⑩ Para" (maiúscula depois do ícone); tutorial Lock-On com "Tire a fechadura" e barra "Heavy/Light" em inglês; "Grd".
- **Causas/soluções:** (1) í: o acento passa a **substituir o ponto** do i, com a métrica do 'i' original (antes: altura +8 em cima de glifo já alto) — `compor` em `skb_font.py`; (2) `junta_macron` (Hanz¤X → "Hanzō X", antes de `resolve_unk`, que apagava o ¤); ~150 falas afetadas; (3) `minusc_apos_icone`; (4) texto do tutorial Lock-On manual (`skb_manual_pt.json`); "Grd"→"Nota"; (5) `tools/skb_ui_barra.py` refaz a barra "Pesado/Leve" (`kbr_act_comb_num_tex` 48; fundo refeito por interpolação horizontal do gradiente).
- **Instalado:** 4 fontes (.bin+.lds), EN/Sub/AdvText, `kbr_act_comb_num_tex.cat`. **NÃO testado in-game.** Ainda em inglês: "UP" de "NÍVEL UP", telas de dica baked em screenshots (`act_comb_num` 57–60: Tech List/Change Styles/Mission Result), `kbr_title_ui`, `kbr_common2_ui`, `.exe`, vídeo.

## 2026-12-15 — v9: dicas de botão, pt-PT, largura das legendas
- **Sintoma (prints do dono):** dicas de botão do modo controle ("Select/Confirm/Switch Tab/Back…") em inglês; "Demasiado fácil!" (pt-PT); legendas das cenas passando da caixa.
- **Causa 1:** regex `CJK` incluía U+FF00–FFEF, que contém `ﾆ` (ícone D-pad da fonte); textos com `ﾆ` eram tratados como japonês e passavam sem tradução. **Causa 2:** a MT às vezes escapa para pt-PT. **Causa 3:** limite Adv (650) calibrado no inglês; na tela (escala ≈2,0 px/unidade) a caixa comporta ≈615.
- **Solução:** `CJK` exclui meia-largura (FF61–FF9F); `restaura_simbolos` restaura `ﾆ`; `tools/skb_dicas.py` traduz dicas de botão por dicionário (com versão abreviada se passar do tamanho do original) e `skb_requebra` não quebra essas linhas; `REGRAS_PTBR` (Demasiado→"X demais", Miúda→Garota, tua/teu→sua/seu, "continua a V"→gerúndio); `SKB_LIM_MAX=615` para AdvText; manual para a frase "baseball bat".
- **Estado:** EN.cat, Sub.cat, AdvText.cat reinstalados (sha 7862ca28…, 7367b725…, 1bfd1b13…). Não testado in-game. Pendente: dicas de botão do modo teclado, nomes de fases ("Neon Life District") e "Inglês" (idioma) no menu, texturas restantes.

## 2026-12-15 — v10: só pt-BR, inglês restante traduzido, revisão de falas sem sentido
- **Sintoma:** legendas sem sentido em textos longos; sobras em inglês (itens, cenários, músicas, falas de batalha); pt-PT.
- **Causa:** linhas rígidas do EN eram traduzidas como frases separadas (quebrava frases no meio); MT fraco em nomes de itens/títulos.
- **Solução:** `skb_trad.paragrafos` (unidades por parágrafo) + retradução completa em `work/trad3`; revisão manual por id (`tools/skb_rev_01.json`: menus, tutoriais, patch notes, títulos de missão, briefings, músicas 6:15–77 e 6:38–77) e por texto EN (`skb_manual_en.json`); `tools/gen_itens.py` gera `skb_manual_en_itens.json` (roupas, lingeries, cenários, coleções, histórias); regras novas em `skb_glossario.py` (interjeições, termos, ♪ final, feminino nas falas de batalha, "Combo de N acertos"); `º` removido (sem glifo).
- **Estado:** build3 (EN/Sub/Adv) com round-trip OK; instalado em `Localize\EN` e cópia em `F:\Coisa do Claudin\v10`. NÃO testado in-game. Pendente: revisão manual das músicas 6:157+ e 6:204+ (MT apenas), documentos membro 9 restantes, Adv só por heurística; texturas restantes, .exe, "Nível" fonte pequena.

## 2026-12-15 — v11: revisão manual dos documentos (membro 9) e descrições de músicas (membro 6)
- **Sintoma:** textos de MT com sentido ruim (documentos do Boletim: "Shinobi mal", "Aviso de aviso", "você" no lugar de "yōma", nomes em inglês misturados).
- **Causa:** MT literal sem contexto (ADR-001); regra do dono: MT vale como base, desde que revisada depois.
- **Solução:** reescrita manual por id dos documentos EN.cat:9:1–96 e das descrições do membro 6, em `tools/skb_rev_01.json`. Docs 97+ são `【表示禁止】` (japonês oculto, mantido).
- **Estado:** EN/Sub/AdvText.cat reconstruídos (rt OK; Sub e Adv inalterados quanto a conteúdo de hash Sub) e instalados em `Localize\EN` + cópia em `F:\Coisa do Claudin\v11`. **Não testado in-game.** Pendente: revisão de Adv (história) e Sub, texturas restantes, exe, instalador Go.

## 2026-12-15 — v12: revisão manual das campanhas (Adv), checkpoint
- Sintoma: dono viu erros de MT nas campanhas (Orochi "destruirOy ALL…", gênero errado das narradoras, "Dumplings", termos soltos).
- Causa: MT en→pt erra gênero (narradoras femininas em masculino), upperclassmen/underclassmen ("mulheres de classe alta/baixa"), termos (Scroll, Sra., Sala Ninja).
- Solução: v11b (Orochi/brotos, `skb_rev_02.json`); `skb_rev_03.json` com reescrita por id do membro 0 inteiro (arco Hanzō, 0–1485) e membro 1 até idx ~500 (arco Hebijo); novas regras globais em `REGRAS_PTBR` (veteranas/novatas, "1o ano", Mestra Suzune, Pergaminho da Arte Ninja Ultrassecreta, "º/ª"→"o/a" por falta de glifo). 
- Estado: AdvText sha_rt OK, linha máx 615 px. INSTALADO v12 (EN/Sub/AdvText). Revisadas à mão ≈2400/4307 falas Adv; restam membro 1 (idx 500–1857) e membros 2, 3, 4 só com MT + regras globais.
- NÃO testado in-game. Alguns pares de substituição não casaram (MISS, ver saída); trechos afetados mantêm o MT corrigido parcialmente.

## 2026-12-15 — v13: revisão manual das campanhas Adv (todas as 5)
- **Sintoma:** usuário pediu "termina tudo e arruma as falhas": MT sem sentido nas campanhas (gênero errado, "yōma" virando "senhora/você", "Scroll", "Pergaminho Super-Secreto", etc.).
- **Causa/descoberta:** correções por par `fx(...)` contendo `//` (quebra de parágrafo) ou atravessando tags nunca casam com o texto cru (`[▽]\n\n`), então parte das correções antigas de `skb_rev_03.json` (arco Hanzō e início do arco Hebijo) só aplicou parcialmente. Criado `fw(m, idx, novo)`: reescreve o item inteiro, preservando as tags `<v_...>` e marcadores de fim de parágrafo originais.
- **Solução:** reescrita item a item (fw) do arco Hebijo idx 500–1859, campanha Yumi (membro 2) inteira, Miyabi/Imu (membro 3) inteira e cena final (membro 4) inteira; termos fixos: yōma, Raiz da Calamidade, safadeza pura, Quarto Ninja. º/ª → o/a (2 ids em EN.cat).
- **Build:** rt OK nos 3 .cat; Adv ≤615 px. Instalado em `Localize\EN` (v13); cópia em `F:\Coisa do Claudin\v13`.
- **NÃO testado in-game.** Ainda podem restar falhas: arco Hanzō (membro 0) e Hebijo idx 0–499 tiveram correções parciais (pares com `//` que não casaram) e não foram re-lidos com `fw`.

## 2026-12-15 — v14: revisão manual completa das campanhas Adv (arco Hanzō 0–1485, Hebijo, Yumi, Miyabi, final)
- Sintoma: MT com gênero errado, yōma→"senhora", frases sem sentido; fixes antigos por pares nunca casavam em trechos com `//`/tags.
- Solução: `fw()` reescreve itens inteiros (`tools/skb_rev_03.json`); todo o arco Hanzō relido e reescrito.
- Bug achado: `fw` descartava tags `<s_adv_*>` iniciais e podia deixar `[◇]` no meio do item. Corrigido por pós-processo: prefixo de tags copiado do EN; `[◇]` só no último marcador (78 itens). Tags SFX no meio de parágrafo ainda podem faltar em alguns itens (só som).
- Verificação: `skb_cat.py rt` OK nos 3 cats; Adv ≤615; sem º/ª. EN.cat/Sub.cat idênticos à v13; só AdvText.cat instalado (cópias em `F:\Coisa do Claudin\v14`).
- NÃO testado in-game.
