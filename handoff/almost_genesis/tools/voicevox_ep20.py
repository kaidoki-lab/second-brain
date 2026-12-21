"""20話目「にせの光」のセリフを VOICEVOX で音声にする（1.5倍速）。
使い方: python voicevox_ep20.py [出力フォルダ]  → 01.wav 〜
光る文字（にせもの）：蛇の声 あんこもん けだるげ（116）を、ゆらゆらゆらした声に（ゴッドンのふり）。イヴル（16）、アダモ（32）
クレジット：VOICEVOX:満別花丸、VOICEVOX:猫使ビィ、VOICEVOX:ちび式じい、VOICEVOX:ずんだもん、VOICEVOX:あんこもん、VOICEVOX:白上虎太郎、VOICEVOX:九州そら
"""
import os, sys, io, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voice_ep20'
sys.argv = [sys.argv[0]]
exec(open(os.path.join(HERE, 'voicevox_ep01.py'), encoding='utf-8').read().rsplit('\nmain()', 1)[0])
GOD = (42, 3); SPK = {'A': 32, 'E': 16, 'S': 116, 'K': 70, 'B': 59}; MULT = 1.5
# 番号、だれ、セリフ、速さ、高さ、抑揚（速さは 1.5倍する前の値）。N＝にせの光（蛇の声をゆらす）
LINES20 = [
    ('01', 'E', '……らくえん、いまごろどうなってるのかな', 0.90, 0.00, 1.0),
    ('02', 'N', 'イヴルよ……らくえんに、もどしてやるのである', 0.85, -0.04, 1.3),
    ('03', 'E', 'ほんとう！？',                     1.05, 0.06, 1.5),
    ('04', 'N', 'ついてくるのである',               0.85, -0.04, 1.3),
    ('05', 'A', '……これ、ゴッドン？',               0.90, 0.00, 1.1),
    ('06', 'N', '……さあね',                         0.80, -0.02, 1.0),
    ('07', 'E', '……いまの、だれ？',                 0.90, 0.00, 1.1),
]
def wobble(data):
    """ゆらゆら：ゆっくり高さがゆれる（くり返し遅らせる）＋うすいエコー"""
    w = wave.open(io.BytesIO(data)); sr = w.getframerate(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
    if ch == 2: x = x.reshape(-1, 2).mean(1)
    n = np.arange(len(x)); d = 0.004 * sr * (1 + np.sin(2 * np.pi * 5.5 * n / sr))      # 5.5Hz のビブラート
    y = np.interp(n - d, n, x)
    e = int(sr * 0.09); y[e:] += 0.35 * y[:-e]
    y = y / max(np.abs(y).max(), 1) * 30000
    b = io.BytesIO(); o = wave.open(b, 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(y.astype(np.int16).tobytes()); o.close()
    return b.getvalue()
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for no, who, text, sp, pi, it in LINES20:
        p = os.path.join(OUT, no + '.wav')
        if who == 'N': open(p, 'wb').write(wobble(say(text, SPK['S'], sp * MULT, pi, it)))
        else: open(p, 'wb').write(say(text, SPK[who], sp * MULT, pi, it))
        print(no, who, text)
