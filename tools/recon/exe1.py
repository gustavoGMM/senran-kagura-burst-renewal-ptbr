import re,struct
p="/mnt/user-data/uploads/Senran Kagura Burst ReNewal/SKBurstReNewal.exe"
b=open(p,"rb").read()
for off in (0x5f5630,0x62db60,0x6941f9,0x69431a,0x4271a7,0x436287,0x71eea0):
    s=b[max(0,off-120):off+160]
    t=re.findall(rb"[ -~]{4,}",s)
    print(hex(off),[x.decode() for x in t][:8])
print()
langs=re.findall(rb"(?:EN|FR|KO|CH2?|JP|JA|ENG|FRA|KOR|CHN|JPN|Language|language|LANG)[A-Za-z_/\\\.]{0,24}",b)
from collections import Counter
print(Counter(x.decode() for x in langs).most_common(25))
# steam appid / manifests
for f in ["/mnt/user-data/uploads/Senran Kagura Burst ReNewal/GameData/Localize/EN/system/font/fontImage_win_00.lds"]:
    d=open(f,"rb").read(); i=d.find(b"DDS ")
    dxgi=struct.unpack_from("<I",d,i+128)[0]
    print("DXGI_FORMAT",dxgi,"(98=BC7_UNORM, 99=BC7_SRGB, 77=BC3, 71=BC1, 61=R8)")
