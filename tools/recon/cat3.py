import struct
base="/mnt/user-data/uploads/Senran Kagura Burst ReNewal/GameData/"
def parse(path):
    b=open(path,"rb").read()
    hv=struct.unpack_from("<8I",b,0)
    dataoff=hv[3]; tot=hv[4]; cnt=hv[6]
    t=dataoff
    z0,count,z1,tb=struct.unpack_from("<4I",b,t)
    offs=struct.unpack_from("<%dI"%count,b,t+0x14)
    # tentar sizes logo após
    return b,hv,count,offs,t
for f in ["Localize/EN/Binary/Text/EN.cat","Localize/EN/Binary/Text/Sub.cat","Localize/EN/Binary/Adv/AdvText.cat","Binary/Text/JP.cat"]:
    b=open(base+f,"rb").read()
    hv=struct.unpack_from("<8I",b,0)
    print("==",f,"hdr",hv)
    t=hv[3]
    print(" tabela@",hex(t),"u32:",[hex(x) for x in struct.unpack_from("<24I",b,t)])
