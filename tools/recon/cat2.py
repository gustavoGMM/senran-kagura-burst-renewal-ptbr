import re,collections
base="/mnt/user-data/uploads/Senran Kagura Burst ReNewal/GameData/"
def strs(b):
    out=[]
    for m in re.finditer(rb"[^\x00]{3,}",b):
        try: s=m.group().decode("utf-8")
        except: continue
        if re.search(r"[A-Za-z぀-ヿ一-鿿]",s): out.append((m.start(),s))
    return out
for f in ["Localize/EN/Binary/Text/EN.cat","Localize/EN/Binary/Text/Sub.cat","Localize/EN/Binary/Adv/AdvText.cat","Localize/FR/Binary/Text/FR.cat","Binary/Text/JP.cat","Binary/Text/Sub.cat","Binary/Adv/AdvText.cat"] if False else ["Localize/EN/Binary/Text/EN.cat","Localize/EN/Binary/Text/Sub.cat","Localize/EN/Binary/Adv/AdvText.cat","Localize/FR/Binary/Text/FR.cat","Binary/Text/JP.cat","Binary/Text/Sub.cat"]:
    try: b=open(base+f,"rb").read()
    except Exception as e: print(f,"nao staged");continue
    s=strs(b)
    chars=sum(len(x[1]) for x in s)
    print(f"== {f}: {len(s)} strings, {chars} chars")
    pats=collections.Counter()
    for _,t in s:
        for m in re.findall(r"%[0-9]*[sdxf]|\{[^}]{1,12}\}|<[^>]{1,12}>|\\n|\[[^\]]{1,10}\]|#[A-Za-z0-9]{1,6}|@[A-Za-z0-9]{1,6}",t): pats[m]+=1
    print(" controles:",pats.most_common(14))
    nonascii=collections.Counter(c for _,t in s for c in t if ord(c)>127)
    print(" nao-ASCII:",''.join(c for c,_ in nonascii.most_common(40)))
    ml=max(s,key=lambda x:len(x[1])) if s else None
    print(" maior string:",len(ml[1]) if ml else 0)
