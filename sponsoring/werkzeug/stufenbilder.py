#!/usr/bin/env python3
"""Bilder für die Unterstützungsstufen (Ko-fi-Mitgliedschaften und einmalige Beiträge), 1200 × 600 px.
Aufruf: python3 sponsoring/werkzeug/stufenbilder.py  (schreibt nach sponsoring/bilder/; braucht Pillow und DejaVu-Schriften)
"""
import os
HIER = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont
import math
B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; R="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BG=(11,61,99); ACC=(242,183,5); W=(255,255,255); SUB=(190,210,230)
S=800
WD,HT=1200,600
def base():
    im=Image.new("RGB",(WD,HT),BG); d=ImageDraw.Draw(im)
    return im,d
def cup(d,cx,cy,s):
    w=int(160*s);h=int(150*s)
    d.rounded_rectangle([cx-w//2,cy-h//2,cx+w//2,cy+h//2],radius=int(22*s),fill=ACC)
    d.arc([cx+w//2-int(30*s),cy-int(45*s),cx+w//2+int(60*s),cy+int(45*s)],-90,90,fill=ACC,width=int(22*s))
    d.rounded_rectangle([cx-w//2-int(25*s),cy+h//2-int(5*s),cx+w//2+int(25*s),cy+h//2+int(18*s)],radius=int(9*s),fill=ACC)
    for i in (-40,0,40):
        x=cx+int(i*s)
        d.arc([x-int(14*s),cy-h//2-int(60*s),x+int(14*s),cy-h//2-int(25*s)],90,270,fill=W,width=int(8*s))
        d.arc([x-int(14*s),cy-h//2-int(95*s),x+int(14*s),cy-h//2-int(60*s)],-90,90,fill=W,width=int(8*s))
def puzzle(d,cx,cy,s):
    a=int(150*s); r=int(32*s)
    d.rectangle([cx-a//2,cy-a//2,cx+a//2,cy+a//2],fill=ACC)
    d.ellipse([cx+a//2-r,cy-r,cx+a//2+r,cy+r],fill=ACC)
    d.ellipse([cx-r,cy-a//2-r,cx+r,cy-a//2+r],fill=ACC)
    d.ellipse([cx-a//2-r,cy-r,cx-a//2+r,cy+r],fill=BG)
    d.ellipse([cx-r,cy+a//2-r,cx+r,cy+a//2+r],fill=BG)
def school(d,cx,cy,s):
    w=int(230*s);h=int(120*s)
    d.polygon([(cx-w//2-int(15*s),cy-h//2),(cx,cy-h//2-int(90*s)),(cx+w//2+int(15*s),cy-h//2)],fill=ACC)
    d.rectangle([cx-w//2,cy-h//2,cx+w//2,cy+h//2+int(20*s)],fill=ACC)
    for i in (-2,-1,1,2):
        x=cx+int(i*45*s); d.rectangle([x-int(14*s),cy-h//2+int(25*s),x+int(14*s),cy+h//2-int(5*s)],fill=BG)
    d.rectangle([cx-int(20*s),cy,cx+int(20*s),cy+h//2+int(20*s)],fill=BG)
    d.ellipse([cx-int(18*s),cy-h//2-int(55*s),cx+int(18*s),cy-h//2-int(19*s)],fill=BG)
def star(d,cx,cy,s):
    R1=int(110*s);R2=int(46*s);pts=[]
    for i in range(10):
        r=R1 if i%2==0 else R2; ang=-math.pi/2+i*math.pi/5
        pts.append((cx+r*math.cos(ang),cy+r*math.sin(ang)))
    d.polygon(pts,fill=ACC)
def rocket(d,cx,cy,s):
    d.polygon([(cx,cy-int(120*s)),(cx+int(45*s),cy-int(40*s)),(cx+int(45*s),cy+int(60*s)),(cx-int(45*s),cy+int(60*s)),(cx-int(45*s),cy-int(40*s))],fill=ACC)
    d.polygon([(cx-int(45*s),cy+int(10*s)),(cx-int(90*s),cy+int(70*s)),(cx-int(45*s),cy+int(60*s))],fill=ACC)
    d.polygon([(cx+int(45*s),cy+int(10*s)),(cx+int(90*s),cy+int(70*s)),(cx+int(45*s),cy+int(60*s))],fill=ACC)
    d.ellipse([cx-int(20*s),cy-int(50*s),cx+int(20*s),cy-int(10*s)],fill=BG)
    d.polygon([(cx-int(25*s),cy+int(60*s)),(cx,cy+int(120*s)),(cx+int(25*s),cy+int(60*s))],fill=W)
def gift(d,cx,cy,s):
    w=int(190*s)
    d.rectangle([cx-w//2,cy-int(30*s),cx+w//2,cy+int(100*s)],fill=ACC)
    d.rectangle([cx-w//2-int(12*s),cy-int(70*s),cx+w//2+int(12*s),cy-int(30*s)],fill=ACC)
    d.rectangle([cx-int(16*s),cy-int(70*s),cx+int(16*s),cy+int(100*s)],fill=BG)
    d.ellipse([cx-int(70*s),cy-int(120*s),cx-int(5*s),cy-int(70*s)],outline=ACC,width=int(14*s))
    d.ellipse([cx+int(5*s),cy-int(120*s),cx+int(70*s),cy-int(70*s)],outline=ACC,width=int(14*s))
if __name__ == "__main__":
    os.chdir(os.path.join(HIER, "..", "bilder"))
tiers=[("kaffee",cup,"Kaffee","3 € / Monat"),("unterstuetzer",puzzle,"Unterstützer:in","10 € / Monat"),
       ("schule",school,"Schule / Organisation","25 € / Monat"),("foerderer",star,"Förderer","75 € / Monat"),
       ("einmalig-kaffee",cup,"Kaffee spendieren","einmalig"),("einmalig-release",gift,"Danke für ein Release","einmalig"),
       ("einmalig-booster",rocket,"Projekt-Booster","einmalig"),("einmalig-schule",school,"Schule / Organisation","einmalig")]
for slug,icon,title,price in tiers:
    im,d=base(); cx=WD//2
    icon(d,cx,200,0.85)
    f=50
    while ImageFont.truetype(B,f).getlength(title)>640: f-=2
    d.text((cx,345),title,font=ImageFont.truetype(B,f),fill=W,anchor="mm")
    d.text((cx,405),price,font=ImageFont.truetype(R,36),fill=ACC,anchor="mm")
    d.text((cx,455),"TagStudioSX · EduKSX · GitHub-Blueprint",font=ImageFont.truetype(R,24),fill=SUB,anchor="mm")
    d.text((cx,497),"MarKusSXCH · Open Source",font=ImageFont.truetype(R,20),fill=SUB,anchor="mm")
    im.save(f"kofi-{slug}.png")
# Übersicht
ov=Image.new("RGB",(WD,HT*2),BG)
for i,(slug,*_) in enumerate(tiers[:4]):
    tt=Image.open(f"kofi-{slug}.png").resize((WD//2,HT//2)); ov.paste(tt,((i%2)*WD//2,(i//2)*HT//2))
for i,(slug,*_) in enumerate(tiers[4:]):
    tt=Image.open(f"kofi-{slug}.png").resize((WD//2,HT//2)); ov.paste(tt,((i%2)*WD//2,HT+(i//2)*HT//2))
ov.save("kofi-uebersicht.png")
