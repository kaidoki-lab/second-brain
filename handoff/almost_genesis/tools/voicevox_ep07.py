"""7話目「はずかしい」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep07.py [出力フォルダ]  → 01.wav 〜（既定は voice_ep07）
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。アダモ：白上虎太郎 わーい（32）。イヴル：九州そら ノーマル（16）
クレジット：VOICEVOX:ちび式じい、VOICEVOX:ずんだもん、VOICEVOX:白上虎太郎、VOICEVOX:九州そら（蛇は出ない）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep07'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16}; MULT = 1.5
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES7 = [
    ('01', 'E', 'はい',                                     1.00,  0.00, 1.1),
    ('02', 'E', '……わたしたち、なにも着てない',           0.90, -0.02, 1.0),
    ('03', 'A', 'はずかしい',                               0.95,  0.02, 1.3),
    ('04', 'G', 'アダモ、どこである？',                     1.00, -0.02, 1.3),
    ('05', 'A', 'はだかだから、かくれてる',                 1.00,  0.02, 1.2),
    ('06', 'G', '……あの実を、食べたであるな？',           0.90, -0.04, 1.1),
    ('07', 'A', 'イヴルが',                                 1.05,  0.02, 1.3),
    ('08', 'E', 'へびが',                                   1.05,  0.00, 1.2),
    ('09', 'G', 'へび？ そんなの、つくってないのである……やば', 1.05, 0.00, 1.4),
    ('10', 'E', '……あっちのほうが、はずかしい',           0.90, -0.02, 1.0),
    ('11', 'G', 'み、みるなである！',                       1.15,  0.03, 1.6),
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES7:
        p = os.path.join(OUT, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
