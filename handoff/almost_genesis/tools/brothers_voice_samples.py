import os, sys, io, wave, numpy as np
T='/home/user/second-brain/handoff/almost_genesis/tools'; sys.argv=['x']
exec(open(os.path.join(T,'voicevox_ep01.py'),encoding='utf-8').read().rsplit('\nmain()',1)[0])
K=[('A',73),('B',55),('C',67),('D',70)]; B=[('A',59),('B',74),('C',126),('D',54)]
def rd(b):
    w=wave.open(io.BytesIO(b)); return np.frombuffer(w.readframes(w.getnframes()),np.int16), w.getframerate()
def build(lst, text, out):
    parts=[]; sr=None
    for lab,spk in lst:
        v,sr=rd(say(text, spk, 1.0*1.0, 0.0, 1.1)); parts += [v, np.zeros(int(sr*0.9),np.int16)]
    with wave.open(out,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.concatenate(parts).tobytes())
build(K,'おとうさん、みて！ やさい、できた！', sys.argv_out[0] if False else '/tmp/claude-0/s/943128318999/scratchpad/bros/kainko.wav')
build(B,'……ひつじ、ふわふわで、かわいいね', '/tmp/claude-0/s/943128318999/scratchpad/bros/aberun.wav')
