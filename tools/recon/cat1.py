import struct,math,collections,re
base="/mnt/user-data/uploads/Senran Kagura Burst ReNewal/GameData/"
def ent(d):
    c=collections.Counter(d);n=len(d)
    return -sum(v/n*math.log2(v/n) for v in c.values())
for f in ["Localize/EN/Binary/Text/EN.cat","Localize/EN/Binary/Text/Sub.cat","Localize/EN/Binary/Adv/AdvText.cat","Binary/Text/JP.cat"]:
    b=open(base+f,"rb").read()
    print("==",f,len(b),"entropy %.2f"%ent(b[0x40:0x40+65536]))
    print(b[0x40:0x40+160].hex(" "))
    # ascii / utf16 string detection
    a=re.findall(rb"[ -~]{6,}",b[:20000])
    u=re.findall(rb"(?:[ -~]\x00){6,}",b[:200000])
    print(" ascii runs:",len(a),[x[:40] for x in a[:3]])
    print(" utf16 runs:",len(u))
