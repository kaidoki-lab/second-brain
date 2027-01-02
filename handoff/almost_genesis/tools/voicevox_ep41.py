"""41話目「かけら」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep13.py [出力フォルダ]  → 01.wav 〜（既定は voice_ep12）
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。蛇：あんこもん けだるげ（116）。アダモ：白上虎太郎 わーい（32）
クレジット（41話目）：VOICEVOX:ちび式じい、VOICEVOX:ずんだもん、VOICEVOX:東北きりたん、VOICEVOX:里石ユカ、VOICEVOX:白上虎太郎
エノ：里石ユカ つぼみ（126、2027-01-02 まろさん「A」）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep41'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16, 'Z': 108, 'S': 116, 'K': 70, 'B': 59, 'N': 126}; MULT = 1.5   # K：カインコ＝満別花丸 元気、B：アベルン＝猫使ビィ おちつき
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES40 = [
    ('01', 'G', 'ひとりでは、さびしかろう',             0.85,  0.00, 1.2),
    ('02', 'Z', '……さびしい？',                         0.74, -0.08, 1.1),     # 大人のセッツ
    ('03', 'G', 'こどもをつくるのである。材料は……',   0.95,  0.03, 1.4),
    ('04', 'N', '……だれ？',                             0.80,  0.02, 1.2),     # エノ
    ('05', 'Z', '……おぼえた',                           0.74, -0.08, 1.0),
    ('06', 'A', '……かえしてって、いわないの？',         0.85,  0.00, 1.1),
    ('07', 'G', '……そだてるのである',                   0.80, -0.02, 1.0),
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES40:
        p = os.path.join(OUT, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
