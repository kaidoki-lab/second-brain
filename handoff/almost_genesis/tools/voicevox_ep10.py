"""10話目「なまえ」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep10.py [出力フォルダ]  → 01.wav 〜（既定は voice_ep10）
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。蛇：あんこもん けだるげ（116）。アダモ：白上虎太郎 わーい（32）
クレジット：VOICEVOX:ちび式じい、VOICEVOX:ずんだもん、VOICEVOX:あんこもん、VOICEVOX:白上虎太郎、VOICEVOX:九州そら
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep10'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16, 'S': 116}; MULT = 1.5
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES10 = [
    ('01', 'A', 'これは、うまい',                   1.00,  0.02, 1.3),
    ('02', 'A', 'これは、かたい',                   1.00,  0.00, 1.2),
    ('03', 'S', 'ぼくは？',                         1.10,  0.02, 1.3),
    ('04', 'A', 'ひも',                             1.00,  0.00, 1.1),
    ('05', 'S', '……ひも',                         0.90, -0.03, 0.8),
    ('06', 'E', 'なにしてるの',                     1.00, -0.01, 1.0),
    ('07', 'A', 'なまえ、つけてる',                 1.00,  0.02, 1.2),
    ('08', 'G', '神は？ 神はなんであるか？',         1.05,  0.03, 1.5),
    ('09', 'A', 'まぶしい',                         0.95,  0.00, 1.1),
    ('10', 'G', '……明るさを、下げるのである',     0.90, -0.04, 0.9),
    ('11', 'E', '……じゃあ、わたしは？',           0.95, -0.02, 1.1),
    ('12', 'A', '……やわらかい',                   0.90,  0.00, 1.0),   # 2026-12-16 まろさん「イブル、じゃなくてやわらかいにしてもいい？」
    ('13', 'E', '……イヴル！',                     1.00,  0.04, 1.4),   # イヴルが照れて自分の名前を言う（まろさん「アダモがイブルといわない」「やわらかいといわれた後にイブルが照れて自分の名前を言う感じ」）
    ('14', 'S', 'ぼくは、ひもなのにね',             1.00, -0.02, 1.1),
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES10:
        p = os.path.join(OUT, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
