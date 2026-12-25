"""28話目「おぼえた」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep13.py [出力フォルダ]  → 01.wav 〜（既定は voice_ep12）
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。蛇：あんこもん けだるげ（116）。アダモ：白上虎太郎 わーい（32）
イヴル：九州そら（16）。セッツ：東北きりたん（108）
クレジット（28話目）：VOICEVOX:東北きりたん、VOICEVOX:白上虎太郎
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep28'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16, 'S': 116, 'K': 70, 'B': 59, 'Z': 108}; MULT = 1.5   # K：カインコ＝満別花丸 元気、B：アベルン＝猫使ビィ おちつき、Z：セッツ＝東北きりたん
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES28 = [
    ('01', 'Z', '……おぼえた',                     0.85,  0.00, 0.8),
    ('02', 'A', '……いまの、なし',                 0.90, -0.02, 1.0),
    ('03', 'Z', '……おぼえた',                     0.85,  0.00, 0.8),
    ('04', 'A', 'わすれて！ わすれて！',          1.10,  0.04, 1.4),
    ('05', 'Z', '……わすれる、って、なに？',       0.85,  0.02, 1.0),
    ('06', 'Z', '……おぼえた',                     0.80,  0.01, 1.0),
    ('07', 'A', 'じゃあ、これも、おぼえて！',     1.00,  0.03, 1.3),   # 2026-12-25 まろさん「アダモが跳ねたの脈絡無さすぎ」→ セッツにいいとこ見せたい
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES28:
        p = os.path.join(OUT, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
