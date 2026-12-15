# SENRAN KAGURA Burst Re:Newal — perfil (G0/G1)

Steam AppID **889510** · Desenvolvedor Tamsoft · Windows x64 · DX11 · CRIWARE (áudio/vídeo).
Pasta do jogo (máquina do dono): `F:\SteamLibrary\steamapps\common\Senran Kagura Burst ReNewal`.
Data do recon: 2026-12-15. Somente leitura; nada do jogo foi modificado.

## G0 — Elegibilidade
- Idiomas oficiais: EN, FR, JP, KO, ZH. **pt-BR ausente.** Prior art de tradução pt-BR: nenhum encontrado.
- DRM/criptografia: exe sem SteamStub/Denuvo/.bind (seções PE normais: .text .rdata .data .pdata .rsrc .reloc); `.cat` de texto com entropia baixa e strings UTF-8 legíveis → sem criptografia nem compressão. Decisão: **elegível**.
- Mod de terceiro (UNBURGER, GBAtemp) sobrescreve `EN.cat`, `Sub.cat` e `AdvText.cat` e funciona → evidência externa de que o jogo aceita arquivos de texto trocados (não testado por nós).

## G1 — Recon
Estrutura: `GameData/` com pacotes por idioma em `Localize/{EN,FR,KO,CH,CH2,Common}` e base JP em `Binary/Text`, `Binary/Adv`, `system/font`.

| O quê | Onde (EN) | Formato |
|---|---|---|
| Menus/UI/itens | `Localize/EN/Binary/Text/EN.cat` | container .cat, 10 membros, ~7,6 mil strings, ~200 mil chars |
| Textos secundários | `Localize/EN/Binary/Text/Sub.cat` | .cat, 26 membros, ~8 mil strings, ~180 mil chars |
| História/diálogos | `Localize/EN/Binary/Adv/AdvText.cat` | .cat, 5 membros, ~12,6 mil strings, ~540 mil chars (inclui IDs e códigos) |
| Fonte | `Localize/EN/system/font/binary_win_0{0,0a,1,2}.bin` + `fontImage_win_*.lds` | tabela de glifos + atlas DDS 512x512 DX10 R8G8B8A8_UNORM_SRGB (sem compressão) |
| Texturas de UI com texto | `Localize/EN/Ui/*.cat` | não analisado ainda |
| Abertura | `Localize/EN/Movie/OpMovie.usm` (CRI USM, ~286 MB por idioma) | não analisado (legendas gravadas?) |

Container .cat: cabeçalho de 0x40 (ou 0x20 no AdvText) com versão, tamanho dos dados e nº de membros; em seguida tabela de offsets (alinhados) e de tamanhos por membro. Strings em UTF-8.
Fonte: cada glifo é um registro de 56 bytes; o código é o **UTF-8 empacotado num u32** (0xC3A9 = é). EN tem só ASCII + `© ® ° é Ō ō ū — ™`; FR acrescenta `« » À Â Ç È É Ê Î Ù Û à â ç è é ê ë î ï ô ù û œ –`. Faltam para pt-BR em ambos: `ã õ á í ó ú Ã Õ Á Í Ó Ú ü Ü ¿ ¡ “ ” ‘ ’ … º ª` (EN também falta `à â ê ô ç É Ê Â Ô Ú Ç À`).
Seleção de idioma: caminhos `GameData/Localize/{EN,FR,KO,CH}/system/font` fixos no exe; como o jogo escolhe o idioma (Steam vs. opção interna) **ainda não confirmado**.
Códigos de controle vistos: `%s %d %02d`, `@x`, `#x`, `[▽] [◇]`, `<w_120>`, `<s_adv_*>`, `<f_*>`.

## Hashes dos originais (SHA-256)
- SKBurstReNewal.exe `d1c0f45c…fcdfb`
- EN/Binary/Text/EN.cat `5c44b69d…28b6` · Sub.cat `2d84a29a…cb8c` · EN/Binary/Adv/AdvText.cat `02230fb6…c87`
- EN/system/font/binary_win_00.bin `20b5c511…699f` · fontImage_win_00.lds `f1595164…c404`

## Riscos
1. **Idioma carregado:** falta confirmar qual pacote o jogo usa com a Steam em inglês. Plano: substituir o pacote EN.
2. **Fonte:** faltam muitos glifos; o registro de glifos fora do ASCII tem layout que ainda não decifrei por completo. Atlas RGBA8 simplifica a edição.
3. **Texto em texturas** (`Ui/*.cat`, ~100 MB) e **vídeo de abertura**: podem ficar em inglês.
4. **Códigos de controle** em falas (`<w_..>`, `[▽]`): MT precisa mascarar; quebra de linha por pixels precisa medir a fonte real.
5. **Remontagem dos .cat:** tamanhos mudam; precisamos provar ida e volta (G2) e conferir se `filename.bin` guarda tamanhos.
6. **DLC/startup check** no exe (mencionado pelo UNBURGER): não mexer no exe sem necessidade.
7. **Atualizações Steam** restauram arquivos; patch por delta + hashes conhecidos.
