import sys,struct,os
base="/mnt/user-data/uploads/Senran Kagura Burst ReNewal/"
files=["GameData/Localize/EN/Binary/Text/EN.cat","GameData/Localize/EN/Binary/Text/Sub.cat","GameData/Localize/EN/Binary/Adv/AdvText.cat","GameData/Localize/FR/Binary/Text/FR.cat","GameData/Binary/Text/JP.cat","GameData/Localize/EN/system/font/binary_win_00.bin","GameData/Localize/FR/system/font/binary_win_00.bin","GameData/Localize/EN/system/font/fontImage_win_00.lds","GameData/Fnames/filename.bin"]
for f in files:
    b=open(base+f,"rb").read(96)
    print("==",f,os.path.getsize(base+f))
    print(" hex:",b[:48].hex(" "))
    print(" asc:",''.join(chr(c) if 32<=c<127 else '.' for c in b[:48]))
    print(" u32:",[struct.unpack_from("<I",b,i)[0] for i in range(0,32,4)])
