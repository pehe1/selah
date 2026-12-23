"""Requer Pillow, reportlab e Bravura do Audiveris instalado."""
from estudo2 import grupos,COMPASSOS
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from PIL import Image,ImageFont,ImageDraw
from io import BytesIO
from zipfile import ZipFile
from functools import lru_cache

s=7
f=ImageFont.truetype(BytesIO(ZipFile('C:/Program Files/Audiveris/app/audiveris.jar').read('res/Bravura.otf')),s*4*16)
@lru_cache(None)
def gl(code):
    a,b,r,t=f.getbbox(chr(code),anchor='ls')
    im=Image.new('RGBA',(r-a,t-b),(255,255,255,0))
    ImageDraw.Draw(im).text((-a,-b),chr(code),font=f,anchor='ls',fill='black')
    return ImageReader(im),a/16,-t/16,(r-a)/16,(t-b)/16

def glyph(code,x,y):
    im,a,b,w,h=gl(code)
    c.drawImage(im,x+a,y+b,w,h,mask='auto')

def line(x,y,X,Y,width=.8):
    c.setLineWidth(width)
    c.line(x,y,X,Y)

c=Canvas('exemplo/Selah-Estudo-02.pdf',pagesize=(595.28,841.89),invariant=1)
c.setTitle('Selah | Estudo 02 | Caminho de volta')
c.setFillColorRGB(.05,.26,.28)
c.setFont('Helvetica-Bold',10)
c.drawString(40,795,'S E L A H     /     ESTUDO  02')
c.drawRightString(555,795,'CLARINETE EM SI BEMOL   |   NOTAS ESCRITAS')
line(40,782,555,782)
c.setFont('Times-Bold',26)
c.drawCentredString(297,742,'Caminho de volta')
c.setFillColorRGB(0,0,0)
c.setFont('Times-Italic',13)
c.drawString(41,694,'Andante')
for row in range(4):
    y=640-148*row
    for k in range(5):line(40,y+k*s,555,y+k*s)
    line(40,y,40,y+4*s)
    glyph(0xe050,44,y+s)
    if row==0:
        for k in [1,3]:glyph(0xe084,68,y+k*s)
    else:
        c.setFont('Helvetica',9)
        c.drawString(40,y+40,str(1+row*4))
    start=88 if row==0 else 69
    for col in range(4):
        i=row*4+col
        groups=list(grupos(COMPASSOS[i]))
        assert sum(16//d*len(ns) for d,ns in groups)==16
        units=sum(len(ns)*min(1.75,(8/d)**.35) for d,ns in groups)
        barw=(555-start)/4
        pad=10 if i in (9,14) else 0
        x=start+barw*col+13+pad
        right=start+barw*(col+1)
        line(right,y,right,y+4*s,3 if i==15 else 1)
        if i==15:line(right-5,y,right-5,y+4*s)
        if i in (0,4,8,12,15):
            c.setFont('Times-BoldItalic',16)
            c.drawString(x-4,y-32,{0:'mp',4:'mf',8:'p',12:'f',15:'p'}[i])
        for d,ns in groups:
            step=(barw-16-pad)/units*min(1.75,(8/d)**.35)
            if ns==['R']:
                glyph(0xe4e5 if d==4 else 0xe4e4,x-3,y+2*s)
                x+=step
                continue
            ys=[y+('CDEFGAB'.index(n[0])-2+7*('5' in n))*s/2 for n in ns]
            direction=1 if sum(ys)/len(ys)<y+2*s else -1
            top=(max(ys) if direction==1 else min(ys))+direction*3.5*s
            for j,(n,ny) in enumerate(zip(ns,ys)):
                if '#' in n or '-' in n:glyph(0xe262 if '#' in n else 0xe260,x-14,ny)
                glyph({1:0xe0a2,2:0xe0a3}.get(d,0xe0a4),x-4,ny)
                sx=x+direction*3.65
                if d!=1:line(sx,ny,sx,top,1)
                if d>4 and j==0:
                    for k in range(1+(d==16)):
                        h=top-direction*(1.5+k*5.4)
                        line(sx-.5,h,sx+step*(len(ns)-1)+.5,h,3.25)
                if i==2 and n!='R':c.circle(x,ny-8,1.45,fill=1,stroke=0)
                if (i==4 or (i==12 and d==16)) and d>4 and j==0:
                    c.setLineWidth(1)
                    c.bezier(x,ny-8,x+5,ny-17,x+step*(len(ns)-1)-5,ys[-1]-17,x+step*(len(ns)-1),ys[-1]-8)
                x+=step
line(40,103,555,103,.6)
c.setFont('Helvetica-Bold',10)
c.drawString(40,84,'CONTROLE DE LEITURA')
c.setFont('Helvetica',10)
c.drawString(40,66,'01 a 04    Pulso e pausas                  05 a 08    Colcheias e ligaduras')
c.drawString(40,50,'09 a 12    Acidentes                          13 a 16    Semicolcheias e dinâmica')
c.save()

