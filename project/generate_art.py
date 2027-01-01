from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math
P=Path(__file__).parent; A=P/'art';A.mkdir(exist_ok=True)
S=3
font_serif='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
font_sans='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
font_reg='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n,ff=font_sans):return ImageFont.truetype(ff,n*S)
def image(w,h,bg=(0,0,0,0)):return Image.new('RGBA',(w*S,h*S),bg)
def D(im):return ImageDraw.Draw(im)
def bbox(x,y,w,h):return tuple(int(v*S) for v in (x,y,x+w-1,y+h-1))
def center(d,xy,text,n,c,ff=font_sans):d.text(tuple(int(v*S) for v in xy),text,font=font(n,ff),anchor='mm',fill=c)
def save(im,name,w,h):im.resize((w,h),Image.Resampling.LANCZOS).save(A/name,optimize=True)
def line(d,points,c,width=1):d.line([(int(x*S),int(y*S)) for x,y in points],fill=c,width=max(1,int(width*S)),joint='curve')
def shape(d,s,x,y,k,col):
 # All marks are plain geometric suit symbols.
 if s==0: # spade (heart inverted + stem)
  # Use bold glyph, supported by DejaVu, smoother than crude geometry
  center(d,(x,y),'♠',k,col,font_reg)
 elif s==1:center(d,(x,y),'♥',k,col,font_reg)
 elif s==2:center(d,(x,y),'♦',k,col,font_reg)
 else:center(d,(x,y),'♣',k,col,font_reg)
gold=(218,177,100,255);dark=(12,19,32,255);red=(171,45,56,255);ink=(16,22,35,255)
ranks=['A','2','3','4','5','6','7','8','9','10','J','Q','K']
small=[];large=[]
for i in range(52):
 suit,rank=divmod(i,13);rr=ranks[rank];col=red if suit in (1,2) else ink
 im=image(100,39);d=D(im);d.rounded_rectangle(bbox(0,0,100,39),radius=5*S,fill=(248,244,228,255),outline=(212,188,145,255),width=2*S)
 center(d,(33,18),rr,23,col,font_serif);shape(d,suit,71,19,27,col);save(im,f'card_{i:02d}.png',100,39);small.append(f'card_{i:02d}.png')
 im=image(180,258);d=D(im);d.rounded_rectangle(bbox(1,1,178,256),radius=12*S,fill=(249,245,231,255),outline=gold,width=2*S)
 d.rounded_rectangle(bbox(13,14,154,228),radius=8*S,outline=(215,191,151,255),width=S)
 center(d,(34,42),rr,23,col,font_serif);shape(d,suit,34,73,25,col)
 center(d,(90,121),rr,44,col,font_serif);shape(d,suit,90,174,76,col)
 center(d,(146,211),rr,23,col,font_serif);shape(d,suit,146,183,25,col)
 save(im,f'large_{i:02d}.png',180,258);large.append(f'large_{i:02d}.png')
def sparkle(d,x,y,r,c=gold):
 line(d,[(x-r,y),(x+r,y)],c,1);line(d,[(x,y-r),(x,y+r)],c,1)
def eye(d,x,y,w,h,col=gold):
 pts=[]
 for i in range(41):
  q=i/40;pts.append((x-w/2+w*q,y-h/2*math.sin(math.pi*q)))
 for i in range(40,-1,-1):
  q=i/40;pts.append((x-w/2+w*q,y+h/2*math.sin(math.pi*q)))
 line(d,pts,col,2)
 d.ellipse(bbox(x-h*.28,y-h*.28,h*.56,h*.56),outline=col,width=2*S)
 d.ellipse(bbox(x-h*.1,y-h*.1,h*.2,h*.2),fill=col)
def back(w,h):
 im=image(w,h);d=D(im);d.rounded_rectangle(bbox(1,1,w-2,h-2),radius=9*S,fill=(23,35,55),outline=gold,width=2*S)
 d.rounded_rectangle(bbox(7,7,w-14,h-14),radius=5*S,outline=gold,width=S)
 for y in range(17,h-15,12):
  for x in range(15,w-13,12):
   if abs(y-h/2)<h*.21:continue
   line(d,[(x-4,y),(x,y-4),(x+4,y),(x,y+4),(x-4,y)],(79,92,111,255),1)
 eye(d,w/2,h/2,w*.66,h*.20)
 sparkle(d,w/2,h*.22,7);sparkle(d,w/2,h*.78,7)
 return im
save(back(128,213),'back.png',128,213)
im=image(138,114);d=D(im);d.ellipse(bbox(25,13,88,88),outline=(62,82,110),width=S);eye(d,69,57,114,57)
for p in [(18,19,7),(120,16,5),(15,95,5),(123,97,7)]:sparkle(d,*p)
save(im,'eye.png',138,114)
im=image(320,206);d=D(im)
# Radial-feeling stage spotlight and quiet, original magic branding.
for r in range(149,3,-2):
 a=1-r/149;col=(int(12+11*a),int(19+14*a),int(32+20*a),255)
 d.ellipse(bbox(160-r,91-r,2*r,2*r),fill=col)
for r in (69,81,96):
 d.ellipse(bbox(160-r,84-r,2*r,2*r),outline=(52,68,91,255),width=S)
for p in [(55,55,6),(265,55,6),(30,120,5),(290,120,5),(99,13,3),(221,13,3)]:sparkle(d,*p)
eye(d,160,74,126,64)
center(d,(160,150),'BAND MAGIC',29,gold,font_serif)
center(d,(160,184),'THE MAGIC SHOW',13,(187,203,223),font_sans)
save(im,'hero.png',320,206)
im=image(112,112);d=D(im);d.rounded_rectangle(bbox(0,0,112,112),radius=25*S,fill=(20,31,49),outline=gold,width=2*S)
eye(d,56,55,85,44);sparkle(d,56,17,5);sparkle(d,56,95,5)
save(im,'icon.png',112,112)
im=image(138,138);d=D(im);d.rounded_rectangle(bbox(0,0,138,138),radius=32*S,fill=(20,31,49),outline=gold,width=2*S)
eye(d,69,69,105,55);sparkle(d,69,21,7);sparkle(d,69,117,7)
save(im,'logo.png',138,138)
im=image(336,480,dark);d=D(im);logo=Image.open(A/'logo.png').resize((138*S,138*S),Image.Resampling.LANCZOS);im.alpha_composite(logo,(99*S,42*S))
center(d,(168,205),'Band Magic',34,gold,font_serif);center(d,(168,249),'Illusions and card magic',19,(218,226,235),font_reg)
center(d,(168,296),'Works fully offline',19,(218,226,235),font_reg);center(d,(168,325),'Global 3.201.026',19,(218,226,235),font_reg)
d.rounded_rectangle(bbox(48,374,240,64),radius=26*S,fill=(137,95,39),outline=gold,width=S)
center(d,(168,400),'INSTALL',24,(255,255,255),font_sans)
im.resize((336,480),Image.Resampling.LANCZOS).save(P/'Band-Magic-preview.png',optimize=True)
def arr(name,paths):return 'static const char*const '+name+'[]={\n'+',\n'.join(' ART "'+x+'"' for x in paths)+'};\n'
(P/'art_paths.h').write_text('#define ART "/data/com.dot.bandmagic_art/"\n'+arr('small_paths',small)+arr('large_paths',large))
