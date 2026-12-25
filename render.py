"""Isometric pictures of the farm (outside and cut open)."""
from PIL import Image, ImageDraw
import farm
COL={'cobblestone':(125,125,125),'stone_bricks':(168,166,160),'cobblestone_slab':(140,140,140),'oak_trapdoor':(170,130,75),'water':(60,110,220),'white_carpet':(235,235,235),'hopper':(70,70,75),'chest':(190,130,40),'oak_door':(190,150,90),'scaffolding':(215,185,100),'oak_fence':(160,125,75),'torch':(255,210,80)}
def draw(b,s=9,skip=lambda p:False):
    B={p:k.split('[')[0][10:] for p,k in b.items() if 'air' not in k and not skip(p)}
    sx=lambda x,y,z:(x-z)*s; sy=lambda x,y,z:(x+z)*s/2-y*s
    P=[(sx(*p),sy(*p)) for p in B]; x0=min(p[0] for p in P)-2*s; y0=min(p[1] for p in P)-2*s; W=int(max(p[0] for p in P)-x0+3*s); H=int(max(p[1] for p in P)-y0+3*s)
    im=Image.new('RGB',(W,H),(200,222,240)); d=ImageDraw.Draw(im)
    for (x,y,z),k in sorted(B.items(),key=lambda e:(e[0][0]+e[0][1]+e[0][2],e[0][1])):
        c=COL.get(k,(255,0,255)); X=sx(x,y,z)-x0; Y=sy(x,y,z)-y0; h=s*(.12 if k in('white_carpet',) else .5 if 'slab' in k else 1); w=s if k not in('oak_fence','torch') else s*.3
        m=lambda f:tuple(int(v*f) for v in c); t=Y+s-h
        d.polygon([(X-w,t),(X,t+w/2),(X,t+w/2+h),(X-w,t+h)],fill=m(.78)); d.polygon([(X+w,t),(X,t+w/2),(X,t+w/2+h),(X+w,t+h)],fill=m(.6)); d.polygon([(X,t-w/2),(X+w,t),(X,t+w/2),(X-w,t)],fill=c,outline=m(.85))
    return im
if __name__=='__main__':
    b=farm.full(4); hi=lambda p:p[1]<-34
    A_=draw(b,skip=hi); C_=draw(b,skip=lambda p:hi(p) or p[2]>9 and p[1]>-3 or p[2]>9 and p[1]<=-3 or p[1]==12)
    im=Image.new('RGB',(A_.width+C_.width+20,max(A_.height,C_.height)),(200,222,240)); im.paste(A_,(0,0)); im.paste(C_,(A_.width+20,0)); im.save('farm.png'); print(im.size)
