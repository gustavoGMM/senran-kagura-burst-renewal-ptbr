import time, ctranslate2
from transformers import AutoTokenizer
tk = AutoTokenizer.from_pretrained("Helsinki-NLP/opus-mt-tc-big-en-pt")
tr = ctranslate2.Translator("ct2_enpt", device="cpu", inter_threads=1, intra_threads=2, compute_type="int8")
fr = ["Asuka, are you okay? You look pale.", "Let's get stronger together and protect the school!", "Press the attack button to launch a combo.", "Shinobi must hide in the shadows.", "I'm going to use my Shinobi Transformation!", "Hibari, don't push yourself too hard.", "You got %s!", "Welcome back, Katsuragi."]
toks = [tk.convert_ids_to_tokens(tk.encode(">>pob<< "+s)) for s in fr]
print(toks[0])
t=time.time()
res = tr.translate_batch(toks, beam_size=4, max_decoding_length=256)
dt=time.time()-t
for s,r in zip(fr,res): print(s,"->",tk.decode(tk.convert_tokens_to_ids(r.hypotheses[0]), skip_special_tokens=True))
print("%.1fs para %d frases"%(dt,len(fr)))
