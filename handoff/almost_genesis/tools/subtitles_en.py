"""英語字幕（.srt）を作る。YouTube に字幕ファイルとして上げる（見る人がオン／オフできる。動画には焼きこまない）
2026-12-14 まろさん「聖書は外国の方がつよいだろうから字幕？」→ 字幕ファイルに決定
使い方: python subtitles_en.py  （almost_genesis フォルダで）→ episodes/subtitles_en/ep0X_en.srt と 英訳一覧.md
時刻：各話の動画スクリプトの VO（台本の秒）÷ 速さ（1.5）＝ 動画の秒。長さは声ファイルの長さ（声は速めていない。1話は x1.5 の声）
"""
import os, re, wave, ast
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SPEED = 1.5
VOICE = {1: 'ep01_voice_x1.5'}
# 英訳（番号: (日本語, 英語)）。じぇねる＝genesis を動詞にした言葉あそび。「ジェネっ！！」は呪文のように "GENE!!"
EN = {
 1: {'01': ('はじめに、なにもなかった', 'In the beginning, there was nothing.'),
     '02': ('わたしは神である', 'I am God.'),
     '03': ('世界をつくるのである。まずは光なのだ', 'I shall make a world. Light comes first.'),
     '04': ('ひかりあれ！', 'Let there be light!'),
     '05': ('……ひかり、あれ？', '...Light... huh?'),
     '06': ('んんん……！', 'Nnnngh...!'),
     '07': ('あっ、ちょ、まって', 'Ah— wait, hold on—'),
     '08': ('ふう……じぇねっちゃうとこだった', 'Phew... I almost genesised myself.'),
     '09': ('……ちょっと、じぇねってた', '...I genesised a little.'),
     '10': ('まぶしいのである。明るさを下げるのだ', 'Too bright. Turning it down.'),
     '12': ('わたしだよ', "It's me."),},
 2: {'01': ('世界づくりのつづきである', 'Back to making the world.'),
     '02': ('空、あれ', 'Let there be sky.'),
     '03': ('陸、あれ', 'Let there be land.'),
     '04': ('草、あれ', 'Let there be grass.'),
     '05': ('……つかれたのである', "...I'm tired."),
     '06': ('手伝いをつくるのだ', "I'll make a helper."),
     '08': ('……だれ？', '...Who?'),
     '09': ('神である。おまえは世界のつづきをつくるのだ', 'I am God. You will finish the world for me.'),
     '10': ('はらへった', "I'm hungry."),
     '11': ('うまい！', 'Yummy!'),
     '12': ('それは、さっきつくった草である', 'That is the grass I just made.'),
     '13': ('……仕様である', "...It's a feature."),},
 3: {'01': ('ひとりでは、さびしかろう', 'You must be lonely all by yourself.'),
     '02': ('べつに', 'Not really.'),
     '03': ('二号機をつくるのである', "I'll build Unit Two."),
     '04': ('材料は……', 'For materials...'),
     '05': ('あっ', 'Ah!'),
     '07': ('……あんた、だれ？', '...Who are you?'),
     '08': ('神である', 'I am God.'),
     '09': ('ふーん', 'Hmm.'),
     '10': ('それ、かえして', 'Give that back.'),
     '11': ('やだ', 'No.'),
     '12': ('……なかよくするのである', '...Play nice, you two.'),},
 4: {'01': ('楽園をつくったのである', 'I have made a paradise.'),
     '03': ('なにを食べてもよい', 'You may eat anything.'),
     '04': ('ただし、あの実だけは食べてはならぬ', 'But you must never eat that fruit.'),
     '05': ('なんで？', 'Why?'),
     '06': ('……そういうことになっている', "...That's just how it is."),
     '07': ('じゃあ、なんで置いたの？', 'Then why put it there?'),
     '08': ('……かざりである', "...It's decoration."),
     '09': ('うまそう', 'Looks tasty.'),
     '10': ('だめである', 'No.'),
     '12': ('ふーん', 'Hmm.'),},
 5: {'01': ('やあ', 'Hey there.'),
     '02': ('……だれ？', '...Who?'),
     '03': ('ただの、とおりすがりさ', 'Just passing through.'),
     '04': ('その実、食べないのかい？', "Aren't you going to eat that fruit?"),
     '05': ('食べるなって', "We were told not to."),
     '06': ('どうして？', 'Why not?'),
     '07': ('……そういうことになってるって', '...He said "that\'s just how it is."'),
     '08': ('ははっ。あいつ、なんにも知らないのさ', "Ha! He doesn't know a thing."),
     '09': ('食べれば、わかるよ', "Eat it, and you'll understand."),
     '10': ('うまそう', 'Looks tasty.'),
     '12': ('……いただきます', "...Here goes."),},
 6: {'01': ('なに？', 'What?'),
     '02': ('べつに。', 'Nothing.'),
     '03': ('ひゃっ！', 'Eek!'),
     '04': ('おもしろい。', 'Fun.'),
     '05': ('やめろ。', 'Stop it.'),
     '06': ('あはははっ、あははっ', 'Ahahaha! Ahaha!'),
     '07': ('あははは、あははは', 'Ahahaha, ahahaha!'),
     '08': ('知恵をあたえたんだけどなぁ……。', 'I gave them wisdom, though...'),},
 7: {'01': ('はい', 'Here.'),
     '02': ('……わたしたち、なにも着てない', "...We're not wearing anything."),
     '03': ('はずかしい', 'Embarrassing.'),
     '04': ('アダモ、どこである？', 'Adamo, where are you?'),
     '05': ('はだかだから、かくれてる', "I'm naked, so I'm hiding."),
     '06': ('……あの実を、食べたであるな？', '...You ate that fruit, didn\'t you?'),
     '07': ('イヴルが', 'Evru did it.'),
     '08': ('へびが', 'The snake did it.'),
     '09': ('へび？ そんなの、つくってないのである……やば', "A snake? I never made a snake... uh-oh."),
     '10': ('……あっちのほうが、はずかしい', "...He's the embarrassing one."),
     '11': ('み、みるなである！', "D-don't look at me!"),},
 8: {'01': ('……ふむ。服がいるのである', '...Hm. You need clothes.'),
     '02': ('ふく？', 'Clothes?'),
     '03': ('着るものである。ちょっと、じぇねるのである', "Things you wear. Let me genesis some up."),
     '04': ('ジェネっ！！', 'GENE!!'),
     '05': ('……くらい', "...It's dark."),
     '06': ('……ちがったのである', '...Not quite.'),
     '07': ('ジェネっ！！', 'GENE!!'),
     '08': ('ちいさい', 'Too small.'),
     '09': ('ジェネっ！！', 'GENE!!!'),
     '10': ('……あったかい', "...It's warm."),
     '11': ('神の服である。ありがたく着るのである', 'Divine clothing. Wear it gratefully.'),
     '12': ('……で、あんたは？', '...And what about you?'),
     '13': ('か、神は、はずかしくないのである', "G-God is not embarrassed."),
     '14': ('さっき、みるなって言った', 'You just told us not to look.'),},
 9: {'01': ('へび。出てくるのである', 'Snake. Come out here.'),
     '02': ('やあ。よんだかい？', 'Hey. You called?'),
     '03': ('おまえ、だれがつくったのである？', 'Who made you, anyway?'),
     '04': ('さあね', 'Who knows.'),
     '05': ('ばつである。おまえは一生、はらばいで歩くのである', 'Your punishment: you shall crawl on your belly all your life.'),
     '06': ('もともと、足ないけど', "I never had legs."),
     '07': ('……では、ちりを食べるのである', '...Then you shall eat dust.'),
     '08': ('ちり、うまい？', 'Is dust tasty?'),
     '09': ('アダモ！ おまえは汗を流して、土をたがやすのである', 'Adamo! You shall till the soil by the sweat of your brow.'),
     '10': ('あせ、でない', "I don't sweat."),
     '11': ('……ばつは、あとで考えるのである', "...I'll think of punishments later."),
     '12': ('ね。なんにも知らないのさ', "See? He doesn't know a thing."),},
 10: {'01': ('これは、うまい', 'This one is "Tasty."'),
     '02': ('これは、かたい', 'This one is "Hard."'),
     '03': ('ぼくは？', 'And me?'),
     '04': ('ひも', '"String."'),
     '05': ('……ひも', '..."String."'),
     '06': ('なにしてるの', 'What are you doing?'),
     '07': ('なまえ、つけてる', 'Giving names.'),
     '08': ('神は？ 神はなんであるか？', 'And God? What is God?'),
     '09': ('まぶしい', '"Too Bright."'),
     '10': ('……明るさを、下げるのである', '...I shall turn down my brightness.'),
     '11': ('……じゃあ、わたしは？', '...Then what about me?'),
     '12': ('……やわらかい', '..."Soft."'),
     '13': ('……イヴル！', '...It\'s Evru!'),
     '14': ('ぼくは、ひもなのにね', 'And I\'m just "String."'),},
 11: {'01': ('ばつを、考えたのである', 'I have thought of your punishment.'),
     '02': ('……やっと？', '...Finally?'),
     '03': ('あっちの木の実まで食べられたら、神はこまるのである', 'If you eat the fruit of that tree too, God will be in trouble.'),
     '04': ('あれも、うまい？', 'Is that one "Tasty" too?'),
     '05': ('おまえたちは、楽園アクセス禁止である！ ジェネっ！！', 'You are banned from accessing Paradise! GENE!!'),
     '06': ('……あ', '...Oh.'),
     '07': ('ちょっと', 'Hey!'),
     '08': ('ちり、しかない', 'Nothing but dust.'),
     '09': ('……食べないで', "...Don't eat it."),
     '10': ('ぼくは、出入り自由なんだけどね', 'I can come and go as I please, though.'),},
 12: {'01': ('……なに？', '...What?'),
     '02': ('イヴルは、どうなってるの？', 'Evru, how are you made?'),
     '03': ('……いいにおい', '...You smell nice.'),
     '04': ('く、くすぐったい', 'Th-that tickles!'),
     '05': ('この中は？', "What's in here?"),
     '06': ('だめ！', 'No!'),
     '07': ('なんで？', 'Why?'),
     '08': ('……なんでも', '...Just because.'),
     '09': ('ぼくは、いいよ', "I don't mind."),
     '10': ('見せなくていい！', "You don't have to show me!"),},
 13: {'01': ('……なにしてるの？', '...What are you doing?'),
     '02': ('なかまを、つくる', "I'm making a friend."),
     '03': ('……それ、うごくの？', '...Does it move?'),
     '04': ('……うごかない', "...It doesn't move."),
     '05': ('……はえない', "...Nothing's growing."),
     '06': ('ゴッドンは、どうやったんだろう', 'How did Goddon do it?'),
     '07': ('……しらないって、言ってた', "...He said he doesn't know."),},
 14: {'01': ('……ごにょごにょ', '(whisper, whisper)'),
     '02': ('……え？', '...Huh?'),
     '07': ('……ごにょごにょ', '(whisper, whisper)'),
     '03': ('……え？', '...Huh?'),
     '04': ('……ちょっとだけ、なら', '...Just a little, then.'),
     '05': ('……ここから先は、見せられない', "...I can't show you what comes next."),
     '06': ('……つかれた', "...I'm tired."),},
 15: {'01': ('……むずむずする', '...It tingles.'),
     '02': ('おなか、すいた！', "I'm hungry!"),
     '03': ('……おはよう', '...Good morning.'),
     '04': ('……うごいてる', "...They're moving."),
     '05': ('……はえた', '...They sprouted.'),
     '06': ('……神、つくってないのである', '...God did not make those.'),},
}

def vo_of(ep):
    s = open(os.path.join(HERE, f'ep{ep:02d}_video.py'), encoding='utf-8').read()
    m = re.search(r"\nVO = (\{.*?\})", s, re.S)
    return ast.literal_eval(re.sub(r'#[^\n]*', '', m.group(1)))
def wlen(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
def ts(x):
    ms = int(round(x * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'

if __name__ == '__main__':
    out = os.path.join(ROOT, 'episodes', 'subtitles_en'); os.makedirs(out, exist_ok=True)
    md = ['# 英語字幕の一覧（ほとんどじぇねしす）', '', '`tools/subtitles_en.py` で作る。字幕ファイルは `episodes/subtitles_en/ep0X_en.srt`。時刻は動画の秒', '']
    for ep in range(1, 16):
        vo = vo_of(ep); vdir = os.path.join(ROOT, 'episodes', VOICE.get(ep, f'ep{ep:02d}_voice'))
        rows = [(t / SPEED, k) for k, t in vo.items() if k in EN[ep] and os.path.exists(os.path.join(vdir, k + '.wav'))]
        rows.sort(); srt = []; md += [f'## {ep}話', '', '| 秒 | 日本語 | English |', '|---|---|---|']
        for i, (a, k) in enumerate(rows):
            b = a + max(1.0, wlen(os.path.join(vdir, k + '.wav')) + 0.4)
            if i + 1 < len(rows): b = min(b, rows[i + 1][0] - 0.05)
            srt += [str(i + 1), f'{ts(a)} --> {ts(b)}', EN[ep][k][1], '']
            md.append(f'| {a:.1f} | {EN[ep][k][0]} | {EN[ep][k][1]} |')
        missing = [k for k in EN[ep] if k not in dict((k, 1) for _, k in rows)]
        if missing: print(ep, '声が見つからない番号', missing)
        open(os.path.join(out, f'ep{ep:02d}_en.srt'), 'w', encoding='utf-8').write('\n'.join(srt))
        md.append('')
    open(os.path.join(out, '英訳一覧.md'), 'w', encoding='utf-8').write('\n'.join(md)); print('done')
