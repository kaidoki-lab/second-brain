"""11話目「アクセスきんし」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep10.py [出力フォルダ]  → 01.wav 〜（既定は voice_ep11）
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。蛇：あんこもん けだるげ（116）。アダモ：白上虎太郎 わーい（32）
クレジット：VOICEVOX:ちび式じい、VOICEVOX:ずんだもん、VOICEVOX:あんこもん、VOICEVOX:白上虎太郎、VOICEVOX:九州そら
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep11'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16, 'S': 116}; MULT = 1.5
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES11 = [
    ('01', 'G', 'ばつを、考えたのである',                               0.95, -0.02, 1.2),
    ('02', 'E', '……やっと？',                                         0.95, -0.02, 0.9),
    ('03', 'G', 'あっちの木の実まで食べられたら、神はこまるのである',   1.05,  0.00, 1.3),
    ('04', 'A', 'あれも、うまい？',                                     1.00,  0.03, 1.4),
    ('05', 'G', 'おまえたちは、楽園アクセス禁止である！ ジェネっ！！',  1.05,  0.04, 1.6),
    ('06', 'A', '……あ',                                               0.95,  0.00, 1.0),
    ('07', 'E', 'ちょっと',                                             1.05,  0.03, 1.3),
    ('08', 'A', 'ちり、しかない',                                       0.95,  0.00, 1.1),   # まろさん「ちりしかないにしようか」「それだけだとわからない」
    ('09', 'E', '……食べないで',                                       0.95, -0.02, 1.0),
    ('10', 'S', 'ぼくは、出入り自由なんだけどね',                       1.00, -0.02, 1.1),
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES11:
        p = os.path.join(OUT, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
