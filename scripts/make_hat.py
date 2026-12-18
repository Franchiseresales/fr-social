# Santa hat with the tip and bobble hanging down (gravity), for the FR logo ring.
import math, numpy as np, cairocffi as cairo
from PIL import Image
K=4                      # supersample
Wd,Ht=170,175            # canvas at 1x
CX,CY=100,100             # brim centre at 1x (returned for placement)
ANG=-30                  # same lean as the approved hat
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,Wd*K,Ht*K); c=cairo.Context(surf)
c.scale(K,K); c.translate(CX,CY); c.rotate(math.radians(ANG))
def rgb(t): return tuple(v/255 for v in t)
# body: up from the brim to a soft peak, then folding over and hanging down on the right
c.move_to(46,0)
c.curve_to(48,-42,22,-74,-10,-74)          # right side up to the peak
c.curve_to(-46,-74,-72,-50,-78,-14)        # over the top, falling left
c.curve_to(-80,-2,-80,10,-78,18)           # hanging down to the tip
c.curve_to(-70,6,-62,-14,-50,-22)          # back up the underside
c.curve_to(-48,-12,-47,-6,-46,0)           # into the brim
c.close_path()
g=cairo.LinearGradient(40,-70,-40,0); g.add_color_stop_rgb(0,*rgb((222,32,45))); g.add_color_stop_rgb(1,*rgb((165,14,28)))
c.set_source(g); c.fill_preserve()
# soft shade inside the fold
c.save(); c.clip()
s=cairo.RadialGradient(-60,-20,2,-60,-20,30); s.add_color_stop_rgba(0,0,0,0,0.22); s.add_color_stop_rgba(1,0,0,0,0)
c.set_source(s); c.paint(); c.restore()
# brim
def rr(x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2)
    c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
rr(-56,-9,112,24,12)
b=cairo.LinearGradient(0,-9,0,15); b.add_color_stop_rgb(0,1,1,1); b.add_color_stop_rgb(0.7,1,1,1); b.add_color_stop_rgb(1,*rgb((215,215,215)))
c.set_source(b); c.fill()
# bobble hanging at the tip
c.arc(-78,26,13,0,2*math.pi)
p=cairo.RadialGradient(-82,21,2,-78,26,14); p.add_color_stop_rgb(0,1,1,1); p.add_color_stop_rgb(0.75,1,1,1); p.add_color_stop_rgb(1,*rgb((210,210,210)))
c.set_source(p); c.fill()
a=np.frombuffer(bytes(surf.get_data()),np.uint8).reshape(Ht*K,Wd*K,4).astype(np.float32)
al=a[...,3:4]; col=np.where(al>0,a[...,:3]*255/np.maximum(al,1),0)
out=np.dstack([col[...,2],col[...,1],col[...,0],al[...,0]]).clip(0,255).astype(np.uint8)
im=Image.fromarray(out,"RGBA").resize((Wd,Ht),Image.LANCZOS)
im.save("/home/claude/logos/hat_gravity.png")
