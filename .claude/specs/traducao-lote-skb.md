# Spec — Tradução em lote EN→pt-BR (status: approved, 2026-12-15)

## Problema
Traduzir ≈13 mil strings (EN, EN_Sub, EN_Adv) preservando códigos de controle.

## Prior art
ADR-001 (modelo offline) e pipeline do WotS3 (`requebra`, glossário). Sem ferramenta pública para este jogo.

## Abordagem
`tools/mt/traduz.py`: lê `work/corpus/*.jsonl` (fora do git) → divide cada texto em tags (`<..>`, `[..]`) e trechos; trechos separados só por `<w_N>`/espaço são unidos (a fala não vira fragmentos); traduz por sentença com `>>pob<<`, dedup global; reconstrói; normaliza aspas/reticências/travessão para ASCII; confere `%s %d` e tags idênticas ao original (senão mantém EN e registra). Saída `work/pt/*.jsonl` (`id`,`en`,`pt`,`flag`).

## Fora do escopo
Quebra de linha por largura em pixels (etapa seguinte), glossário (G3), gravação nos .cat (G6).

## Critérios de aceite
1. Multiconjunto de tags e códigos `%s/%d` idêntico em 100% das saídas não sinalizadas.
2. Nenhum texto sem letras é alterado.
3. Relatório: totais, sinalizados, tempo. Teste unitário da segmentação/reconstrução.
4. Não afirmado: qualidade final (revisão G5) nem funcionamento in-game.
