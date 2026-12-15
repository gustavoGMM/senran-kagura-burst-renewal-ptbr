import struct
base="/mnt/user-data/uploads/Senran Kagura Burst ReNewal/GameData/Localize/"
for lang in ["EN","FR"]:
    b=open(base+lang+"/system/font/binary_win_00.bin","rb").read()
    print("==",lang,len(b))
    h=struct.unpack_from("<8I",b,0); print(" hdr u32:",h)
    print(b[32:32+128].hex(" "))
    # try: after 0x18-byte header, 29 'chunk' records? dump u32 after 24
    print(" u32@24..:",[struct.unpack_from("<I",b,24+4*i)[0] for i in range(24)])
    d=open(base+lang+"/system/font/fontImage_win_00.lds","rb").read()
    # container header then DDS
    i=d.find(b"DDS ")
    w,hh=struct.unpack_from("<II",d,i+12)[::-1][::-1]
    h2,w2=struct.unpack_from("<II",d,i+12)
    print(" lds hdr:",struct.unpack_from("<6I",d,0)," DDS at",i,"H x W =",h2,"x",w2,"fourcc",d[i+84:i+88],"mips",struct.unpack_from("<I",d,i+28)[0])
    print(" pf flags/fourcc/rgbbits:",struct.unpack_from("<I",d,i+80)[0],d[i+84:i+88],struct.unpack_from("<I",d,i+88)[0])
