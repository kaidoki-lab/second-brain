"""14話目「よる」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep13.py [出力フォルダ]  → 01.wav 〜（既定は voice_ep12）
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。蛇：あんこもん けだるげ（116）。アダモ：白上虎太郎 わーい（32）
クレジット：VOICEVOX:ちび式じい、VOICEVOX:ずんだもん、VOICEVOX:あんこもん、VOICEVOX:白上虎太郎、VOICEVOX:九州そら
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep14'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16, 'S': 116}; MULT = 1.5
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES14 = [
    ('01', 'S', '……ごにょごにょ',                 0.90,  0.00, 0.8),   # 耳うち（小さく、こもらせて使う）
    ('02', 'A', '……え？',                         0.95,  0.04, 1.3),
    ('03', 'E', '……え？',                         0.95,  0.05, 1.3),
    ('04', 'E', '……ちょっとだけ、なら',           0.85, -0.02, 0.9),
    ('05', 'S', '……ここから先は、見せられない',   0.90, -0.01, 1.0),
    ('06', 'A', '……つかれた',                     0.80, -0.06, 0.7),
    ('07', 'A', '……ごにょごにょ',                 0.90,  0.00, 0.8),   # アダモがイヴルに耳うち（小さく、こもらせて使う）
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES14:
        p = os.path.join(OUT, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
