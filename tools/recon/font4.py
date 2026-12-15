import struct
base="/mnt/user-data/uploads/Senran Kagura Burst ReNewal/GameData/Localize/"
for lang in ["EN","FR"]:
    b=open(base+lang+"/system/font/binary_win_00.bin","rb").read()
    o=48+56*95
    print(lang,"offset",o,"bytes ao redor:")
    for k in range(-1,4):
        r=b[o+56*k:o+56*k+56]
        print(" ",k,[hex(x) for x in struct.unpack("<14I",r)][:3], struct.unpack("<14I",r)[1])
    # procurar tabelas de índice no final do arquivo
    print(" cauda u32:",[struct.unpack_from("<I",b,len(b)-4*i)[0] for i in range(8,0,-1)])
    # contar valores 0xe9 (é) como u32 em qualquer lugar
    pos=[i for i in range(0,len(b)-4,4) if struct.unpack_from("<I",b,i)[0] in (0xe9,0xe3,0xf5)]
    print(" posicoes de e9/e3/f5 (u32 alinhado):",[(hex(struct.unpack_from('<I',b,i)[0]),i) for i in pos][:10])
