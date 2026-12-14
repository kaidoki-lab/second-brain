"""8話目「ふく」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep08.py [出力フォルダ]  → 01.wav 〜（既定は voice_ep08）
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。アダモ：白上虎太郎 わーい（32）。イヴル：九州そら ノーマル（16）
クレジット：VOICEVOX:ちび式じい、VOICEVOX:ずんだもん、VOICEVOX:白上虎太郎、VOICEVOX:九州そら（蛇は出ない）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep08'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16}; MULT = 1.5
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES8 = [
    ('01', 'G', '……ふむ。服がいるのである',                 0.95, -0.02, 1.1),
    ('02', 'E', 'ふく？',                                     1.00,  0.02, 1.3),
    ('03', 'G', '着るものである。ちょっと、じぇねるのである', 1.00,  0.02, 1.4),
    ('04', 'G', 'ジェネっ！！',                               1.05,  0.04, 1.6),
    ('05', 'A', '……くらい',                                 0.90,  0.00, 1.0),
    ('06', 'G', '……ちがったのである',                       0.95, -0.03, 1.0),
    ('07', 'G', 'ジェネっ！！',                               1.05,  0.05, 1.7),
    ('08', 'E', 'ちいさい',                                   1.00,  0.00, 1.1),
    ('09', 'G', 'ジェネっ！！',                               1.00,  0.08, 1.9),   # 3回目がいちばん大きく、高く
    ('10', 'A', '……あったかい',                             0.95,  0.02, 1.2),
    ('11', 'G', '神の服である。ありがたく着るのである',       1.00,  0.02, 1.3),
    ('12', 'E', '……で、あんたは？',                         0.95, -0.02, 1.1),
    ('13', 'G', 'か、神は、はずかしくないのである',           1.10,  0.03, 1.5),
    ('14', 'E', 'さっき、みるなって言った',                   0.95, -0.02, 1.0),
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES8:
        p = os.path.join(OUT, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
