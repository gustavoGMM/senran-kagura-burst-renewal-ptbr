#!/usr/bin/env python3
"""Dicas de botão ("⑤ Select ① Confirm ② Back"): tradução por dicionário de frases (determinística),
em vez da MT, que quebrava as linhas e misturava maiúsculas. Devolve None se sobrar inglês."""
import re

FRASES = [
    ("Select Background", "Escolher fundo"), ("Select Expression", "Escolher expressão"), ("Select Model", "Escolher modelo"),
    ("Select Illustration", "Escolher ilustração"), ("Change Display Situation", "Mudar situação"),
    ("Change Standing Position", "Mudar posição"), ("Change Part of Equipment", "Trocar peça"),
    ("Toggle Transformation", "Alternar transformação"), ("Viewer Mode", "Modo visualizador"),
    ("Adjust Accessories", "Ajustar acessórios"), ("Adjust Values", "Ajustar valores"), ("Change Digits", "Mudar dígitos"),
    ("Start Mission", "Iniciar missão"), ("Frantic", "Frenético"), ("Rotate 90 Degrees", "Girar 90°"),
    ("Camera Controls", "Controles da câmera"), ("Camera Depth Control", "Profundidade"), ("Camera Rotation", "Girar câmera"),
    ("Horizontal Camera Control", "Câmera horizontal"), ("Reset Camera", "Resetar câmera"),
    ("Put On/Remove Mask", "Pôr/tirar máscara"), ("Wear/Take Off Hat", "Pôr/tirar chapéu"), ("Wear/Remove Glasses", "Pôr/tirar óculos"),
    ("Put On/Remove Halo", "Pôr/tirar auréola"), ("Put On Mask", "Pôr máscara"), ("Wear Glasses", "Pôr óculos"), ("Put On Halo", "Pôr auréola"),
    ("Put On", "Pôr"), ("Switch Illustrations", "Trocar ilustrações"), ("Zoom In/Out", "Aproximar/Afastar"), ("Confirm Skills", "Ver habilidades"),
    ("Save Settings", "Salvar configurações"), ("Delete Save Data", "Apagar dados salvos"), ("Select Character", "Selecionar personagem"),
    ("Arrow Zoom", "Zoom da seta"),
    ("Display/Not Display Key Help", "Mostrar/ocultar ajuda"), ("Switch to Specified Diorama Pose", "Pose de Diorama indicada"),
    ("(Hold) Use Secret Growth Medicine", "(Segurar) Usar Remédio do Crescimento Secreto"),
    ("(Hold) Motion Sensor Function", "(Segurar) Sensor de movimento"), ("(Hold) Change by 10", "(Segurar) Mudar de 10 em 10"),
    ("Return to Character Position", "Voltar à posição do personagem"), ("Return to Ninja Room", "Voltar ao Quarto Ninja"),
    ("Vertical Camera Control", "Câmera vertical"), ("Horizontal Camera Control", "Câmera horizontal"),
    ("Vertical Arrow Control", "Seta vertical"), ("Horizontal Arrow Control", "Seta horizontal"),
    ("Arrow & Camera Control", "Controle de seta e câmera"), ("Switch Arrow/Camera", "Trocar seta/câmera"),
    ("Switch Camera Movement", "Trocar movimento da câmera"), ("Move Horizontal Camera", "Mover câmera horizontal"),
    ("Switch Outfit Mode", "Trocar modo de roupa"), ("Switch Difficulty", "Trocar dificuldade"),
    ("Switch Illustration", "Trocar ilustração"), ("Switch Property", "Trocar propriedade"),
    ("Switch Shinobi", "Trocar Shinobi"), ("Switch Colors", "Trocar cores"), ("Switch Tab", "Trocar aba"),
    ("Switch Rotation", "Trocar rotação"), ("Accessory Settings", "Acessórios"), ("Confirm Abilities", "Ver habilidades"),
    ("Change Shinobi", "Trocar Shinobi"), ("Rotate Character", "Girar personagem"), ("Rotate 90 degrees", "Girar 90°"),
    ("Rotate Camera", "Girar câmera"), ("Rotate Model", "Girar modelo"), ("Reset Camera", "Resetar câmera"),
    ("Move Camera", "Mover câmera"), ("Move Hands/Pet", "Mover mãos/pet"), ("Summon Hands", "Invocar mãos"),
    ("Squeeze/Grab", "Apertar/Agarrar"), ("Previous Image", "Imagem anterior"), ("Next Image", "Próxima imagem"),
    ("Select Favorite", "Selecionar favorito"), ("Select Mission Type", "Selecionar tipo de missão"),
    ("Select Mission", "Selecionar missão"), ("Save Changes", "Salvar alterações"), ("Cancel Changes", "Cancelar alterações"),
    ("Skip Story", "Pular história"), ("Close Log", "Fechar registro"), ("Play Voice", "Tocar voz"),
    ("Play/Stop", "Tocar/Parar"), ("Play / Pause", "Tocar / Pausar"),
    ("Select", "Selecionar"), ("Confirm", "Confirmar"), ("Back", "Voltar"), ("Change", "Mudar"), ("Default", "Padrão"),
    ("Advance", "Avançar"), ("Next", "Próximo"), ("Previous", "Anterior"), ("Summon", "Invocar"), ("Skip", "Pular"),
    ("Scroll", "Rolar"), ("Hide", "Ocultar"), ("Slap", "Tapa"), ("Slow", "Mais lento"), ("Speed", "Mais rápido"),
    ("Horizontal Arrow", "Seta horizontal"), ("Switch Categories", "Trocar categoria"), ("Select BGM", "Selecionar BGM"), ("Select Voice", "Selecionar voz"), ("Pause", "Pausar"), ("Play", "Tocar"), ("Arrow", "Seta"), ("Retry", "Tentar de novo"), ("Don't Buy", "Não comprar"), ("Buy", "Comprar"), ("Difficulty", "Dificuldade"), ("Control Camera", "Controlar câmera"), ("Menu", "Menu"), ("Switch", "Trocar"), ("U/D:", "Cima/Baixo:"), ("L/R:", "Esq./Dir.:"),
]
PERMITIDO = {"Shinobi", "Zoom", "Diorama", "Ninja", "Pet", "pet", "Cima", "Baixo", "Esq", "Dir"}
ICONES = re.compile(r"[①-⑳ﾆ]")


def traduz_dica(en):
    """Só para textos que são dicas de botão (começam com ícone e têm ≥1 ícone)."""
    if not ICONES.search(en) or len(en) > 300:
        return None
    marcas = []

    def troca(b):
        def f(m):
            marcas.append(b)
            return "\x00%d\x00" % (len(marcas) - 1)
        return f

    pt = en
    for a, b in FRASES:
        pt = re.sub(r"(?<![A-Za-zÀ-ú\x00])" + re.escape(a) + r"(?![a-zà-ú])", troca(b), pt)
    resto = [w for w in re.findall(r"[A-Za-z]{2,}", re.sub(r"\x00\d+\x00", "", pt)) if w not in PERMITIDO]
    if resto or not marcas:
        return None
    pt = re.sub(r"\x00(\d+)\x00", lambda m: marcas[int(m.group(1))], pt)
    pt = re.sub(r"(ﾆ)(?=[^\s①-⑳])", r"\1 ", pt)
    if len(pt) > 105 or len(pt) > len(en) * 1.12:     # não pode passar do tamanho do original: versão abreviada
        for a, b in CURTO:
            pt = pt.replace(a, b)
    return pt


CURTO = [("Voltar à posição do personagem", "Posição inicial"), ("Controle de seta e câm.", "Seta e câm."), ("Controle de seta e câmera", "Seta e câm."), ("Zoom da seta", "Zoom"), ("(Segurar) Usar Remédio do Crescimento Secreto", "(Segurar) Remédio Secreto"), ("Selecionar", "Escolher"),
         ("Confirmar", "OK"), ("Ver habilidades", "Habilidades"), ("Pular história", "Pular hist."), ("Trocar ", "Alt. "), ("Trocar", "Alt."), ("Resetar câmera", "Reiniciar câm."),
         ("Câmera ", "Câm. "), ("câmera", "câm."), ("(Segurar)", "(Seg.)")]


if __name__ == "__main__":
    import json, sys
    n = ok = 0
    for l in open(sys.argv[1], encoding="utf-8"):
        d = json.loads(l)
        r = traduz_dica(d["text"])
        if ICONES.search(d["text"]) and len(d["text"]) < 260 and "\n" not in d["text"]:
            n += 1
            ok += r is not None
            if r is None or "-v" in sys.argv:
                print(d["id"], "|", d["text"], "|", r)
    print(ok, "/", n)
