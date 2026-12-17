from PIL import Image, ImageDraw, ImageFont
import datetime as dt
R="/home/claude/fr-social/"
F="/home/claude/fonts/Montserrat-"
B=lambda s:ImageFont.truetype(F+"Bold.ttf",s); SB=lambda s:ImageFont.truetype(F+"SemiBold.ttf",s)
BLUE=(0,142,214); DARK=(26,26,26); GREY=(120,120,120); PINK=(196,30,112); GREEN=(110,170,40)
posts={
 dt.date(2026,12,16):("2026-12-14/3-wed-sold-bluebird-aberdeen.png","12:00","Sold: Aberdeen (Tari)","All 4",True),
 dt.date(2026,12,17):("2026-12-14/fr-christmas-closing-v2.png","12:00","Christmas closing","All 4",True),
 dt.date(2026,12,21):("2026-12-21/1-mon-fresh-start.png","08:00","Every resale, a fresh start","Company pages",False),
 dt.date(2026,12,22):("2026-12-21/2-tue-buyers-checked.png","08:00","Buyers checked","Company pages",False),
 dt.date(2026,12,25):("2026-12-21/5-fri-merry-christmas-hat.png","09:00","Merry Christmas","All 4",False),
 dt.date(2026,12,29):("2026-12-28/2-tue-sold-bluebird-aberdeen-minesh-hat.png","12:00","Sold: Aberdeen (Minesh)","All 4",False),
 dt.date(2027,1,1):("2026-12-28/fri-new-year.png","10:00","Happy New Year","All 4",False),
 dt.date(2027,1,4):("2027-01-04/mon-back-to-work.png","08:00","Fully charged. Back to work.","Company pages",False),
}
start=dt.date(2026,12,14); weeks=4
CW,CH,M,TOP=300,400,40,190
W=M*2+CW*7; H=TOP+CH*weeks+150
img=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(img)
d.text((M,40),"FR social: Christmas and New Year",font=B(48),fill=DARK)
d.text((M,104),"Scheduled in SocialPilot as of 17th December. All 4 = LinkedIn page, Facebook, Instagram, Michael's LinkedIn.",font=SB(24),fill=GREY)
for i,n in enumerate(["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]):
    d.text((M+i*CW+CW/2,TOP-22),n,font=B(26),fill=DARK,anchor="ms")
closed0,closed1=dt.date(2026,12,18),dt.date(2027,1,3)
for w in range(weeks):
  for c in range(7):
    day=start+dt.timedelta(days=w*7+c); x=M+c*CW; y=TOP+w*CH
    bg=(242,242,242) if closed0<=day<=closed1 else "white"
    d.rectangle([x,y,x+CW,y+CH],fill=bg,outline=(215,215,215),width=2)
    lab=day.strftime("%-d %b")
    d.text((x+14,y+12),lab,font=B(24),fill=DARK)
    if day==dt.date(2026,12,18): d.text((x+14,y+46),"Office closed",font=SB(20),fill=GREY)
    if day==dt.date(2027,1,4): d.text((x+CW-14,y+16),"Back",font=SB(20),fill=GREEN,anchor="ra")
    if day in posts:
      f,t,title,ch,done=posts[day]
      th=Image.open(R+f).convert("RGB").resize((230,230),Image.LANCZOS)
      tx=x+(CW-230)//2; ty=y+52
      img.paste(th,(tx,ty)); d.rectangle([tx-1,ty-1,tx+230,ty+230],outline=(200,200,200))
      if done:
        d.rounded_rectangle([x+CW-110,y+10,x+CW-12,y+40],8,fill=GREY); d.text((x+CW-61,y+25),"POSTED",font=B(16),fill="white",anchor="mm")
      else:
        d.rounded_rectangle([x+CW-130,y+10,x+CW-12,y+40],8,fill=BLUE); d.text((x+CW-71,y+25),"SCHEDULED",font=B(16),fill="white",anchor="mm")
      d.text((x+CW/2,y+312),title,font=B(19),fill=DARK,anchor="ms")
      d.text((x+CW/2,y+344),t+"  |  "+ch,font=SB(18),fill=GREY,anchor="ms")
ly=TOP+CH*weeks+40
d.rectangle([M,ly,M+40,ly+30],fill=(242,242,242),outline=(215,215,215)); d.text((M+55,ly+15),"Office closed 18th Dec to 3rd Jan",font=SB(22),fill=DARK,anchor="lm")
d.text((M,ly+70),"Coming in January: Welwyn Sold posts (sellers and buyer reviews), dates to plan when back.",font=SB(22),fill=PINK)
img.save("/home/claude/fr-social-christmas-calendar.png")
