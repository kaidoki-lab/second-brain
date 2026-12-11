"""3話目「ふたりめ」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep03.py  → voice_ep03 フォルダに 01.wav 〜
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。アダモ：白上虎太郎 わーい（32）。イヴル：九州そら ノーマル（16）
クレジット：VOICEVOX:ちび式じい、VOICEVOX:ずんだもん、VOICEVOX:白上虎太郎、VOICEVOX:九州そら
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16}; MULT = 1.5
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES3 = [
    ('01', 'G', 'ひとりでは、さびしかろう',   1.00, -0.02, 1.2),
    ('02', 'A', 'べつに',                     1.00,  0.00, 1.0),
    ('03', 'G', '二号機をつくるのである',     1.00, -0.02, 1.3),
    ('04', 'G', '材料は……',                 0.90, -0.02, 1.1),
    ('05', 'A', 'あっ',                       1.00,  0.02, 1.5),
    ('07', 'E', '……あんた、だれ？',         1.00,  0.00, 1.1),
    ('08', 'G', '神である',                   1.00, -0.02, 1.3),
    ('09', 'E', 'ふーん',                     0.90, -0.02, 0.9),
    ('10', 'A', 'それ、かえして',             0.95,  0.00, 1.3),
    ('11', 'E', 'やだ',                       1.00,  0.00, 1.2),
    ('12', 'G', '……なかよくするのである',   0.95, -0.02, 1.0),
]
if __name__ == '__main__':
    out = 'voice_ep03'; os.makedirs(out, exist_ok=True)
    for no, who, text, sp, pi, it in LINES3:
        p = os.path.join(out, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
