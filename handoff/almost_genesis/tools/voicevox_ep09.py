"""9話目「ばつ」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep09.py [出力フォルダ]  → 01.wav 〜（既定は voice_ep09）
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。蛇：あんこもん けだるげ（116）。アダモ：白上虎太郎 わーい（32）
クレジット：VOICEVOX:ちび式じい、VOICEVOX:ずんだもん、VOICEVOX:あんこもん、VOICEVOX:白上虎太郎（イヴルはセリフなし）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep09'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16, 'S': 116}; MULT = 1.5
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES9 = [
    ('01', 'G', 'へび。出てくるのである',                           1.00, -0.03, 1.3),   # 怒り
    ('02', 'S', 'やあ。よんだかい？',                               1.10,  0.00, 1.3),
    ('03', 'G', 'おまえ、だれがつくったのである？',                 0.95, -0.02, 1.1),
    ('04', 'S', 'さあね',                                           1.00, -0.02, 1.2),
    ('05', 'G', 'ばつである。おまえは一生、はらばいで歩くのである', 1.00, -0.03, 1.5),
    ('06', 'S', 'もともと、足ないけど',                             1.00,  0.00, 1.1),
    ('07', 'G', '……では、ちりを食べるのである',                   0.95, -0.02, 1.0),
    ('08', 'A', 'ちり、うまい？',                                   1.00,  0.02, 1.4),
    ('09', 'G', 'アダモ！ おまえは汗を流して、土をたがやすのである', 1.00, -0.01, 1.5),
    ('10', 'A', 'あせ、でない',                                     0.95,  0.00, 1.1),
    ('11', 'G', '……ばつは、あとで考えるのである',                 0.90, -0.03, 0.9),
    ('12', 'S', 'ね。なんにも知らないのさ',                         1.05, -0.01, 1.3),
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES9:
        p = os.path.join(OUT, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
