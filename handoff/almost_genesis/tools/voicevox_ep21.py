"""21話目「ヘビの理由」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep13.py [出力フォルダ]  → 01.wav 〜（既定は voice_ep12）
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。蛇：あんこもん けだるげ（116）。アダモ：白上虎太郎 わーい（32）
クレジット：VOICEVOX:満別花丸、VOICEVOX:猫使ビィ、VOICEVOX:ちび式じい、VOICEVOX:ずんだもん、VOICEVOX:あんこもん、VOICEVOX:白上虎太郎、VOICEVOX:九州そら
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep21'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16, 'S': 116, 'K': 70, 'B': 59}; MULT = 1.5   # K：カインコ＝満別花丸 元気、B：アベルン＝猫使ビィ おちつき
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES21 = [
    ('01', 'A', '……あ、ひも',                         0.90,  0.00, 1.0),
    ('02', 'S', '……ひもじゃないってば',               0.95,  0.00, 1.1),
    ('03', 'A', 'なんで、ゴッドンをこまらせるの？',     0.90,  0.00, 1.1),
    ('04', 'S', '……先にいたのは、ぼくなのにさ',       0.85, -0.02, 1.0),
    ('05', 'G', 'みな、アダモにおじぎするのである',     0.95,  0.02, 1.3),
    ('06', 'S', 'やだね',                             1.00,  0.01, 1.2),
    ('07', 'G', 'でていくのである',                   0.95, -0.03, 1.6),
    ('08', 'S', '……それだけ',                         0.85, -0.02, 0.9),
    ('09', 'A', '……ぼく、おじぎしようか？',           0.90,  0.00, 1.1),
    ('10', 'S', '……いらないよ',                       0.90,  0.00, 1.0),
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES21:
        p = os.path.join(OUT, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
