# -*- coding: utf-8 -*-
"""ほとんどじぇねしす 1話目「ひかりあれ」のゴッドンのセリフを、VOICEVOX で音声ファイルにする。

使い方（まろさんのパソコンで）:
  1. VOICEVOX を起動しておく（起動しているあいだ、http://127.0.0.1:50021 で読ませられる）
  2. 声えらび:   python voicevox_ep01.py --sample
       → voice_sample フォルダに「わたしは神である」を、全部の声で保存する。聞いて、気に入った番号を選ぶ
  3. 本番:       python voicevox_ep01.py --speaker 番号
       → voice_ep01 フォルダに 01.wav 〜 のセリフを保存する。フォルダごと Claude に送る
追加のインストールはいらない（Python だけで動く）。
"""
import json, os, sys, urllib.request, urllib.parse

HOST = 'http://127.0.0.1:50021'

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

def post(path, params, body=None):
    url = HOST + path + '?' + urllib.parse.urlencode(params)
    data = json.dumps(body).encode('utf-8') if body is not None else b''
    req = urllib.request.Request(url, data=data, method='POST', headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req) as r:
        return r.read()

def say(text, speaker, speed=1.0, pitch=0.0, inton=1.0):
    q = json.loads(post('/audio_query', {'text': text, 'speaker': speaker}))
    q['speedScale'] = speed; q['pitchScale'] = pitch; q['intonationScale'] = inton
    q['outputSamplingRate'] = 48000; q['outputStereo'] = False
    q['prePhonemeLength'] = 0.05; q['postPhonemeLength'] = 0.15
    return post('/synthesis', {'speaker': speaker}, q)

def main():
    try:
        speakers = json.loads(urllib.request.urlopen(HOST + '/speakers').read())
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
