"""5話目「そそのかし」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep05.py  → voice_ep05 フォルダに 01.wav 〜
ゴッドン：二重声（ちび式じい42＋ずんだもん3）。アダモ：白上虎太郎 わーい（32）。イヴル：九州そら ノーマル（16）。蛇：あんこもん けだるげ（116、2026-12-12 まろさん「E」）
クレジット：VOICEVOX:ちび式じい、VOICEVOX:ずんだもん、VOICEVOX:白上虎太郎、VOICEVOX:九州そら、VOICEVOX:あんこもん
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16, 'S': 116}; MULT = 1.5
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES3 = [
    ('01', 'S', 'やあ',                             1.10,  0.00, 1.2),
    ('02', 'E', '……だれ？',                       1.00,  0.00, 1.1),
    ('03', 'S', 'ただの、とおりすがりさ',           1.10,  0.00, 1.2),
    ('04', 'S', 'その実、食べないのかい？',         1.10,  0.00, 1.3),
    ('05', 'E', '食べるなって',                     1.00,  0.00, 1.1),
    ('06', 'S', 'どうして？',                       1.10,  0.02, 1.3),
    ('07', 'E', '……そういうことになってるって',   0.95, -0.02, 0.9),
    ('08', 'S', 'ははっ。あいつ、なんにも知らないのさ', 1.10, 0.00, 1.4),
    ('09', 'S', '食べれば、わかるよ',               1.00, -0.02, 1.1),
    ('10', 'A', 'うまそう',                         0.95,  0.02, 1.4),
    ('12', 'E', '……いただきます',                 0.90, -0.03, 1.0),
]
if __name__ == '__main__':
    out = 'voice_ep05'; os.makedirs(out, exist_ok=True)
    for no, who, text, sp, pi, it in LINES3:
        p = os.path.join(out, no + '.wav')
        if who == 'G': say_duo(text, GOD[0], GOD[1], sp * MULT, pi, it, p)
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
