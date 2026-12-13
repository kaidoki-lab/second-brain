"""6話目「つんつん」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep06.py [出力フォルダ]  → 01.wav 〜（既定は voice_ep06）
アダモ：白上虎太郎 わーい（32）。イヴル：九州そら ノーマル（16）。蛇：あんこもん けだるげ（116）
クレジット：VOICEVOX:白上虎太郎、VOICEVOX:九州そら、VOICEVOX:あんこもん（ゴッドンは出ない）
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep06'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
SPK = {'A': 32, 'E': 16, 'S': 116}; MULT = 1.5
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）
LINES6 = [
    ('01', 'A', 'なに？',                           1.00,  0.02, 1.3),
    ('02', 'E', 'べつに。',                         0.95, -0.02, 0.9),
    ('03', 'E', 'ひゃっ！',                         1.10,  0.08, 1.6),
    ('04', 'A', 'おもしろい。',                     1.00,  0.02, 1.4),
    ('05', 'E', 'やめろ。',                         1.00, -0.03, 1.0),
    ('06', 'E', 'あはははっ、あははっ',             1.15,  0.05, 1.6),   # 転がって笑う（イヴル）
    ('07', 'A', 'あははは、あははは',               1.10,  0.03, 1.6),   # 転がって笑う（アダモ）
    ('08', 'S', '知恵をあたえたんだけどなぁ……。', 1.00, -0.02, 1.1),
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES6:
        open(os.path.join(OUT, no + '.wav'), 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
