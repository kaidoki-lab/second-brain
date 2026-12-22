"""完成動画に英語字幕を焼きこむ（ためし、2026-12-22 まろさん「焼きこみもためして」）。
  → まろさん「焼き込み無しで、見辛くなる」（2026-12-22）。使わない。英語は SRT（CC）とタイトル・説明の翻訳だけ。
使い方: python burn_en.py 入力.mp4 字幕.srt 出力.mp4
  白い字を、うすい黒の帯にのせる。Shorts の下のボタンや題にかからないよう、画面の上から 2/3 くらいの高さに小さく出す。
"""
import sys, subprocess, os
src, srt, out = sys.argv[1:4]
style = ("FontName=DejaVu Sans,Bold=1,FontSize=7.5,PrimaryColour=&H00FFFFFF,OutlineColour=&H60201820,BackColour=&H60201820,"
         "BorderStyle=3,Outline=1.2,Shadow=0,Alignment=2,MarginV=100,MarginL=30,MarginR=40")
esc = os.path.abspath(srt).replace('\\', '/').replace(':', '\\:').replace("'", "\\'")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-vf', f"subtitles='{esc}':original_size=1080x1920:force_style='{style}'".replace("original_size=1080x1920:", ""),
                '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], check=True)
print('ok')
