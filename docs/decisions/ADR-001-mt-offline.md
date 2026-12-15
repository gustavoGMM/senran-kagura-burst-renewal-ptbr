# ADR-001 — Tradução automática offline (CTranslate2 + opus-mt-tc-big-en-pt)

Status: aceito (2026-12-15). Reaproveita o ADR-004 do projeto WotS3.

## Contexto
≈13,2 mil strings únicas (≈750 mil caracteres) a traduzir EN→pt-BR. Tradução manual inviável. Sem enviar o texto do jogo a serviços externos.

## Decisão
Modelo `Helsinki-NLP/opus-mt-tc-big-en-pt` (revisão `9f2863d807ecf91a374bdbecb8d01e402e90622e`), prefixo `>>pob<<`, convertido com `ct2-transformers-converter --quantization int8`; execução local em CPU com `ctranslate2`.
- Dependências (venv fora do git): ctranslate2 4.9.3, sentencepiece 0.2.3, transformers 5.27.1, torch 2.15.0 (só para converter), Pillow 13.0.0 (fonte).
- `model.bin` convertido: sha256 `5c2b607d9f0c00e935a00a497aa4c523225288697fbca57ddb7f9ee96fe80006`.

## Consequências
- Roda sem GPU: 8 frases em 0,4 s (2 CPUs). Texto não sai da máquina (só o download do modelo).
- Qualidade: boa em frases curtas; **frases com 2+ sentenças podem perder a segunda** (visto em teste) → segmentar por sentença e conferir que nada se perdeu. Termos do jogo (shinobi, nomes) exigem glossário e revisão (G3/G5).
- Códigos de controle (%s, @x, #x, <w_120>…) devem ser mascarados antes e conferidos depois.
- Licença do modelo: CC-BY-4.0; uso local.
