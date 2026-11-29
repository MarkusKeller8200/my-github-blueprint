#!/usr/bin/env python3
"""Titelbild (Cover) der Ko-fi-Seite, 1200 × 400 px.
Aufruf: python3 sponsoring/werkzeug/titelbild.py  (schreibt nach sponsoring/bilder/; braucht Pillow und DejaVu-Schriften)
"""
import os
HIER = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont
exec(open(os.path.join(HIER, "stufenbilder.py"), encoding="utf-8").read().split("if __name__")[0])
WD,HT=1200,400
im=Image.new("RGB",(WD,HT),BG); d=ImageDraw.Draw(im)
cup(d,WD//2-250,150,0.62); puzzle(d,WD//2,148,0.55); star(d,WD//2+250,142,0.6)
d.text((WD//2,262),"TagStudioSX · EduKSX · GitHub-Blueprint",font=ImageFont.truetype(B,40),fill=W,anchor="mm")
d.text((WD//2,315),"Open Source aus der Schweiz",font=ImageFont.truetype(R,26),fill=ACC,anchor="mm")
os.chdir(os.path.join(HIER, "..", "bilder"))
im.save("kofi-titelbild.png")
