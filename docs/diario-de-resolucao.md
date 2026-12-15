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
