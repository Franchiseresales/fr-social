# Put the gravity Santa hat on the FR logo ring. Logo at (LX,LY), LH high (1080 card scale).
from PIL import Image, ImageFilter
def add_hat(img, LX, LY, LH, scale=0.78):
    hat=Image.open("/home/claude/logos/hat_gravity.png")
    k=scale*LH/92
    hat=hat.resize((int(hat.width*k),int(hat.height*k)),Image.LANCZOS)
    CX,CY=100*k,100*k                 # brim centre in the hat image
    tx,ty=LX+LH*0.31, LY+LH*0.08     # brim centre over the top of the ring
    x,y=int(tx-CX),int(ty-CY)
    # soft shadow so the white brim and bobble show on white cards
    sh=Image.new("RGBA",hat.size,(0,0,0,0)); a=hat.getchannel("A").point(lambda v:int(v*0.28))
    sh.putalpha(a); sh=sh.filter(ImageFilter.GaussianBlur(2))
    img.alpha_composite(sh,(x+1,y+2))
    img.alpha_composite(hat,(x,y))
    return img
