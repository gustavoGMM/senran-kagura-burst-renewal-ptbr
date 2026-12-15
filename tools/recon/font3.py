import struct
base="/mnt/user-data/uploads/Senran Kagura Burst ReNewal/GameData/Localize/"
need="ãõáàâêéíóôúçÃÕÁÀÂÊÉÍÓÔÚÇüÜ¿¡“”‘’…–—ºª"
for lang in ["EN","FR"]:
    b=open(base+lang+"/system/font/binary_win_00.bin","rb").read()
    found=[]
    for i in range(40,len(b)-8,4):
        cp,fl=struct.unpack_from("<II",b,i)
        prev=struct.unpack_from("<I",b,i-4)[0]
        if prev==0 and fl==1 and 0x20<=cp<0x10000: found.append((i,cp))
    # check regular stride
    offs=[o for o,_ in found]
    diffs={}
    for a,b2 in zip(offs,offs[1:]): diffs[b2-a]=diffs.get(b2-a,0)+1
    print(lang,"candidatos:",len(found),"strides:",sorted(diffs.items(),key=lambda x:-x[1])[:5])
    cps=sorted(set(c for _,c in found))
    print(" tem:",''.join(chr(c) for c in cps if c>=0xA0)[:80])
    print(" faltam:",''.join(c for c in need if ord(c) not in cps))
