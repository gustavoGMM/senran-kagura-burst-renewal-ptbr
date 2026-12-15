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
