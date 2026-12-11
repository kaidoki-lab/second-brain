"""2話目「つちから」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep02.py  → voice_ep02 フォルダに 01.wav 〜
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。アダモ：白上虎太郎 わーい（32、2026-12-11 まろさん決定）
クレジット：VOICEVOX:ちび式じい、VOICEVOX:ずんだもん、VOICEVOX:白上虎太郎
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); ADAMO = 32; MULT = 1.5
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES2 = [
    ('01', 'G', '世界づくりのつづきである',             1.00, -0.02, 1.2),
    ('02', 'G', '空、あれ',                             1.00,  0.00, 1.4),
    ('03', 'G', '陸、あれ',                             1.05,  0.00, 1.4),
    ('04', 'G', '草、あれ',                             1.10,  0.00, 1.4),
    ('05', 'G', '……つかれたのである',                 0.90, -0.03, 0.9),
    ('06', 'G', '手伝いをつくるのだ',                   1.00, -0.02, 1.3),
    ('08', 'A', '……だれ？',                           1.00,  0.00, 1.2),
    ('09', 'G', '神である。おまえは世界のつづきをつくるのだ', 1.00, -0.02, 1.3),
    ('10', 'A', 'はらへった',                           1.00,  0.00, 1.3),
    ('11', 'A', 'うまい！',                             1.00,  0.02, 1.6),
    ('12', 'G', 'それは、さっきつくった草である',       1.00,  0.00, 1.1),
    ('13', 'G', '……仕様である',                       0.90, -0.02, 0.9),
]
if __name__ == '__main__':
    out = 'voice_ep02'; os.makedirs(out, exist_ok=True)
    for no, who, text, sp, pi, it in LINES2:
        p = os.path.join(out, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, ADAMO, sp * MULT, pi, it))
        print(no, who, text)
