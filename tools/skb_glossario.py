#!/usr/bin/env python3
"""Glossário G3 do SKB: traduz o que o MT deixou idêntico ao inglês (itens, rótulos, onomatopeias)
e normaliza grafia de Portugal para pt-BR. Nomes de personagens e feitiços em latim ficam."""
import re

PADRAO = {"Black Tartan": "Xadrez preto", "Grid": "Quadriculado", "Melon": "Melão", "Python": "Píton",
          "Rainbow": "Arco-íris", "Snow Checkers": "Xadrez neve", "Strawberry": "Morango",
          "Striped": "Listrada", "Sunrise": "Nascer do sol", "Sunshine": "Raio de sol",
          "Wrapping": "Embrulho", "Sister Blue": "Azul Sister", "Peach": "Pêssego"}
PEÇAS = {"High Leg Thong": "Calcinha cavada", "Thong": "Calcinha", "Low Rise": "Cintura baixa", "Sparkle": "Brilho"}
POSSE = {"Outfit": "Roupa de", "Hairstyle": "Penteado de", "Voice Set": "Vozes de", "Training": "Treino de",
         "Hair": "Cabelo de"}

MANUAL = {
 "30fps": "30 qps", "60fps": "60 qps", "Abnt C": "ABNT C", "Abyssal World - Scarlet": "Mundo Abissal - Escarlate",
 "Acolyte Shinobi": "Shinobi Acólito", "Anti-aliasing": "Antisserrilhado", "Antennae Strand": "Mecha antena",
 "Appr. & Expr.": "Aparên. e Expr.", "Auto": "Automático", "Backslash": "Barra invertida", "Backspace": "Apagar",
 "Bangs": "Franja", "Bebeby Mask": "Máscara Bebeby", "Black Crop": "Cropped preto", "Black Eyepatch": "Tapa-olho preto",
 "Blossom": "Flor", "Blue Sparkle": "Brilho azul", "Bondage Police Cap": "Quepe policial bondage",
 "Bright Band (S)": "Faixa brilhante (P)", "Bubbly One-Piece": "Maiô borbulhante", "Buffer": "Buffer",
 "Bunny Ears": "Orelhas de coelho", "Burst": "Burst", "Busty Curve Pose": "Pose curvas fartas", "Butt": "Bumbum",
 "Caps Lock": "Caps Lock", "Censor Bar": "Tarja de censura", "Cheep Cheep Hairclip": "Presilha Piu-Piu",
 "Collab. (DOA Kasumi)": "Colab. (DOA Kasumi)", "Cond.:": "Cond.:", "Controller Vibration": "Vibração do controle",
 "Crimson Homura": "Homura Carmesim", "DLC Background": "Fundo DLC", "Dash": "Corrida", "Dash/Aerial Rave": "Corrida/Rave aéreo",
 "Dealer's Outfit": "Roupa de crupiê", "Demon Slice.": "Corte demoníaco.", "Dengeki Bikini": "Biquíni Dengeki",
 "Dengeki Peach Buns": "Coques pêssego Dengeki", "Diorama": "Diorama", "Dry run?": "Ensaio?", "Dual Slash!": "Corte duplo!",
 "Double Buns": "Coques duplos", "Dbl. Buns Xt. (L)": "Coq. dup. long. (E)", "Dbl. Buns Xt. (R)": "Coq. dup. long. (D)",
 "Double Knot Xt. (L)": "Nó duplo long. (E)", "Double Knot Xt. (R)": "Nó duplo long. (D)", "Dpth./Fld.": "Prof./Campo",
 "Enter": "Enter", "Evil Shinobi": "Shinobi do Mal", "Expr. (Mouth)": "Expr. (Boca)", "Eyeline": "Delineador",
 "Fan Memento": "Lembrança de fã", "Festival Grounds": "Local do festival", "Festival Happi": "Happi de festival",
 "Finale!": "Final!", "Fireflies": "Vaga-lumes", "Flare up!": "Chamas!", "Flash Tech List": "Lista de Técnicas Relâmpago",
 "Fluffy Santa": "Papai Noel fofinho", "Frantic!": "Frenético!", "Frog Crouch": "Agachamento de sapo",
 "Full Bloom (Skirting Shadows Visual)": "Plena Floração (Visual Skirting Shadows)", "Futomaki Bite (Horizontal)": "Mordida de futomaki (Horizontal)",
 "Futomaki Bite (Vertical)": "Mordida de futomaki (Vertical)", "Futomaki Roll": "Rolinho futomaki",
 "GEO Idol Fan Club Tee": "Camiseta Fã-Clube GEO Idol", "Gamepad": "Controle", "Gessen - Indoors": "Gessen - Interior",
 "Gessen - Rooftop": "Gessen - Terraço", "Giant Spin!": "Giro gigante!", "Gloomy": "Sombrio", "Goatee": "Cavanhaque",
 "Goo goo! Goo goo gaga.": "Gu-gu! Gu-gu ga-ga.", "Grade": "Nota", "Hanabi's Voice Set": "Vozes de Hanabi",
 "Heart Strand": "Mecha de coração", "Heat Haze (Inst.)": "Miragem de calor (Inst.)", "Hebijo - Castle Top": "Hebijo - Topo do Castelo",
 "Hebijo Assassin": "Assassina de Hebijo", "Hibiscus": "Hibisco", "Hien": "Hien", "High Kick": "Chute alto",
 "Hip Attack": "Ataque de quadril", "Hits Taken": "Golpes sofridos", "Home": "Início", "Hot Springs": "Águas termais",
 "Hot Springs Village": "Vila termal", "Idol Jump": "Pulo idol", "Ignite!": "Acenda!", "Jasmine's Hair": "Cabelo de Jasmine",
 "Kanji": "Kanji", "Kitty Pose": "Pose de gatinha", "Kunoichi Outfit": "Roupa de kunoichi", "Laced": "Rendado",
 "Lame!": "Que sem graça!", "Lawson HMV": "Lawson HMV", "Lean In Kiss": "Beijo inclinado", "Lingerie": "Lingerie",
 "Manual": "Manual", "Max Burst Gauge": "Medidor Burst máx.", "Max Ninja Art Gauge": "Medidor Arte Ninja máx.",
 "Mikagura Outfit": "Roupa de Mikagura", "Mindfulness": "Atenção plena", "Mirage": "Miragem", "Navigator": "Navegador",
 "Neck": "Pescoço", "Ninto Concept Art": "Arte conceitual de Ninto", "Ninto, VROOM!": "Ninto, VRUUM!", "Nostalgic Strand": "Mecha nostálgica",
 "Num Lock": "Num Lock", "Numpad": "Tecl. num.", "Orochi Concept Art": "Arte conceitual de Orochi", "Orochi Womb": "Ventre de Orochi",
 "Outfit": "Roupa", "Owl Shinobi": "Shinobi Coruja", "Page Up": "Pág. acima", "Parries": "Aparos", "Pics": "Fotos",
 "Pics / Vids": "Fotos / Vídeos", "Pics Collected": "Fotos coletadas", "Pigtails": "Maria-chiquinhas", "Pit Girl": "Garota de pit",
 "Pixie": "Curtinho", "Pose": "Pose", "Power Butt": "Bumbum poderoso", "Power Cleavage": "Decote poderoso", "Prev Track": "Faixa ant.",
 "Punk Outfit": "Roupa punk", "Rainbow Splash": "Respingo arco-íris", "Rakuten Books": "Rakuten Books",
 "Renka Cut-In Collection": "Coleção de cut-ins de Renka", "Rinne (Instrumental)": "Rinne (Instrumental)", "Rinne (Short ver.)": "Rinne (versão curta)",
 "Roger!": "Entendido!", "Sakura Hairclip": "Presilha de sakura", "Sakura Kodachi": "Kodachi de sakura", "Sayuri's Whim": "Capricho de Sayuri",
 "Scarlet Haruka": "Haruka Escarlate", "Scarlet Hikage": "Hikage Escarlate", "Scarlet Mirai": "Mirai Escarlate", "Scrunchie": "Xuxinha",
 "Sexy Apron": "Avental sexy", "Sexy General": "General sexy", "Sexy Knight": "Cavaleira sexy", "Sexy Knit": "Tricô sexy",
 "Sexy Knit Cat Ears": "Orelhas de gato de tricô sexy", "Sexy Maid": "Empregada sexy", "Sexy Miko": "Miko sexy",
 "Shinobi Action Pose": "Pose de ação shinobi", "Shinobi Festival": "Festival Shinobi", "Shinobi Happi": "Happi shinobi",
 "Shinobi Settlement": "Povoado Shinobi", "Shinobi Training": "Treino shinobi", "Shinobi Transformation Visuals": "Visuais de Transformação Shinobi",
 "Shinobi Window Shopping": "Vitrine Shinobi", "Shoo, shoo!": "Xô, xô!", "Skater's Waltz!": "Valsa dos Patinadores!",
 "Skip Story": "Pular história", "Skip.": "Pular.", "Skip...": "Pular...", "Slant:": "Inclinação:", "Snow Festival Grounds": "Local do Festival da Neve",
 "Spark of War": "Faísca de Guerra", "Stabby-stab!": "Facada-facada!", "Stabby-stabby!": "Facada-facada!", "Stormy Giant Swing!": "Giro gigante tempestuoso!",
 "Strawberry Rainbow Slide!": "Escorregador arco-íris de morango!", "Stripe": "Listra", "Sunshine One-Piece": "Maiô Raio de Sol",
 "Super-Secret Ninja Art Scroll": "Pergaminho Ultrassecreto de Arte Ninja", "Taunt": "Provocar", "Teased?": "Provocada?", "Theta Shop": "Loja Theta",
 "Thug": "Valentão", "Thug (W. Swd.)": "Valentão (Esp. M.)", "Thug (Yo-Yo)": "Valentão (Iô-iô)", "Times Stripped": "Vezes despida",
 "Top Cover T-Shirt": "Camiseta Top Cover", "Top Knot": "Coque no alto", "Top Knot Xt.": "Coque no alto long.", "Tornado Spindle!": "Fuso tornado!",
 "Tropical Beach": "Praia tropical", "Twist Headband": "Faixa torcida", "Violet Lotus": "Lótus violeta", "Viper of Grievance": "Víbora do Rancor",
 "Vsync": "Vsync", "Web Forward": "Site: avançar", "Web Home": "Site: início", "Whip of Love": "Chicote do Amor", "White Eyepatch": "Tapa-olho branco",
 "Wink": "Piscadinha", "Wolf Shinobi": "Shinobi Lobo", "Yang Tech List": "Lista de Técnicas Yang", "Yin Tech List": "Lista de Técnicas Yin",
 "Yin-Yang Scroll Trial": "Provação do Pergaminho Yin-Yang", "Yomi Character Portrait (Skirting Shadows)": "Retrato de Yomi (Skirting Shadows)",
 "Yukata": "Yukata", "Zeni": "Zeni", "Zoom": "Zoom", "[Buffer] Freedom Outfit": "[Buffer] Roupa da Liberdade", "Zekka Ousen Yomishiki!": "Zekka Ousen Yomishiki!",
 "Je Suis La Ninja Japonaise": "Eu Sou a Ninja Japonesa", "Trois, quatre!": "Três, quatro!", "Un, deux!": "Um, dois!",
 "Baby Come Back": "Baby Come Back", "8 Minuet!": "8 Minueto!", "Boom!": "Bum!", "Boom, boom, BOOM!": "Bum, bum, BUM!", "Bang!": "Bang!",
 "Butt bump!": "Trombada de bumbum!", "Crab!": "Caranguejo!", "Dance!": "Dança!", "Dance, Hien!": "Dance, Hien!", "Crumble!": "Desmorone!",
 "Shatter!": "Estilhace!", "Sever!": "Corte!", "Pierce!": "Perfure!", "Perv!": "Pervertido!", "Smash!": "Esmague!", "Slash!": "Talho!",
 "Ricochet Prelude!": "Prelúdio ricochete!", "Ku Soku ZX!": "Ku Soku ZX!", "Giggle": "Risadinha", "*pant*": "*ofega*", "*sob*": "*soluça*",
 "...Achoo.": "...Atchim.", "...Tee hee.": "...Hi hi.", "Ahem!": "Ahem!", "Aaahhh!": "Aaahhh!", "Whoa!": "Uau!", "Hmph!": "Hmpf!", "Hmph.": "Hmpf.",
 "Urgh!": "Argh!", "Urgh...": "Argh...", "Ugh! Uuuhhh.": "Argh! Uuuhhh.", "Owww!": "Aaai!", "Hee hee.": "Hi hi.", "Heh heh.": "He he.",
 "Hee hee hee hee.": "Hi hi hi hi.", "Heh heh heh.": "He he he.", "Eeek!": "Iiik!", "Eeeek!": "Iiiik!", "Hah! Yahh!": "Ha! Yaah!", "Whaaa?!": "Quêêê?!",
 "Grrr...": "Grrr...", "Oooh...": "Oooh...", "Hanavee.": "Hanavee.", "Skater's": "Patinador", "Dolor!": "Dolor!", "Jeebies!!": "Arrepios!!",
 "Hebijo Clandestine Girls' Academy...": "Academia Feminina Clandestina de Hebijo...",
}

MANUAL.update({"C-Cut it out...": "P-Pare com isso...", "S-Stop!": "P-Pare!", "S-Stop...": "P-Pare...", "S-Stop...!": "P-Pare...!",
 "Oh, Homura.": "Ah, Homura.", "Oh, Mirai.": "Ah, Mirai.", "...Oh, Homura...": "...Ah, Homura...", "Oh... Ohhh...": "Ah... Ahhh...",
 "Renka's Sakura Hair": "Cabelo sakura de Renka", "Numpad *": "Tecl. num. *", "Numpad +": "Tecl. num. +", "Numpad -": "Tecl. num. -",
 "Numpad /": "Tecl. num. /", "Mt. Orochi - Village": "Mt. Orochi - Vila", "*pant* *pant*": "*ofega* *ofega*",
 "*pant* *pant* *pant*": "*ofega* *ofega* *ofega*", "*pant*... *pant*...": "*ofega*... *ofega*...", "Minori Special!": "Especial da Minori!",
 "Yu-and-Mi.": "Yu-e-Mi.", "Lingerie": "Lingerie", "Cond.:": "Cond.:"})
INTERJ = [("Eeek!", "Iiik!"), ("Whoaaaaaa!", "Uaaaau!"), ("Whoooaaa!", "Uoooaaa!"), ("Whoa!", "Uau!"), ("Owwwww!", "Aaaaai!"),
          ("Owwww...", "Aaaai..."), ("Owww!", "Aaai!"), ("Ow!", "Ai!"), ("Ahh!", "Ahh!"), ("Urgh", "Argh"), ("Hmph", "Hmpf"),
          ("Heh heh", "He he"), ("Hee hee", "Hi hi"), ("Tee hee", "Hi hi"), ("Huh?!", "Hã?!"), ("Huh?", "Hã?"), ("Hmm?", "Hum?"),
          ("Ooomph!", "Uf!"), ("Oomph", "Uf"), ("Mmmnngh", "Mmmnngh"), ("SHIIIT!", "MERDAAA!"), ("Shoo", "Xô"), ("*pant*", "*ofega*"), ("Oh, ", "Ah, "), ("Hey!", "Ei!"), ("Hey,", "Ei,"), ("Hey ", "Ei ")]

PTPT = [(r"\bSeleccion", "Selecion"), (r"\bseleccion", "selecion"), (r"\bequipamento", "equipamento"),
        (r"\bmiúd([ao])", r"garot\1"), (r"\bpredefiniç", "padrão ç"), (r"\bactiv", "ativ"), (r"\bActiv", "Ativ"),
        (r"\becrã", "tela"), (r"\bEcrã", "Tela"), (r"\bficheiro", "arquivo"), (r"\butilizador", "usuário"), (r"\brapariga", "garota"),
        (r"\bequipa\b", "time"), (r"\bautocarro", "ônibus"), (r"\btelemóvel", "celular"), (r"\b[Ff]ato de banho", "maiô"), (r"\b[Cc]asa de banho", "banheiro"),
        (r"\bpequeno-almoço", "café da manhã"), (r"\bcomboio", "trem"), (r"\bgelado\b", "sorvete"), (r"\bsumo\b", "suco")]
TAG = re.compile(r"(<[^>]*>|\[[▽◇]\])")


def _split_num(s):
    m = re.match(r"^(.*?)(\s*\d+)$", s)
    return (m.group(1), m.group(2)) if m else (s, "")


def traduz_item(s):
    """Tradução do item/rótulo `s` (sem espaços nas pontas) ou None."""
    if s in MANUAL:
        return MANUAL[s]
    b, n = _split_num(s)
    if b in MANUAL:
        return MANUAL[b] + n
    m = re.match(r"^(.+?)'s (Outfit|Hairstyle|Voice Set|Training|Hair)$", b)
    if m:
        return "%s %s" % (POSSE[m.group(2)], m.group(1)) + n
    m = re.match(r"^(.+) Badge$", b)
    if m:
        return "Emblema de " + m.group(1) + n
    m = re.match(r"^(High Leg Thong|Thong|Low Rise|Sparkle) \((.+)\)$", b)
    if m and m.group(2) in PADRAO:
        return "%s (%s)" % (PEÇAS[m.group(1)], PADRAO[m.group(2)]) + n
    m = re.match(r"^DLC(\d*) Hairstyle$", b)
    if m:
        return "Penteado DLC%s" % m.group(1) + n
    return None


def interj(txt):
    for a, b in INTERJ:
        txt = txt.replace(a, b)
    return txt


MACRON = re.compile(r"[\w'-]*[ōŌūŪ][\w'-]*")
PALAVRAS = [(r"\bH-Hey\b", "E-Ei"), (r"\bHey\b", "Ei"), (r"\bHmm(m*)\b", r"Hum\1"), (r"\bHuh\b", "Hã")]


def restaura_macrons(en, pt):
    """O modelo apaga ō/ū em nomes (Daidōji -> Daidji ou Daidoji): recoloca a grafia do original."""
    for w in {re.sub(r"'s$", "", x) for x in MACRON.findall(en)}:
        base = re.sub(r"[ōŌūŪ]", "", w)
        plano = w.replace("ō", "o").replace("Ō", "O").replace("ū", "u").replace("Ū", "U")
        for v in (base, plano):
            if v and v != w:
                pt = re.sub(r"(?<![\w])" + re.escape(v) + r"(?![\w])", w, pt)
    return pt


def corrige(en, pt):
    """Aplica o glossário a um par (en, pt) e devolve o pt corrigido."""
    pt = _corrige(en, pt)
    pt = restaura_macrons(en, pt)
    out = []
    for p in TAG.split(pt):
        if not TAG.fullmatch(p):
            for a, b in PALAVRAS:
                p = re.sub(a, b, p)
        out.append(p)
    return "".join(out)


def _corrige(en, pt):
    if pt == en:
        s = en.strip()
        t = traduz_item(s)
        if t is not None:
            return en.replace(s, t, 1)
        out = []
        for p in TAG.split(en):
            out.append(p if TAG.fullmatch(p) else interj(p))
        pt = "".join(out)
    for a, b in PTPT:
        pt = re.sub(a, b, pt)
    return pt


# ---------------------------------------------------------------- caracteres fora do vocabulário
import itertools
import collections

CANDIDATAS = list("ÀÂÃÊÍÓÔÕÚÇ") + ["ÇÃ", "ÇÕ"]
_PAL = re.compile(r"[\wÀ-ÿ¤]*¤[\wÀ-ÿ¤]*")


def lexico(textos):
    """Contagem de palavras (minúsculas) do corpus traduzido, sem as marcadas com ¤."""
    c = collections.Counter()
    for t in textos:
        t = re.sub(r"<[^>]*>", " ", t)
        for w in re.findall(r"[\wÀ-ÿ]+", t):
            c[w.lower()] += 1
    return c


def resolve_unk(texto, lex, pendentes):
    """Troca cada ¤ pela maiúscula acentuada que forma uma palavra conhecida do próprio corpus."""
    def troca(m):
        w = m.group(0)
        if w == "¤":                      # símbolo solto (♪, ♥…): restaurado do original pelo chamador
            return "¤"
        n = w.count("¤")
        melhor, escore = None, 0
        for combo in itertools.product(CANDIDATAS, repeat=n):
            it = iter(combo)
            cand = "".join(next(it) if ch == "¤" else ch for ch in w)
            sc = lex.get(cand.lower(), 0)
            if sc > escore:
                melhor, escore = cand, sc
        if melhor is None:
            pendentes[w] += 1
            return w.replace("¤", "")
        if w.replace("¤", "").isupper() or (len(w) > 1 and w[1:].replace("¤", "").isupper()):
            melhor = melhor.upper()
        return melhor
    return _PAL.sub(troca, texto)


TERMOS = [("Ultimate Secret Ninja Art", "Arte Ninja Secreta Suprema"), ("Ultimate Ninja Art", "Arte Ninja Suprema"),
          ("Ultimate Eating Championship", "Campeonato Supremo de Comilança"), ("Shops District", "Distrito Comercial"),
          ("Frantic Mode", "Modo Frenético"), ("Modo Frantico", "Modo Frenético"), ("Secret Growth Medicine", "Remédio de Crescimento Secreto"), ("Secret Ninja Art", "Arte Ninja Secreta"),
          ("Ninja Art", "Arte Ninja"), ("Skip Story", "Pular história"), ("Top Secret", "Ultrassecreto"), ("Diorama Mode", "Modo Diorama"),
          ("Shinobi Select", "Seleção Shinobi"), ("Teaser Art", "Arte de teaser"), ("Frantic", "Frenético"), ("Outfits", "Roupas"), ("Outfit", "Roupa")]


REGRAS = [(r"\b(\d)o (Nível|andar|Andar)", r"\1° \2"), (r"\bCut-In Collection\b", "Coleção de Cut-Ins"),
          (r"\bScarlet (\w+) Coleção de Cut-Ins", r"Coleção de Cut-Ins de \1 (Scarlet)"),
          (r"\bHanzArc\b", "Arco Hanzō"), (r"\bVids\b", "Vídeos"), (r"\bVisuals\b", "Cenas"), (r"\bPacote Arte\b", "Arte de pacote"),
          (r"\bPerna Alta\b", "Cavada"), (r"\bMed\.", "Rem."), (r"\bcaracteres?\b", "personagem"), (r"\bCaracteres?\b", "Personagem"),
          (r"\bem Stock\b", "em estoque"), (r"\bMedicina (do|de) Crescimento", r"Remédio \1 Crescimento"), (r"\bmedicina (do|de) crescimento", r"remédio \1 crescimento")]


# --- português europeu -> pt-BR (a MT às vezes escapa) ---
def _demasiado(m):
    novo = m.group(2) + " demais"
    return novo[0].upper() + novo[1:] if m.group(1)[0].isupper() else novo


def _gerundio(m):
    v = m.group(3)
    g = {"ar": "ando", "er": "endo", "ir": "indo", "or": "ondo"}[v[-2:]]
    return {"continua": "continua", "continuam": "continuam", "continuar": "continuar",
            "continuou": "continuou"}[m.group(1)] + " " + v[:-2] + g


REGRAS_PTBR = [(r"\b([Dd]emasiado) (\w+)", _demasiado),
               (r"\bMiúda\b", "Garota"), (r"\bmiúda\b", "garota"), (r"\bMiúdas\b", "Garotas"), (r"\bmiúdas\b", "garotas"),
               (r"\btua\b", "sua"), (r"\bteu\b", "seu"), (r"\btuas\b", "suas"), (r"\bteus\b", "seus"),
               (r"\b(continua|continuam|continuar|continuou)( )a (\w+(?:ar|er|ir|or))\b", _gerundio),
               (r"\bMGM\b", "BGM"), (r"\bSuper-Arte Ninja Secreta Scroll\b", "Pergaminho da Arte Ninja Ultrassecreta"),
               (r"\bSuper-Secret Ninja Scroll\b", "Pergaminho Ninja Ultrassecreto"), (r"\bYin Scroll\b", "Pergaminho Yin"), (r"\bYang Scroll\b", "Pergaminho Yang"),
               (r"\bSuper-Secret\b", "Ultrassecreto"), (r"\bNinja Scroll\b", "Pergaminho Ninja"), (r"\bshinobi grunts\b", "capangas shinobi"),
               (r"\bAcolyte Shinobi\b", "Shinobi Acólito"), (r"\bNinja Room\b", "Quarto Ninja"), (r"\bsettlement\b", "povoado"),
               (r"\bsó tenho que ter\b", "preciso ter"),
               (r"Combo de ([\d.]+) (pontos|ponto)", r"Combo de \1 acertos"), (r"\bHee hee\b", "Hi hi"), (r"\bHee\b", "Hi"),
               (r"\bHooray\b", "Viva"), (r"\bWhoa\b", "Uau"), (r"\bEek\b", "Ai"), (r"\bAck\b", "Argh"), (r"\bPhew\b", "Ufa"),
               (r"\bOh, shoot\b", "Ah, droga"), (r"\bPardon me\b", "Com licença"), (r"\bgulps\b", "engole em seco"), (r"\blech\b", "tarado"),
               (r"\bjugs\b", "peitões"), (r"\bduh\b", "ué"), (r"<s_adv_drop_rain>Drip\.", "<s_adv_drop_rain>Pingo."), (r"\bAWOL\b", "ausentes sem licença"),
               (r"\bboobslap\b", "tapa nos peitos"), (r"one-on-mob", "um contra todos"), (r"\"perks\"", "\"vantagens\""), (r"\bSheesh\b", "Nossa"),
               (r"North Gate Square", "Praça do Portão Norte"), (r"\"maliceweed\"", "\"erva-malícia\""), (r"\bnormies\b", "gente normal"), (r"\btagalong\b", "agregado"),
               (r"\* Huff \* Puff \* Pant \*", "* Ufa * Ufa * Ofego *"), (r"Grunt Mountain", "Montanha Grunt"), (r"Mis\.\.\.Tress\.\.\.Ha", "Se...nho...ra...Ha"),
               (r"big boobie bun", "pão de peitões"), (r"\bshoot\b", "droga"),
               (r"Squid Seco Ramen: Futomaki Edition Plus Sweets!", "Ramen de Lula Seca: Edição Futomaki com Doces Extras!"),
               (r"Ekshquez me, coul eu tenho anoder\.\.\.\?", "Ixcuse, pode mi dá ouuutro...?"), (r"um scr\.\.\. atch\.\.\.", "um arr... anhão..."),
               (r"Super-Segredo Arte Pergaminho Ninja", "Pergaminho da Arte Ninja Ultrassecreta"), (r"Arte Pergaminho Ninja", "Pergaminho da Arte Ninja"),
               (r"\bSuper-Segred[oa]\b", "Ultrassecreto"), (r"\bSra\. Haruka\b", "Senhora Haruka"), (r"\bSra\. ", "Senhora "),
               (r"conhecê-lo\b", "te conhecer"), (r"conhecê-los\b", "conhecer vocês"), (r"\bshinobi mal\b", "shinobi do mal"), (r"\bShinobi mal\b", "Shinobi do mal"),
               (r"\bSala Ninja\b", "Quarto Ninja"), (r"\bTee hee\b", "Hi hi"), (r"\bHi hi hee hee\b", "Hi hi hi hi"), (r"\bPant Pant Pant\b", "Ofego, ofego"),
               (r"\bum ienes\b", "um iene"),
               (r"Hebijo Clandestin[ao] Academia de Meninas", "Academia Clandestina Feminina de Hebijo"), (r"Academia das Meninas Clandestinas Hebijo", "Academia Clandestina Feminina de Hebijo"),
               (r"Academia das Meninas Gessen", "Academia Feminina de Gessen"), (r"\bJugs\b", "Peitões"),
               (r"Pelo amor de Deus, eu não vou te respeitar", "Em nome da justiça, eu não vou te perdoar"), (r"\bHi hi hee\b", "Hi hi hi"),
               (r"mulheres (?:da |de )classe alta", "veteranas"), (r"mulheres (?:da |de )classe baixa", "novatas"), (r"\b1o ano\b", "primeiro ano"), (r"\b2o ano\b", "segundo ano"), (r"\b3o ano\b", "terceiro ano"),
               (r"Mestre Suzune", "Mestra Suzune"), (r"(\d)º", r"\1o"), (r"(\d)ª", r"\1a"), (r"\bOh, meu Deus\b", "Nossa"),
               (r"\bSkip Story\b", "Pular história"), (r"\bDiorama Pose\b", "pose de Diorama")]
REGRAS = REGRAS + REGRAS_PTBR


def termos(pt):
    for a, b in TERMOS:
        pt = pt.replace(a, b)
    for a, b in REGRAS:
        pt = re.sub(a, b, pt)
    return pt


def sem_pontuacao_espuria(en, pt):
    """O MT acrescenta '.'/'?' a rótulos curtos ("Sim.", "Sério?"): tira se o original não tinha."""
    if "\n" in en or len(en) > 60:
        return pt
    e = en.rstrip()
    if e and e[-1] not in ".!?…:)」\"'" and re.search(r"[A-Za-z]", e):
        pt = re.sub(r"[.?]+(?=(\s*$))", "", pt.rstrip()) if not re.search(r"\.\.\.$", pt) else pt
    return pt


SIMBOLOS = re.compile(r"[♪♥♡☆★※♫♬→←↑↓■□●○△▲▽◇ﾆ]")
# ﾆ ﾄ (U+FF61-FF9F, meia-largura) são códigos de ícone da fonte, não japonês: ficam fora do CJK
CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")   # só kana/kanji; ＝ ！ (largura total) e ﾆ não contam


def restaura_simbolos(en, pt):
    """Cada ¤ solto volta a ser o símbolo correspondente do original (na ordem); sem par, some."""
    simb = SIMBOLOS.findall(re.sub(r"<[^>]*>|\[[▽◇]\]", "", en))
    for _ in range(pt.count("ﾆ")):                 # ﾆ que a MT já manteve não conta de novo
        if "ﾆ" in simb: simb.remove("ﾆ")
    it = iter(simb)
    out = re.sub(r"\s?¤", lambda m: (" " if m.group(0).startswith(" ") else "") + next(it, ""), pt)
    return re.sub(r"(ﾆ)(?=[^\s①-⑳])", r"\1 ", out)      # ícone da fonte seguido de espaço


NOMES_COLADOS = (("Hanz", "ō"), ("Yagy", "ū"), ("Kotar", "ō"), ("Kager", "ō"), ("Daigor", "ō"), ("Saburou", "ō"))


def junta_macron(pt):
    """O MT cola o nome à palavra seguinte ("Hanz¤para"): devolve o macron e reabre o espaço."""
    for base, m in NOMES_COLADOS:
        if base == "Saburou":
            continue
        pt = re.sub(re.escape(base) + r"¤(?=[A-Za-zÀ-ÿ])", base + m + " ", pt)
    pt = re.sub(r"seq¤ência", "sequência", pt)
    return pt


MINUSC_APOS_ICONE = re.compile(r"(?<=[a-zà-ú]) ([①-⑳]) ([A-ZÁÉÍÓÚ])(?=[a-zà-ú])")


def minusc_apos_icone(pt):
    """"Pressione ⑩ Para trancar" -> "Pressione ⑩ para trancar" (o MT capitaliza depois do ícone)."""
    return MINUSC_APOS_ICONE.sub(lambda m: " %s %s" % (m.group(1), m.group(2).lower()), pt)


def nota_final(en, pt):
    """Mantém o ♪ (ou ♥) que o MT descarta no fim da fala."""
    for sy in ("♪", "♥", "♡"):
        if en.rstrip().endswith(sy) and not pt.rstrip().endswith(sy):
            pt = pt.rstrip() + " " + sy
    return pt


_ADJ = "bom|bravo|molhado|tonto|animado|exausto|encharcado|contaminado|ocupado|surpreso|cansado|sozinho|pronto|apaixonado|assustado|preocupado|envergonhado|calmo|feliz|nervoso|tranquilo|satisfeito|impressionado|obrigado|confuso|machucado|ferido|enjoado|fraco|forte|esperto|inteiro|louco|sério|curioso|sensível|vazio|derrotado|impotente|ótimo|sortudo|irritado|furioso|bobo|travesso|ansioso"
_FEM = {"bom": "boa", "bravo": "brava", "molhado": "molhada", "tonto": "tonta", "animado": "animada", "exausto": "exausta", "encharcado": "encharcada",
        "contaminado": "contaminada", "ocupado": "ocupada", "surpreso": "surpresa", "cansado": "cansada", "sozinho": "sozinha", "pronto": "pronta",
        "apaixonado": "apaixonada", "assustado": "assustada", "preocupado": "preocupada", "envergonhado": "envergonhada", "calmo": "calma", "nervoso": "nervosa",
        "tranquilo": "tranquila", "satisfeito": "satisfeita", "impressionado": "impressionada", "obrigado": "obrigada", "confuso": "confusa", "machucado": "machucada",
        "ferido": "ferida", "enjoado": "enjoada", "fraco": "fraca", "forte": "forte", "esperto": "esperta", "inteiro": "inteira", "louco": "louca", "sério": "séria",
        "curioso": "curiosa", "sensível": "sensível", "vazio": "vazia", "derrotado": "derrotada", "impotente": "impotente", "ótimo": "ótima", "sortudo": "sortuda",
        "irritado": "irritada", "furioso": "furiosa", "bobo": "boba", "travesso": "travessa", "ansioso": "ansiosa", "feliz": "feliz"}


def feminino(pt):
    """Falas de batalha (Sub): todas as personagens são mulheres; o MT usa o masculino por padrão."""
    pt = re.sub(r"\b(sou|estou|fiquei|fico|ficar|ficarei|me sinto|serei|fui|estava|era|estarei)((?: tão| muito| super| bem| realmente| totalmente| meio| quase| até| ainda| só)*) (%s)\b" % _ADJ,
                lambda m: "%s%s %s" % (m.group(1), m.group(2), _FEM[m.group(3)]), pt)
    pt = re.sub(r"\bsou o melhor\b", "sou a melhor", pt)
    pt = re.sub(r"\bse eu mesmo\b", "se eu mesma", pt)
    pt = re.sub(r"\bsou o\b(?= (?:mais|maior|menor|melhor))", "sou a", pt)
    return pt
