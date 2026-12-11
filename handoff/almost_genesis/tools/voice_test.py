# 声の試作（2026-12-11）。A：読み上げそのまま、B：低い声と高い声を重ねて響かせた神さまの声、C：言葉にならない光の声（1文字ごとに和音）。読み上げは pyopenjtalk（pip install pyopenjtalk）
import numpy as np, pyopenjtalk, wave
from scipy.signal import fftconvolve
SR=48000
lines=['わたしは神である','ひかりあれ！','ふう、じぇねっちゃうとこだった','わたしだよ']
def save(n,x):
    x=x/ (np.abs(x).max()+1e-9)*0.8
    with wave.open(n,'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())
def gap(s=0.5): return np.zeros(int(SR*s))
def reverb(x,dec=1.6,mix=0.35):
    n=int(SR*dec); t=np.arange(n)/SR; ir=np.random.default_rng(1).normal(0,1,n)*np.exp(-t*4/dec); ir[0]=0
    y=fftconvolve(x,ir)[:len(x)+n]; y=np.pad(y,(0,len(x)+n-len(y))); y/=np.abs(y).max()+1e-9
    xx=np.concatenate([x/ (np.abs(x).max()+1e-9),np.zeros(n)]); return xx*(1-mix)+y*mix
A=np.concatenate(sum([[pyopenjtalk.tts(l)[0].astype(float),gap()] for l in lines],[]))
save('A_futsu.wav',A)
B=[]
for l in lines:
    lo=pyopenjtalk.tts(l,half_tone=-5,speed=0.9)[0].astype(float)
    hi=pyopenjtalk.tts(l,half_tone=7,speed=0.9)[0].astype(float)
    m=min(len(lo),len(hi)); v=lo[:m]+0.35*hi[:m]
    B+= [reverb(v),gap(0.3)]
save('B_kami.wav',np.concatenate(B))
# C: 言葉にならない光の声（1文字ごとに和音のハミング）
C=[]
rng=np.random.default_rng(5)
for l in lines:
    for ch in l:
        if ch in '、。！？': C.append(np.zeros(int(SR*0.12))); continue
        d=0.09; t=np.arange(int(SR*d))/SR; f=220*2**(rng.integers(-3,5)/12)
        env=np.sin(np.pi*t/d)**2
        s=sum(a*np.sin(2*np.pi*f*k*t) for k,a in ((1,1),(1.5,0.5),(2,0.3),(3,0.1)))*env
        C.append(s)
    C.append(gap(0.5))
save('C_hikari.wav',reverb(np.concatenate(C),1.2,0.4))
print('ok')
