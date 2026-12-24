"""27話目「セッツ」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep13.py [出力フォルダ]  → 01.wav 〜（既定は voice_ep12）
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。蛇：あんこもん けだるげ（116）。アダモ：白上虎太郎 わーい（32）
イヴル：九州そら（16）。セッツ：東北きりたん（108）
クレジット（27話目）：VOICEVOX:白上虎太郎、VOICEVOX:九州そら、VOICEVOX:東北きりたん、VOICEVOX:ちび式じい、VOICEVOX:ずんだもん
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep27'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16, 'S': 116, 'K': 70, 'B': 59, 'Z': 108}; MULT = 1.5   # K：カインコ＝満別花丸 元気、B：アベルン＝猫使ビィ おちつき、Z：セッツ＝東北きりたん
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES27 = [
    ('01', 'E', '……また、むずむずする',           0.90,  0.02, 1.0),
    ('02', 'A', '……ひとり？',                     0.85, -0.02, 1.0),
    ('03', 'Z', '……おぼえた',                     0.85,  0.00, 0.8),
    ('04', 'G', 'アベルンの、かわりであるな',     0.95,  0.00, 1.2),
    ('05', 'E', '……かわりじゃない',               0.85, -0.03, 1.1),
    ('06', 'E', '……セッツ',                       0.80,  0.00, 1.0),
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES27:
        p = os.path.join(OUT, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
