from PIL import Image, ImageDraw, ImageFont
import datetime as dt
F="/home/claude/fonts/Montserrat-"
B=lambda s:ImageFont.truetype(F+"Bold.ttf",s); SB=lambda s:ImageFont.truetype(F+"SemiBold.ttf",s)
DARK=(26,26,26); GREY=(120,120,120)
BLUE=(0,142,214); PINK=(196,30,112); GREEN=(110,170,40); YEL=(238,194,45); BLK=(40,40,40)
# type colours
T={"Proof":PINK,"Seller":BLUE,"Listings":GREEN,"Topical":YEL,"Franchisor":BLK,"People":(150,90,200)}
plan={
 dt.date(2027,1,4):("Topical","Fully charged. Back to work.","Scheduled 08:00",True),
 dt.date(2027,1,6):("Proof","Sold: RaH Welwyn","Sellers' review card",False),
 dt.date(2027,1,8):("Listings","New year, new listings","2 or 3 live numbers",False),
 dt.date(2027,1,11):("Seller","Selling in 2027? Plan now.","Drafted already",False),
 dt.date(2027,1,13):("Proof","Sold: Welwyn buyer","Dilhani's review card",False),
 dt.date(2027,1,15):("Proof","Sold: Merry Maids NW","If completed 11th",False),
 dt.date(2027,1,18):("Topical","Blue Monday","Light, positive angle",False),
 dt.date(2027,1,20):("Proof","Sold: Visiting Angels","If completed 14th",False),
 dt.date(2027,1,22):("Franchisor","Less sale work for your team","Drafted already",False),
 dt.date(2027,1,25):("Listings","Burns Night","Scottish listings",False),
 dt.date(2027,1,27):("People","See us at Olympia","BIFE 29th to 30th",False),
 dt.date(2027,1,29):("People","At the show today","Real photo from the stand",False),
}
start=dt.date(2027,1,4); weeks=4
CW,CH,M,TOP=280,230,40,230
W=M*2+CW*7; H=TOP+CH*weeks+130
img=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(img)
d.text((M,36),"January 2027: draft plan, a post every 2 to 3 days",font=B(44),fill=DARK)
d.text((M,96),"Mon, Wed, Fri rhythm. 12 posts. Only the 4th is made and scheduled; the rest are ideas for your OK.",font=SB(23),fill=GREY)
x=M
for k,c in T.items():
    d.rounded_rectangle([x,140,x+26,166],6,fill=c); d.text((x+36,153),k,font=SB(22),fill=DARK,anchor="lm"); x+=36+d.textlength(k,font=SB(22))+40
for i,n in enumerate(["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]):
    d.text((M+i*CW+CW/2,TOP-18),n,font=B(24),fill=DARK,anchor="ms")
for w in range(weeks):
  for c in range(7):
    day=start+dt.timedelta(days=w*7+c); x=M+c*CW; y=TOP+w*CH
    d.rectangle([x,y,x+CW,y+CH],fill="white",outline=(215,215,215),width=2)
    d.text((x+14,y+12),day.strftime("%-d %b"),font=B(22),fill=DARK)
    if day==dt.date(2027,1,31): d.text((x+14,y+48),"Tax return deadline",font=SB(17),fill=GREY)
    if day in plan:
      t,title,sub,done=plan[day]; col=T[t]
      bx0,by0,bx1,by1=x+12,y+50,x+CW-12,y+CH-14
      if done: d.rounded_rectangle([bx0,by0,bx1,by1],12,fill=col)
      else: d.rounded_rectangle([bx0,by0,bx1,by1],12,outline=col,width=4)
      fg="white" if done else DARK
      # wrap title
      words=title.split(); lines=[]; cur=""
      for wd in words:
        tt=(cur+" "+wd).strip()
        if d.textlength(tt,font=B(21))>CW-50: lines.append(cur); cur=wd
        else: cur=tt
      lines.append(cur)
      yy=by0+22
      for l in lines: d.text((x+CW/2,yy),l,font=B(21),fill=fg,anchor="mt"); yy+=28
      d.text((x+CW/2,by1-20),sub,font=SB(17),fill=("white" if done else GREY),anchor="mb")
d.text((M,TOP+CH*weeks+40),"Filled box = scheduled. Outline = idea only. Sold posts only go out once completed and the people agree.",font=SB(22),fill=DARK)
img.save("/home/claude/fr-social-january-plan.png")
