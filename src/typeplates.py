"""Typeset transparent 4K masks. Pre-rendered typography ships with project."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'.lib'))
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import os
from edit import names,levels
root=Path(__file__).resolve().parents[1]
dest=root/'type'
dest.mkdir(exist_ok=True)
fonts=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'
def font(f,n):return ImageFont.truetype(str(fonts/f),n)
def setline(pen,xy,txt,face,col,spacing,vertical=False,stroke=0):
    lengths=[face.getlength(a) if not vertical else face.size for a in txt]
    shift=-(sum(lengths)+(len(txt)-1)*spacing)*.5
    for letter,dx in zip(txt,lengths):
        k=shift+.5*dx
        px=xy[0]+(0 if vertical else k)
        py=xy[1]+(k if vertical else 0)
        l,t,r,b=face.getbbox(letter)
        pen.text((round(px-.5*(l+r)),round(py-.5*(t+b))),letter,font=face,fill=col,stroke_width=stroke)
        shift+=dx+spacing
def generate(k):
    im=Image.new('RGBA',(3840,2160))
    pen=ImageDraw.Draw(im)
    ivory=(255,240,201,255)
    white=(255,248,226,255)
    red=(172,44,22,255)
    if 2<=k<=34:
        # Keep the ordinal in the same place as a fixed point across jump cuts.
        x=285
        label=levels[k-2]
        y=670
        setline(pen,(x,y-152),f'{k-1:02}',font('times.ttf',77),ivory,7)
        pen.line((x-45,y-76,x+45,y-76),fill='#e66e43',width=7)
        setline(pen,(x,y+62*(len(label)-1)),label,font('STZHONGS.TTF',92),white,32,True)
        v=y+124*len(label)-18
        pen.rectangle((x-19,v,x+19,v+43),outline='#eb7951',width=5)
        pen.line((x-9,v+15,x+9,v+15),fill='#eb7951',width=4)
        pen.line((x-9,v+27,x+9,v+27),fill='#eb7951',width=4)
    elif k in (1,35):
        line='一炷香，能走多远？' if k==1 else '人间，才落了一截香灰。'
        setline(pen,(1920,1824),line,font('STZHONGS.TTF',78),white,9)
    elif k==36:
        cn=font('STZHONGS.TTF',305)
        en=font('times.ttf',60)
        for x,txt in zip((824,1214,1850,2240,2630,3020),'天宫三十三天'):
            setline(pen,(x,958),txt,cn,ivory,0,stroke=1)
        pen.ellipse((1510,930,1554,974),fill='#d55532')
        setline(pen,(1920,1325),'TIANGONG   /   THE THIRTY-THREE HEAVENS',en,ivory,18)
    shadow=Image.new('RGBA',im.size,(2,8,14,0))
    alpha=im.getchannel('A')
    shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(12)).point(lambda x:min(241,x*4)))
    dark=Image.new('RGBA',im.size,(5,12,17,0))
    dark.putalpha(alpha.filter(ImageFilter.GaussianBlur(3)).point(lambda x:min(155,x*2)))
    Image.alpha_composite(Image.alpha_composite(shadow,dark),im).save(dest/f'{k:02}.png',compress_level=2)
if __name__=='__main__':
    for k in range(1,37):generate(k)
