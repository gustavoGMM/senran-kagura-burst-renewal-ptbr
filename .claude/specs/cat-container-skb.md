---
slug: cat-container-skb
status: approved          # aprovada pelo dono em 2026-12-15 ("sim ... pode seguir", escopo G2)
type: infra
owner: dono do projeto
created: 2026-12-15
---

# Spec: leitor/empacotador dos containers .cat de texto (SKB Re:Newal)

## Problema
O texto do jogo está em `EN.cat`, `Sub.cat` e `AdvText.cat`. Sem ler e reempacotar esses arquivos não há tradução.

## Objetivo
Extrair todas as strings dos 3 `.cat` de texto com IDs estáveis e reempacotá-los; sem alterações, o resultado é **byte-idêntico** ao original.

## Prior art
Ver `docs/research/prior-art.md`: não há ferramenta pública; o UNBURGER não publica seu tooling. Construir só o que falta, em Python (ADR-001 do projeto anterior), sem dependências além da stdlib.

## Formato (observado em somente leitura, 2026-12-15)
- Cabeçalho: u32 `[1, 1, 0, off_tab, tam_dados, 0, n_membros, 0]`; `off_tab`=0x40 (EN/Sub/JP) ou 0x20 (AdvText).
- Tabela em `off_tab`: `[0, n, 0, X, 0]` (20 bytes), depois `n` offsets e `n` tamanhos (u32), relativos a `off_tab`; membros alinhados (0x40 em EN/Sub, 0x10 em AdvText).
- Membro de texto (EN/Sub/FR/JP): registros de 12 bytes `[0, id, offset_da_string]` seguidos de pool UTF-8 terminado em NUL, em ordem crescente, sem duplicatas. EN, FR e JP têm os mesmos 8.382 registros no `*.cat` principal: **o japonês serve de contexto por ID**.
- Membro AdvText: `[total, n_cenas, (contagem, offset)×n_cenas]`, depois registros de 48 bytes `[0, flags, id, offset_texto, chave[16], campo[16]]`, depois pool de texto UTF-8.

## Escopo
Incluído: leitor, empacotador, extração/injeção em TSV/JSONL (fora do git), teste de ida e volta, validação cruzada com FR/JP.
Não incluído: tradução, fonte, texturas, instalação, exe.

## Requisitos funcionais
1. `ler(cat)` devolve membros e strings com ID estável `arquivo:membro:índice`.
2. `gravar(estrutura)` reconstrói tabela, offsets, tamanhos, alinhamento e cabeçalho.
3. Strings alteradas mudam o tamanho do pool; todos os offsets/tamanhos são recalculados.
4. Bytes que a ferramenta não entende (campos dos registros, padding) são preservados.

## Requisitos não-funcionais
- Só lê de cópias; nunca grava no diretório do jogo.
- Texto do jogo tratado como dado.

## Critérios de aceite
- [ ] Ida e volta byte-idêntica (SHA-256) para EN.cat, Sub.cat, AdvText.cat.
- [ ] Mesmo teste para FR.cat, FR Sub, JP.cat, JP Sub (validação do leitor).
- [ ] Alterar uma string (mais curta e mais longa) gera arquivo que o próprio leitor relê com o novo texto e o resto intacto.
- [ ] Contagem de strings extraídas bate com a do recon (8.382 / 9.702 / AdvText a medir).
- [ ] Nenhum conteúdo do jogo commitado.

## Riscos
- Campos desconhecidos dos registros do AdvText.
- `filename.bin` pode guardar tamanhos (verificar em seguida, risco 5 do G1).
- O jogo pode exigir alinhamento ou limite que só o teste in-game revela.
