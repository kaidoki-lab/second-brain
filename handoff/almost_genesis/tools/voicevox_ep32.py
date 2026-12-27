"""32話目「さびしさ」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep13.py [出力フォルダ]  → 01.wav 〜（既定は voice_ep12）
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。蛇：あんこもん けだるげ（116）。アダモ：白上虎太郎 わーい（32）
クレジット（32話目）：VOICEVOX:満別花丸、VOICEVOX:あんこもん。大人のカインコも満別花丸 元気（70）（まろさん「そのままでとりあえずいい」）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep32'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16, 'S': 116, 'K': 70, 'B': 59}; MULT = 1.5   # K：カインコ＝満別花丸 元気、B：アベルン＝猫使ビィ おちつき
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES32 = [
    ('01', 'K', '……おはよう',                                     0.80, -0.03, 0.9),
    ('02', 'K', '……ねえ',                                         0.75, -0.04, 0.8),
    ('03', 'S', 'さびしいの？',                                     0.85,  0.00, 1.1),
    ('04', 'S', 'じゃあ、つくれば？　……きみの、すきなかたちで',     0.85, -0.01, 1.2),
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES32:
        p = os.path.join(OUT, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
