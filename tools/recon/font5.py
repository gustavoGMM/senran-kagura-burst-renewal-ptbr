import struct
base="/mnt/user-data/uploads/Senran Kagura Burst ReNewal/GameData/Localize/"
def key(ch): 
    e=ch.encode(); return int.from_bytes(e,"big"),len(e)
need="ãõáàâêéíóôúçÃÕÁÀÂÊÉÍÓÔÚÇüÜ¿¡“”‘’…–—ºª"
for lang in ["EN","FR"]:
    b=open(base+lang+"/system/font/binary_win_00.bin","rb").read()
    n=struct.unpack_from("<I",b,0x1c)[0]  # 225/256
    recs=[]
    o=48
    while o+56<=len(b) and len(recs)<n+40:
        z,k,l=struct.unpack_from("<III",b,o)
        if z!=0 or l not in (1,2,3) or k==0: break
        recs.append(k); o+=56
    print(lang,"registros lidos:",len(recs),"de",n,"fim em",o)
    def dec(k):
        try: return k.to_bytes((k.bit_length()+7)//8,"big").decode()
        except: return "?"
    chars=[dec(k) for k in recs]
    print(" nao-ASCII presentes:",''.join(c for c in chars if len(c.encode())>1 and c!="?"))
    print(" faltam p/ pt-BR:",''.join(c for c in need if key(c)[0] not in recs))
