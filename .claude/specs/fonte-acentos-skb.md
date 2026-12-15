---
slug: fonte-acentos-skb
status: approved          # aprovada pelo dono em 2026-12-15 ("pode ir como achar melhor")
type: feature
owner: dono do projeto
created: 2026-12-15
---

# Spec: acentos pt-BR nas fontes do pacote EN (SKB Re:Newal)

## Problema
O pacote EN só tem ASCII e `é Ō ō ū © ® ° — ™`. Sem `á à â ã ç ê í ó ô õ ú` (e maiúsculas) o pt-BR não aparece. As células da página do atlas estão todas ocupadas (as livres são glifos em branco que o jogo usa, como `▽` e `◇`).

## Objetivo
Para cada fonte EN (`00`, `00a`, `01`, `02`), acrescentar 23 glifos acentuados no estilo da fonte, com leitor/gravador de `binary_win_*.bin` + `fontImage_win_*.lds` byte-idêntico quando nada muda.

## Prior art
Nenhuma ferramenta pública para este formato (ver `docs/research/prior-art.md`). O projeto anterior (WotS3) tem `build_fonte.py`, mas o formato é outro; só a abordagem se reaproveita (compor glifos a partir de letras existentes).

## Formato (observado)
- `.bin`: `[P, h1, h2, total]` + P blocos `[primeira_chave, última_chave, início, quantidade]` + registros de 56 bytes `[0, chave, flag, 10 campos (float), 0]`. Chave = bytes UTF-8 empacotados em u32; `flag` = nº de bytes. Registros ordenados por chave. Bloco i usa a página i. `h1`/`h2` dependem da fonte, não de P (P vai de 2 a 67 nas fontes do jogo).
- Campos float: largura da tinta, altura da tinta, tamanho nominal ×2, u0,u1,v0,v1, deslocamentos x.
- `.lds`: `[off0, P, tamanho_total, 0, fim_acumulado_0..P-2]` + P texturas DDS (DX10); RGBA8 sRGB (dxgi 29) ou BC7 (98).

## Abordagem
Dividir o bloco que contém as chaves `0xC380..` em até 3 blocos: baixo (ASCII, © ® °), médio (`é Ō ō ū` + 23 novos) numa **página nova** só de acentos, e alto (setas, ícones) numa cópia da página original. Os acentos são compostos a partir das letras do próprio EN (letra base + marca extraída de `é`, `^`, `~`, `,`; grave = espelho do agudo; `í` = `i` sem ponto).

## Escopo
Incluído: parser/gravador, composição, prévia em PNG, testes. Não incluído: tradução, instalação, outras fontes (JP/KO/CH), `º ª ¿ ¡ “ ” … –` (a tradução usa ASCII para aspas e reticências).

## Requisitos funcionais
1. Ida e volta byte-idêntica de `.bin` e `.lds` para todas as fontes disponíveis.
2. Chaves novas ordenadas; contagens, inícios e totais coerentes; offsets do `.lds` recalculados.
3. Glifos novos usam métricas da letra base; altura = base + (altura de `é` − altura de `e`).

## Critérios de aceite
- [ ] Ida e volta byte-idêntica em EN 00/00a/01/02, FR 00/01/02, KO, CH, JP.
- [ ] Reler a fonte gerada encontra as 23 chaves novas e todas as antigas, inalteradas.
- [ ] Prévia visual (PNG) aprovada por mim e pelo dono.
- [ ] Teste in-game pelo dono (G7): acentos aparecem e nenhum texto antigo quebra. **Não verificável sem o jogo.**

## Riscos
- O motor pode assumir algo sobre ordem/quantidade de páginas (indícios contra: P chega a 67 nas fontes CH).
- Estilo dos acentos sintetizados pode destoar; ajuste fino depois da prévia.
