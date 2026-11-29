#!/usr/bin/env python3
"""Vorschaubild für Links auf die Ko-fi-Seite (Social preview), 1200 × 600 px.
Aufruf: python3 sponsoring/werkzeug/vorschaubild.py  (schreibt nach sponsoring/bilder/; braucht Pillow und DejaVu-Schriften)
"""
import os
HIER = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont
src=open(os.path.join(HIER, "stufenbilder.py"), encoding="utf-8").read().split("if __name__")[0]
exec(src)
WD,HT=1200,600
im=Image.new("RGB",(WD,HT),BG); d=ImageDraw.Draw(im)
cup(d,WD//2-280,250,0.9); puzzle(d,WD//2,245,0.8); star(d,WD//2+280,240,0.85)
d.text((WD//2,410),"MarKusSXCH auf Ko-fi",font=ImageFont.truetype(B,54),fill=W,anchor="mm")
d.text((WD//2,470),"TagStudioSX · EduKSX · GitHub-Blueprint",font=ImageFont.truetype(R,32),fill=ACC,anchor="mm")
d.text((WD//2,515),"Open Source aus der Schweiz – unterstützen mit einem Kaffee",font=ImageFont.truetype(R,24),fill=SUB,anchor="mm")
os.chdir(os.path.join(HIER, "..", "bilder"))
im.save("kofi-vorschaubild.png")
