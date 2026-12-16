#!/usr/bin/env python3
"""Gera tools/skb_manual_en_itens.json: nomes de itens/roupas/cenários/músicas (EN.cat membro 2/3) em pt-BR, por regras + dicionário.
Uso: python3 -I tools/gen_itens.py work/corpus/EN.jsonl"""
import json, re, sys
G = {  # exatos
"Puppet":"Marionete","Lesser Shinobi":"Shinobi inferior","Acolyte Shinobi":"Shinobi acólita","Greater Shinobi":"Shinobi superior","Badger Shinobi":"Shinobi Texugo","Crow Shinobi":"Shinobi Corvo",
"Bear Shinobi":"Shinobi Urso","Rat Shinobi":"Shinobi Rato","Turtle Shinobi":"Shinobi Tartaruga","Regular Student":"Aluna comum","Monkey Shinobi":"Shinobi Macaco","Rabbit Shinobi":"Shinobi Coelho",
"Wolf Shinobi":"Shinobi Lobo","Sheep Shinobi":"Shinobi Ovelha","Owl Shinobi":"Shinobi Coruja","Festival Girl":"Garota do festival","Arty. Festival Girl":"Garota do festival (artista)",
"Armored Puppets":"Marionetes blindadas","Thug (Knife)":"Brutamontes (faca)","Thug (Big)":"Brutamontes (grandalhão)","Evil Shinobi":"Shinobi do Mal",
"Hanzō Uniform (Scarf)":"Uniforme Hanzō (cachecol)","Jeans & T-Shirt":"Jeans e camiseta","School Jersey":"Agasalho escolar","Sexy Sweater":"Suéter sexy",
"Hebijo Uniform (Spats)":"Uniforme Hebijo (calça justa)","Hebijo Uniform (Mini-skirt)":"Uniforme Hebijo (minissaia)","Hebijo Uniform (Micro-mini)":"Uniforme Hebijo (microssaia)",
"Hebijo Uniform (Damaged w/Kneesocks)":"Uniforme Hebijo (rasgado, com meias três-quartos)","Hebijo Uniform (Long Skirt)":"Uniforme Hebijo (saia longa)",
"Re:Newal Old Hanzō Uniform":"Uniforme Hanzō antigo (Re:Newal)","Re:Newal Burst Girls Uniform":"Uniforme Burst Girls (Re:Newal)","School Bloomers":"Bloomer escolar",
"Festival Happi":"Happi de festival","Girl's One-Piece":"Maiô inteiro feminino","Swimsuit & Tee":"Maiô e camiseta","Sexy Maid":"Empregada sexy","Sexy Miko":"Miko sexy","Nun":"Freira",
"Pit Girl":"Garota de boxe","Famitsu T-Shirt":"Camiseta Famitsu","Bus-Tee":"Camiseta de ônibus","Famitsu Swimsuit":"Maiô Famitsu","Shinobi Happi":"Happi shinobi",
"[Buffer] Freedom Outfit":"[Buffer] Traje da Liberdade","Top Cover T-Shirt":"Camiseta de capa","Sexy Knit":"Tricô sexy","Sexy Open Dress":"Vestido aberto sexy","Dengeki Bikini":"Biquíni Dengeki",
"Sexy Wedding":"Noiva sexy","Leo's Outfit":"Roupa do Leo","Yūyaki's Outfit":"Roupa da Yūyaki","Sexy General":"General sexy","Sexy Knight":"Cavaleira sexy","Yōma General":"General yōma",
"Naraku's Parka":"Parca do Naraku","Naraku's Parka (No Hood)":"Parca do Naraku (sem capuz)","Cutie ♡ Melon":"Cutie ♡ Melão","Cutie ♡ Peach":"Cutie ♡ Pêssego","Tiger Gal":"Garota Tigre",
"Famitsu Water Bubble One-Piece":"Maiô de bolhas Famitsu","GEO Idol Fan Club Tee":"Camiseta do fã-clube GEO Idol","Beautiful Something Yukata":"Yukata Algo Belo","Barely ☆ Outdoors":"Quase ☆ ao ar livre",
"Bondage Police":"Policial bondage","Sexy T-Shirt":"Camiseta sexy","Fresh One-Piece":"Maiô fresquinho","T-Shirt & Hot Pants":"Camiseta e shortinho","Soaking Wet Bloomers":"Bloomer encharcado",
"School & Gym Combo":"Combo escola e ginástica","Sexy Waitress":"Garçonete sexy","High-Leg Swimsuit":"Maiô cavado","Sexy Apron":"Avental sexy","Emo Cut":"Corte emo","Drill Pigtails":"Maria-chiquinhas em espiral",
"Short Bob":"Chanel curto","Parted Bangs":"Franja repartida","Loose Perm":"Permanente solta","Bob":"Chanel","Black Tartan":"Xadrez preto","Python":"Pele de cobra","Melon":"Melão",
"Collab. (DOA Kasumi)":"Colab. (DOA Kasumi)","Kunoichi Outfit":"Traje de kunoichi","Punk Outfit":"Traje punk","Camisole":"Camisola",
"Sailor Cap":"Boné de marinheiro","Pres. Haru's Hat":"Chapéu da Pres. Haru","Sexual Haramen":"Haramen sexual","Leo's Ornament":"Enfeite do Leo","General's Helmet":"Elmo de general",
"Sakura Hairclip":"Presilha de sakura","Cutie ♡ Melon Hairclip":"Presilha Cutie ♡ Melão","Tiger Gal Hat":"Chapéu de Garota Tigre","Bondage Police Cap":"Quepe de policial bondage",
"Sexy Knit Cat Ears":"Orelhas de gato de tricô sexy","Tennis Visor":"Viseira de tênis","Open Dress Hairclip":"Presilha de vestido aberto","Chocolate (Head)":"Chocolate (cabeça)",
"Black-Rim Glasses":"Óculos de aro preto","Red-Rim Glasses":"Óculos de aro vermelho","Tengu Mask":"Máscara de Tengu","Leather Eyepatch":"Tapa-olho de couro","BC Mask Visor":"Viseira da Máscara BC",
"Hannya of Love":"Hannya do Amor","Wrathful Hag":"Bruxa Furiosa","Bean Sprout Mask":"Máscara de broto de feijão","Sakura Earrings":"Brincos de sakura","Sakura Sunglasses":"Óculos de sol sakura",
"Hipster Glasses":"Óculos hipster","Collar (Chain)":"Colar (corrente)","Murakumo (No Mask) Badge":"Emblema da Murakumo (sem máscara)","Ryōna Badge":"Emblema da Ryōna","Solo Bracelet":"Pulseira avulsa",
"Set Bracelet":"Pulseira em par","Sakura Kodachi":"Kodachi de sakura","Barbecue Skewer":"Espeto de churrasco","Nun's Veil":"Véu de freira","Miko's Headdress":"Adereço de miko",
"Dengeki Peach Buns":"Coques Dengeki Pêssego","Yōma General's Headdress":"Adereço de general yōma","Shinobi Scarf":"Cachecol shinobi","Bat":"Morcego","Worn Briefs":"Calcinha usada","Worn Bloomers":"Bloomer usado",
"Regular Strand":"Mecha comum","Side Knot Xt.":"Nó lateral (ext.)","Shinobi Settlement":"Povoado shinobi","Catnip Hot Springs (Day)":"Termas Catnip (dia)","Catnip Hot Springs (Night)":"Termas Catnip (noite)",
"Shinobi Festival Entrance":"Entrada do Festival Shinobi","Tropical Beach":"Praia tropical","Forest of Requiem":"Floresta do Réquiem","Festival Grounds":"Terreno do festival","Snow Festival Grounds":"Terreno do Festival da Neve",
"Inside the Hot Springs":"Dentro das termas","Neon Life District (Night)":"Distrito Neon Life (noite)","Neon Life District (Day)":"Distrito Neon Life (dia)","East Station Shops (Day)":"Lojas da Estação Leste (dia)",
"East Station Shops (Night)":"Lojas da Estação Leste (noite)","Theta Shop":"Loja Theta","fammys & Otakara Soko":"fammys e Otakara Soko","Hanzō - 2nd Floor (Alt.)":"Hanzō - 2º andar (alt.)",
"Hanzo -Ninja Room-":"Hanzō -Quarto Ninja-","Hebijo -Ninja Room-":"Hebijo -Quarto Ninja-","Gessen -Ninja Room-":"Gessen -Quarto Ninja-","New Hebijo -Ninja Rm.-":"Nova Hebijo -Quarto Ninja-",
"Abyssal World - Field":"Mundo Abissal - Campo","Abyssal Wld. - Sanctuary":"Mundo Abissal - Santuário","Hanzō - Ninja Room":"Hanzō - Quarto Ninja","Hebijo - Ninja Room":"Hebijo - Quarto Ninja",
"Gessen - Ninja Room":"Gessen - Quarto Ninja","New Hebijo - Ninja Room":"Nova Hebijo - Quarto Ninja","Gessen Ninja Room":"Quarto Ninja de Gessen","Hebijo Ninja Room":"Quarto Ninja de Hebijo",
"Power Butt 1":"Bumbum poderoso 1","Kitty Pose 1":"Pose de gatinha 1","Kitty Pose 2":"Pose de gatinha 2","Hand Bra":"Sutiã de mão","Lying on Belly":"Deitada de barriga para baixo",
"Lovey-Dovey Couple (L)":"Casal apaixonado (E)","Lovey-Dovey Couple (R)":"Casal apaixonado (D)","The Power of Kagan":"O Poder do Kagan","Mirai and Futsure":"Mirai e Futsure","For Master Kurokage":"Pelo Mestre Kurokage",
"Floral Freedom":"Liberdade floral","Swear to Dōgen":"Juramento ao Dōgen","Super Duper Masochism":"Masoquismo super hiper","Chaos in Bloom":"Caos em flor","Chaos in Bloom (loop)":"Caos em flor (loop)",
"Shinobi Training":"Treinamento shinobi","Destiny (Shinobi Law)":"Destino (Lei Shinobi)","I'm Such a Tease":"Sou uma provocadora","Duel Rhapsody":"Rapsódia do Duelo","Duel Rhapsody NEO":"Rapsódia do Duelo NEO",
"Readiness of Shinobi":"Prontidão da shinobi","Girl Talk":"Papo de garotas","The Crimson Law (Inst.)":"A Lei Carmesim (inst.)","Heat Haze (Inst.)":"Miragem de calor (inst.)","Heat Haze":"Miragem de calor",
"Tears of an Evil Shinobi":"Lágrimas de uma shinobi do mal","SUNSHINE FES (Instrumental)":"SUNSHINE FES (instrumental)","SUNSHINE FES (Short ver.)":"SUNSHINE FES (versão curta)","SUNSHINE FES (Full ver.)":"SUNSHINE FES (versão completa)",
"Defending the Festival Platforms":"Defendendo as plataformas do festival","Festival Resounds in the Mountains":"O festival ecoa nas montanhas","Splendor of Edo":"Esplendor de Edo","Hot Snowscape":"Paisagem nevada ardente",
"Candy Theme Park":"Parque temático de doces","Red Hot KAZAN":"KAZAN em brasa","Hien's Wielder's Search":"A busca pela portadora da Hien","Futsure's Idea":"A ideia da Futsure","Je Suis La Ninja Japonaise":"Eu sou a ninja japonesa",
"Indigo Murasaki's True Feelings":"Os verdadeiros sentimentos de Murasaki Anil","Hanabi Goes Kaboom!":"Hanabi explode!","Stylish SHADOW":"SOMBRA estilosa","Water Dragon of Nanyō":"O dragão da água de Nanyō",
"Soul of Ryofu":"Alma de Ryofu","Proof of the Azure Power":"Prova do poder azul","It's Summer on the Shinobi Beach!":"É verão na praia shinobi!","The Meaning of the Festival":"O significado do festival",
"Festival Platform Smash":"Esmague as plataformas do festival","The Trouble with Frenemies":"O problema das amigas-inimigas","Just a Biiiiiit":"Só um pouquiiiinho","Shinobi Window Shopping":"Vitrine shinobi",
"Trick or Tr...ick?":"Doce ou Tr...uque?","Rinne (Instrumental)":"Rinne (instrumental)","Rinne (Short ver.)":"Rinne (versão curta)","Power of the Super-Secret Ninja Art Scroll":"O poder do Pergaminho da Arte Ninja Ultrassecreta",
"Controlled Puppeteer":"Titereira controlada","Burning Fury - Versus Yomi ver.":"Fúria ardente - versão contra Yomi","Burning Fury - Versus Hikage ver.":"Fúria ardente - versão contra Hikage","Burning Fury - Versus Mirai ver.":"Fúria ardente - versão contra Mirai",
"Rose":"Rosa","Scarlet Stream":"Torrente escarlate","Beautiful Flash":"Clarão belíssimo","Peach":"Pêssego","Dance (Follow)":"Dança (seguir)","Shinobi Action Pose 1":"Pose de ação shinobi 1","Shinobi Action Pose 2":"Pose de ação shinobi 2",
"Busty Curve Pose":"Pose de curvas fartas","Futomaki Bite (Vertical)":"Mordida de futomaki (vertical)","Futomaki Bite (Horizontal)":"Mordida de futomaki (horizontal)","Promise (Handshake)":"Promessa (aperto de mão)",
"Glasses Tweak":"Ajeitando os óculos","Glasses Tweak (Sitting)":"Ajeitando os óculos (sentada)","Royal Couple (Girl)":"Casal real (garota)","Skirt Flip":"Levantar a saia","Futomaki Roll":"Rolinho de futomaki",
"Ninja Room":"Quarto Ninja","Shinobi Select":"Selecionar shinobi","Pause":"Pausa","Update Info":"Informações da atualização","Ninto Concept Art":"Arte conceitual do Ninto","Tan":"Bronzeado","Tan (Lines)":"Bronzeado (marcas)",
"Win Con.":"Cond. de vitória","Sec. Gro. Med. x 4":"Rem. Cresc. Sec. x 4","Sec. Gro. Med. x 12":"Rem. Cresc. Sec. x 12","Short Dash Upgrade":"Melhoria da Corrida curta","Ninja Arts Gauge Regeneration":"Regeneração da barra de Artes Ninja",
"Increase Ninja Arts Gauge":"Aumento da barra de Artes Ninja","Addition of Hyper Armor":"Adição de Hyper Armor","Ninja Arts Gauge Recovery with Taunt":"Recuperação da barra de Artes Ninja com provocação","Limit Break Upgrade":"Melhoria do Limit Break",
"Total Score":"Pontuação total","Total EXP":"EXP total","Highest Combo":"Maior combo","Linked Aerial Raves":"Raves aéreos encadeados","Fusion A. Raves":"Raves aéreos de fusão",
"Hometown's Shrine":"Santuário da cidade natal","Asuka's Family Sushi Shop":"Sushiaria da família da Asuka","Package Art (Skirting Shadows)":"Arte da embalagem (Skirting Shadows)",
"Nice to Meet You. I'm Asuka (Skirting Shadows Teaser Art)":"Prazer, eu sou a Asuka (arte teaser de Skirting Shadows)","KAGURA -Young & Bright Boys- (April Fool's Project)":"KAGURA -Young & Bright Boys- (projeto de 1º de abril)",
"Full Bloom (Skirting Shadows Visual)":"Flor plena (visual de Skirting Shadows)","Kept You Waiting, Huh? This is Homura (Burst Teaser Visual)":"Esperou muito, né? Aqui é a Homura (visual teaser de Burst)",
"SENRAN KAGURA Burst (Burst Key Visual)":"SENRAN KAGURA Burst (visual principal de Burst)","Second Bloom (Burst Re:Newal)":"Segunda flor (Burst Re:Newal)","Hanzō - Campus (Dusk)":"Hanzō - Campus (entardecer)",
"Hanzō - Campus (Day)":"Hanzō - Campus (dia)","Hanzō - Rooftop (Dusk)":"Hanzō - Terraço (entardecer)","Tropical Beach (Dusk)":"Praia tropical (entardecer)","Tropical Beach (Night)":"Praia tropical (noite)",
"Sensōji - Streets":"Sensōji - Ruas","Sensōji - Grounds":"Sensōji - Terreno","Hanzō - Campus (Dia)":"Hanzō - Campus (dia)"}
COR = {"Rainbow":"Arco-íris","Striped":"Listrado","Black Tartan":"Xadrez preto","Strawberry":"Morango","Sunrise":"Nascer do sol","Python":"Pele de cobra","Snow Checkers":"Xadrez neve","Melon":"Melão",
"Sunshine":"Raio de sol","Grid":"Grade","Wrapping":"Embrulho","Dark Grey":"Cinza-escuro","Pure White":"Branco puro","Lovely Heart":"Coração fofo","Rose Pink":"Rosa-claro","Power Red":"Vermelho vivo",
"Military":"Militar","Sister Blue":"Azul Sister","Adult":"Adulto","Monochrome":"Monocromático","Classic":"Clássico"}
PEC = [("Small High Leg","Cavada pequena"),("High Leg Thong","Fio-dental cavado"),("High Leg","Cavada"),("Low Rise","Cós baixo"),("Thong","Fio-dental")]
LOC = {"Campus":"Campus","Gym":"Ginásio","Rooftop":"Terraço","Castle Top":"Topo do castelo","Streets":"Ruas","Grounds":"Terreno","Forest of Requiem":"Floresta do Réquiem","Festival Grounds":"Terreno do festival",
"Snow Festival Grounds":"Terreno do Festival da Neve","Tropical Beach":"Praia tropical","Shinobi Festival":"Festival Shinobi","Inside the Hot Springs":"Dentro das termas"}
ARC = {"Hanzō Arc":"Arco Hanzō","Hebijo Arc":"Arco Hebijo","Yumi Arc":"Arco Yumi","Miyabi Arc":"Arco Miyabi"}
HIST = {"Let's All Eat Futomaki Rolls":"Vamos todas comer futomaki","Chasing Katsuragi":"Perseguindo a Katsuragi","Remembering Rin":"Lembrando da Rin","Sibling Feud, Ikaruga and Murasame":"Briga de irmãos, Ikaruga e Murasame",
"Short Break":"Breve pausa","Hibari in Danger":"Hibari em perigo","Waiting at the Hospital":"Esperando no hospital","New Friends":"Novas amigas","Yagyū Fighting Solo":"Yagyū luta sozinha",
"Asuka and Homura at Hanzō's Sushi Shop ":"Asuka e Homura na sushiaria do Hanzō","Asuka and Homura at Hanzō's Sushi Shop":"Asuka e Homura na sushiaria do Hanzō","End of a Battle":"Fim de uma batalha",
"Asuka Going to School with Toast":"Asuka indo para a escola com torrada","Mirai's Entry to Hebijo":"A entrada da Mirai em Hebijo","Hebijo Elite Members":"As integrantes da Elite de Hebijo",
"Make Hikage Laugh! Homura's Best One-Shot Gag!":"Faça a Hikage rir! A melhor piada instantânea da Homura!","Duel Between Yomi and Ikaruga":"Duelo entre Yomi e Ikaruga","Hebijo's Hot Springs Vacation":"Férias de Hebijo nas termas",
"Hot Springs Encounter with Hanzō Academy":"Encontro nas termas com a Academia Hanzō","Momentary Break":"Pausa momentânea","Mirai's Death? Hikage's Despair":"A morte da Mirai? O desespero da Hikage",
"Understanding Between Yomi and Ikaruga":"Entendimento entre Yomi e Ikaruga","Internal Conflict of Hebijo -Deepening Rivalry-":"Conflito interno de Hebijo -Rivalidade crescente-","Believing in the Hanzō Victory":"Acreditando na vitória de Hanzō",
"After the Showdown":"Depois do confronto","Shadow on a Full Moon":"Sombra na lua cheia","Because We Think of Each Other":"Porque pensamos uma na outra","The Spot I Always Come Back To":"O lugar para onde sempre volto"}
def tr(en):
    s=en.strip()
    if s in G: return G[s]
    m=re.fullmatch(r"(Scarlet )?(\w+) Cut-In Collection",s)
    if m: return "Coleção de cut-ins da %s%s"%(m.group(1) and "Scarlet " or "",m.group(2))
    m=re.fullmatch(r"DLC (\d) Cut-In Collection",s)
    if m: return "Coleção de cut-ins do DLC "+m.group(1)
    m=re.fullmatch(r"True Kagura Cut-In Collection",s)
    if m: return "Coleção de cut-ins da Kagura Verdadeira"
    m=re.fullmatch(r"(Scarlet \w+|Scarlet Ryōki)'s Voice Set",s)
    if m: return "Conjunto de vozes da "+m.group(1)
    m=re.fullmatch(r"(\w+) Character Portrait \((.+)\)",s)
    if m: return "Retrato de %s (%s)"%(m.group(1),m.group(2))
    m=re.fullmatch(r"Secret Summon Animal Sumie \((.+)\)",s)
    if m: return "Sumiê do animal de invocação secreta (%s)"%m.group(1)
    m=re.fullmatch(r"(\w+)'s Sakura (Swimsuit|Hair)",s)
    if m: return ("Maiô sakura da " if m.group(2)=="Swimsuit" else "Cabelo sakura da ")+m.group(1)
    m=re.fullmatch(r"(Asuka|Yumi|Homura|Miyabi|Renka|Ryōki|Yagyū|Daidōji|Jasmine|Imu|Ryōna|Ikaruga)'s Hairstyle",s)
    if m: return "Penteado da "+m.group(1)
    m=re.fullmatch(r"(.+?) (Hairstyle)",s)
    m=re.fullmatch(r"(\w+)'s Hairstyle",s)
    if m: return "Penteado da "+m.group(1)
    m=re.fullmatch(r"Jasmine's Hairstyle",s)
    m=re.fullmatch(r"Ryōna's Tiara",s)
    if m: return "Tiara da Ryōna"
    if s=="Angel's Halo": return "Auréola de anjo"
    if s=="Daidōji's Cap": return "Boné da Daidōji"
    if s=="Ryōki (No Halo)": return "Ryōki (sem auréola)"
    if s=="Yumiverine X": return "Yumiverine X"
    if s=="Orochi (Hebijo\nPrologue ver.)": return "Orochi (Hebijo\nversão do Prólogo)"
    m=re.fullmatch(r"Mikagura Outfit (\d)",s)
    if m: return "Traje Mikagura "+m.group(1)
    m=re.fullmatch(r"Idol Jump (\d)",s)
    if m: return "Pulo de idol "+m.group(1)
    m=re.fullmatch(r"(Sparkle|Heart|Star) \((.+)\)",s)
    if m:
        cc={"Light Blue":"Azul-claro","Red":"Vermelho","Blue":"Azul","Peach":"Pêssego","Sakura":"Sakura"}
        n={"Sparkle":"Brilho","Heart":"Coração","Star":"Estrela"}[m.group(1)]
        if m.group(2) in cc: return "%s (%s)"%(n,cc[m.group(2)])
    m=re.fullmatch(r"Lingerie (\d+)",s)
    if m: return s
    m=re.fullmatch(r"(Small High Leg|High Leg Thong|High Leg|Low Rise|Thong) \((.+)\)",s)
    if m:
        p=dict(PEC)[m.group(1)]; c=COR.get(m.group(2))
        if c: return "%s (%s)"%(p,c)
    m=re.fullmatch(r"(Hanzō|Hebijo|Sensōji) - (\w+(?: \w+)?) (\d+)",s)
    if m and m.group(2) in LOC: return "%s - %s %s"%(m.group(1),LOC[m.group(2)],m.group(3))
    m=re.fullmatch(r"(Forest of Requiem|Festival Grounds|Snow Festival Grounds|Tropical Beach|Shinobi Festival|Inside the Hot Springs) (\d+)",s)
    if m: return "%s %s"%(LOC[m.group(1)],m.group(2))
    m=re.fullmatch(r"(Hebijo - Castle Top|Hanzō - Rooftop|Hanzō - Gym|Hanzō - Campus) (\d+)",s)
    if m: return (m.group(1).replace("Castle Top","Topo do castelo").replace("Rooftop","Terraço").replace("Gym","Ginásio"))+" "+m.group(2)
    m=re.fullmatch(r"(.+?)\s*\((Hanzō Arc|Hebijo Arc|Yumi Arc|Miyabi Arc)\)",s)
    if m and m.group(1) in HIST or (m and m.group(1)+" " in HIST): return "%s (%s)"%(HIST.get(m.group(1),HIST.get(m.group(1)+" ")),ARC[m.group(2)])
    return None
if __name__=="__main__":
    out={}
    for l in open(sys.argv[1],encoding='utf-8'):
        r=json.loads(l); e=(r.get('text') or r.get('en') or '')
        if "\n" in e and e.strip()!="Orochi (Hebijo\nPrologue ver.)": continue
        t=tr(e)
        if t: out[e.strip()]=t
    # Sakura Hair de Imu etc.
    json.dump(out,open("tools/skb_manual_en_itens.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print(len(out))
