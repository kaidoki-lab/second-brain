# -*- coding: utf-8 -*-
"""ほとんどじぇねしす 1話目「ひかりあれ」のゴッドンのセリフを、VOICEVOX で音声ファイルにする。

使い方（まろさんのパソコンで）:
  1. VOICEVOX を起動しておく（起動しているあいだ、http://127.0.0.1:50021 で読ませられる）
  2. 声えらび:   python voicevox_ep01.py --sample
       → voice_sample フォルダに「わたしは神である」を、全部の声で保存する。聞いて、気に入った番号を選ぶ
  3. 本番:       python voicevox_ep01.py --speaker 番号
       → voice_ep01 フォルダに 01.wav 〜 のセリフを保存する。フォルダごと Claude に送る
  4. 二重声:     python voicevox_ep01.py --duo 42 3
       → 1つめの声の速さに2つめの声を合わせて同時に流し、少し響かせる（ffmpeg が要る）。
         ゴッドンはこれ（ちび式じい42＋ずんだもん3、2026-12-11 まろさん決定）
  5. 速さ:       --mul 1.5 を足すと、全部のセリフをその倍率で速く読ませる（1話目は1.5倍速、2026-12-11 まろさん）
  6. ナレーション: --narr 31 を足すと、NARR のセリフをその声で読ませる（No.7 読み聞かせ、Claudeの仮決め）
     1話目：python voicevox_ep01.py --duo 42 3 --mul 1.5 --narr 31
--speaker は Python だけで動く。--duo は ffmpeg も使う。
"""
import json, os, sys, subprocess, urllib.request, urllib.parse

HOST = 'http://127.0.0.1:50021'
OPEN = urllib.request.build_opener(urllib.request.ProxyHandler({})).open  # 自分のパソコン内なのでプロキシを通さない

# 二重声のエフェクト：2つめを少し小さく、12ms遅らせて重ね、コーラスとエコーで少し響かせる
DUO_FX = ('[0]volume=0.9[x];[1]volume=0.75,adelay=12|12[y];[x][y]amix=inputs=2:normalize=0,'
          'chorus=0.7:0.8:40|55:0.3|0.25:0.3|0.4:2|2.5,aecho=0.85:0.7:90|180:0.28|0.14,volume=0.85,volume=9dB')

# 番号、セリフ、話す速さ、声の高さ（0が普通。マイナスで低く）、抑揚の強さ
LINES = [
    ('02', 'わたしは神である',                 0.95, -0.03, 1.2),
    ('03', '世界をつくるのである。まずは光なのだ', 1.00, -0.02, 1.3),
    ('04', 'ひかりあれ！',                     0.90,  0.00, 1.6),
    ('05', '……ひかり、あれ？',                 0.90,  0.00, 1.2),
    ('06', 'んんん……！',                       0.80, -0.02, 1.5),
    ('07', 'あっ、ちょ、まって',               1.25,  0.03, 1.4),
    ('08', 'ふう……じぇねっちゃうとこだった',   1.00,  0.00, 1.1),
    ('09', '……ちょっと、じぇねってた',         0.95,  0.00, 1.0),
    ('10', 'まぶしいのである。明るさを下げるのだ', 1.00, -0.02, 1.2),
    ('12', 'わたしだよ',                       1.05,  0.02, 0.9),
]

# ナレーション（番号、セリフ、速さ、高さ、抑揚）
NARR = [('01', 'はじめに、なにもなかった', 0.9, -0.02, 0.9)]
MUL = float(sys.argv[sys.argv.index('--mul') + 1]) if '--mul' in sys.argv else 1.0

def post(path, params, body=None):
    url = HOST + path + '?' + urllib.parse.urlencode(params)
    data = json.dumps(body).encode('utf-8') if body is not None else b''
    req = urllib.request.Request(url, data=data, method='POST', headers={'Content-Type': 'application/json'})
    with OPEN(req) as r:
        return r.read()

def query(text, speaker):
    return json.loads(post('/audio_query', {'text': text, 'speaker': speaker}))

def say(text, speaker, speed=1.0, pitch=0.0, inton=1.0, q=None):
    q = q or query(text, speaker)
    q['speedScale'] = speed; q['pitchScale'] = pitch; q['intonationScale'] = inton
    q['outputSamplingRate'] = 48000; q['outputStereo'] = False
    q['prePhonemeLength'] = 0.05; q['postPhonemeLength'] = 0.15
    return post('/synthesis', {'speaker': speaker}, q)

def say_duo(text, a, b, speed, pitch, inton, out):
    qa, qb = query(text, a), query(text, b)
    for pa, pb in zip(qa['accent_phrases'], qb['accent_phrases']):  # 2つめの声の長さを1つめに合わせる
        for ma, mb in zip(pa['moras'], pb['moras']):
            mb['consonant_length'] = ma['consonant_length']; mb['vowel_length'] = ma['vowel_length']
        if pa.get('pause_mora') and pb.get('pause_mora'):
            pb['pause_mora']['vowel_length'] = pa['pause_mora']['vowel_length']
    open(out + '.a.wav', 'wb').write(say(text, a, speed, pitch, inton, qa))
    open(out + '.b.wav', 'wb').write(say(text, b, speed, pitch, inton, qb))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.a.wav', '-i', out + '.b.wav',
                    '-filter_complex', DUO_FX, out], check=True)
    os.remove(out + '.a.wav'); os.remove(out + '.b.wav')

def main():
    try:
        speakers = json.loads(OPEN(HOST + '/speakers').read())
    except Exception:
        print('VOICEVOX につながりません。VOICEVOX を起動してから、もう一度実行してください。'); return
    if '--sample' in sys.argv:
        os.makedirs('voice_sample', exist_ok=True)
        for sp in speakers:
            for st in sp['styles']:
                name = f"{st['id']:03d}_{sp['name']}_{st['name']}"
                name = name.replace('/', '_').replace('／', '_')
                open(os.path.join('voice_sample', name + '.wav'), 'wb').write(say('わたしは神である', st['id'], 0.95, -0.03, 1.2))
                print(name)
        print('voice_sample フォルダを聞いて、気に入った声の番号（ファイル名の先頭の3けた）を選んでください')
        return
    if '--duo' in sys.argv:
        i = sys.argv.index('--duo'); a, b = int(sys.argv[i + 1]), int(sys.argv[i + 2])
        os.makedirs('voice_ep01', exist_ok=True)
        for no, text, speed, pitch, inton in LINES:
            say_duo(text, a, b, speed * MUL, pitch, inton, os.path.join('voice_ep01', no + '.wav')); print(no, text)
        if '--narr' in sys.argv:
            ns = int(sys.argv[sys.argv.index('--narr') + 1])
            for no, text, speed, pitch, inton in NARR:
                open(os.path.join('voice_ep01', no + '.wav'), 'wb').write(say(text, ns, speed * MUL, pitch, inton)); print(no, text)
        nm = {st['id']: sp['name'] for sp in speakers for st in sp['styles']}
        print('動画の説明欄のクレジット: VOICEVOX:' + nm.get(a, '') + '、VOICEVOX:' + nm.get(b, ''))
        return
    if '--speaker' not in sys.argv:
        print(__doc__); return
    spk = int(sys.argv[sys.argv.index('--speaker') + 1])
    os.makedirs('voice_ep01', exist_ok=True)
    for no, text, speed, pitch, inton in LINES:
        open(os.path.join('voice_ep01', no + '.wav'), 'wb').write(say(text, spk, speed, pitch, inton))
        print(no, text)
    who = [f"{sp['name']}（{st['name']}）" for sp in speakers for st in sp['styles'] if st['id'] == spk]
    print('できました。voice_ep01 フォルダを送ってください。使った声:', who[0] if who else spk)
    print('動画の説明欄にクレジットが必要です: VOICEVOX:' + (who[0].split('（')[0] if who else ''))

main()
