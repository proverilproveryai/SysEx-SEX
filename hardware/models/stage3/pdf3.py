from pathlib import Path
import re
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
for name,f in [('A','arial'),('B','arialbd')]:fm.registerFont(TTFont(name,'C:/Windows/Fonts/'+f+'.ttf'))
fm.registerFontFamily('A',normal='A',bold='B')
out='docs/MECHANICAL-REVIEW.pdf'
c=Canvas(out,pagesize=(595,842));c.setTitle('SysEx-SEX • Механическая проверка 3C')
def t(x,y,s,size=10,font='A',col='#1D3544'):
 c.setFillColor(col);c.setFont(font,size);c.drawString(x,842-y,s)
for j,sec in enumerate(Path('docs/MECHANICAL-REVIEW.md').read_text(encoding='utf-8-sig').split('## ')[1:],1):
 title,link,*paras=sec.strip().split('\n\n')
 t(36,37,'SYSEx-SEX    /    DESIGN REVIEW     •     3C',10,'B','#00756D')
 t(495,37,'0%d    /    06'%j,10,'B','#00756D')
 t(36,76,title,21,'B')
 im=Path('docs')/re.search(r'\((.+)\)',link)[1]
 for n in (12,11.5,11,10.5,10):
  ps=[Paragraph(re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s),ParagraphStyle('p',fontName='A',fontSize=n,leading=n*1.28,textColor=HexColor('#162D3E'))) for s in paras]
  h=sum(p.wrap(523,900)[1]+11 for p in ps)
  if h<435:break
 ih=min(348,683-h); assert ih>=215
 c.drawImage(str(im),(595-1.5*ih)/2,842-94-ih,1.5*ih,ih)
 y=842-113-ih
 for p in ps:
  y-=p.height;p.drawOn(c,36,y);y-=11
 print(j,ih,y)
 c.setStrokeColor('#97BEBB');c.line(36,43,559,43)
 t(36,821,'Проверка CAD    /    ESP32-S3-N16R8    /    Предварительные размеры    /    Без экспорта STL',9)
 c.showPage()
c.save()
import pymupdf as f,os
from PIL import Image
o=Image.new('RGB',(840,792),'white')
for j,p in enumerate(f.open(out)):
 a=p.get_pixmap(matrix=f.Matrix(.47,.47)).pil_image();o.paste(a,(280*(j%3),396*(j//3)))
o.save(os.path.join(os.environ['TEMP'],'checkpdf3.jpg'),quality=92)
