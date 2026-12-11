"""4話目「きんだんのくだもの」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep04.py  → voice_ep04 フォルダに 01.wav 〜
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
    ('01', 'G', '楽園をつくったのである',             1.00, -0.02, 1.3),
    ('03', 'G', 'なにを食べてもよい',                 1.00, -0.02, 1.2),
    ('04', 'G', 'ただし、あの実だけは食べてはならぬ', 0.95, -0.03, 1.1),
    ('05', 'A', 'なんで？',                           1.00,  0.02, 1.3),
    ('06', 'G', '……そういうことになっている',       0.90, -0.03, 0.9),
    ('07', 'E', 'じゃあ、なんで置いたの？',           1.00,  0.00, 1.2),
    ('08', 'G', '……かざりである',                   0.85, -0.03, 0.9),
    ('09', 'A', 'うまそう',                           0.95,  0.02, 1.4),
    ('10', 'G', 'だめである',                         1.05, -0.01, 1.4),
    ('12', 'E', 'ふーん',                             0.85, -0.03, 0.9),
]
if __name__ == '__main__':
    out = 'voice_ep04'; os.makedirs(out, exist_ok=True)
    for no, who, text, sp, pi, it in LINES3:
        p = os.path.join(out, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
