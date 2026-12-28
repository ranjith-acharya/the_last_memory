"""Rebuilds docs/The_Last_Memory.pdf from the story and script files.

    pip install reportlab
    python docs/tools/build_pdf.py
"""
import sys,re
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor as H
from reportlab.lib.styles import ParagraphStyle as S
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import *
from reportlab.platypus.tableofcontents import TableOfContents
from pathlib import Path
root=str(Path(__file__).resolve().parents[2])
p=root+'/docs/STORY.md'
F='C:/Windows/Fonts/'
for n,f in [('P','pala'),('PB','palab'),('PI','palai'),('PBI','palabi')]: pdfmetrics.registerFont(TTFont(n,F+f+'.ttf'))
pdfmetrics.registerFontFamily('P',normal='P',bold='PB',italic='PI',boldItalic='PBI')
INK,AMB,NIGHT=H('#22252b'),H('#9a5b13'),H('#10151f')
B=S('b',fontName='P',fontSize=11.5,leading=17,textColor=INK,spaceAfter=8)
D=S('d',B,leftIndent=24,firstLineIndent=-12,spaceAfter=7)
Q=S('q',B,fontSize=10.5,leading=15,spaceAfter=2)
QL=S('ql',Q,leftIndent=14,bulletIndent=3)
L=S('l',B,leftIndent=18,bulletIndent=4,spaceAfter=4)
C=S('c',B,fontSize=10,leading=14,spaceAfter=0)
CH=S('ch',C,fontName='PB',textColor=AMB)
H1=S('h1',fontName='PB',fontSize=26,leading=32,textColor=INK,spaceAfter=14)
H2=S('h2',fontName='PB',fontSize=18,leading=23,textColor=AMB,spaceBefore=18,spaceAfter=8,keepWithNext=1)
H3=S('h3',fontName='PB',fontSize=13,leading=18,textColor=INK,spaceBefore=12,spaceAfter=5,keepWithNext=1)
T=S('t',fontName='PB',fontSize=22,leading=28,alignment=1,textColor=INK,spaceBefore=16,spaceAfter=16)
LT=S('lt',B,fontSize=14,leading=20,alignment=1,spaceBefore=6,spaceAfter=12)
W=A4[0]-124
def inl(t):
    t=t.replace('&','&amp;').replace('<','&lt;')
    t=re.sub(r'\*\*\*(.+?)\*\*\*',r'<b><i>\1</i></b>',t)
    t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
    return re.sub(r'\*(.+?)\*',r'<i>\1</i>',t)
class Doc(BaseDocTemplate):
    def afterFlowable(self,f):
        if isinstance(f,Paragraph) and f.style.name in('h1','h2'):
            lv=0 if f.style.name=='h1' else 1
            k='k%d'%id(f); self.canv.bookmarkPage(k); self.canv.addOutlineEntry(f.getPlainText(),k,lv)
            self.notify('TOCEntry',(lv,f.getPlainText(),self.page,k))
def cover(c,d):
    w,h=A4; c.saveState(); c.setFillColor(NIGHT); c.rect(0,0,w,h,stroke=0,fill=1)
    x,y=w/2,h*.62
    for i in range(40):
        c.setFillColor(H('#f0a03c'),alpha=.012); c.circle(x,y,190-i*4.4,stroke=0,fill=1)
    c.setFillAlpha(1); c.setStrokeColor(H('#d9b98a')); c.setLineWidth(2)
    c.arc(x-15,y+38,x+15,y+74,0,180); c.line(x-24,y+44,x+24,y+44); c.line(x-24,y+44,x-15,y+56); c.line(x+24,y+44,x+15,y+56); c.line(x-15,y+56,x+15,y+56)
    c.rect(x-21,y-36,42,80); c.line(x-28,y-36,x+28,y-36); c.line(x-28,y-42,x+28,y-42)
    pth=c.beginPath(); pth.moveTo(x,y+24); pth.curveTo(x+17,y-2,x+11,y-22,x,y-22); pth.curveTo(x-11,y-22,x-17,y-2,x,y+24)
    c.setFillColor(H('#ffc163')); c.drawPath(pth,stroke=0,fill=1)
    c.setFillColor(H('#f3e9da')); c.setFont('PB',38); c.drawCentredString(x,h*.36,'The Last Memory')
    c.setFont('PI',15); c.setFillColor(H('#d9b98a')); c.drawCentredString(x,h*.36-34,'Live and be forgotten, or die and be remembered.')
    c.setFont('P',11); c.drawCentredString(x,70,'The script for the prologue and Chapter 1, followed by the full story'); c.restoreState()
def page(c,d):
    c.setFont('P',9); c.setFillColor(H('#777777')); c.drawString(62,34,'The Last Memory'); c.drawRightString(A4[0]-62,34,str(d.page))
def box(items):
    t=Table([[items]],colWidths=[W]); t.setStyle([('BACKGROUND',(0,0),(-1,-1),H('#f6eedf')),('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),12),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)])
    return [Spacer(1,3),t,Spacer(1,11)]
def conv(path,title,skip=()):
    out=[PageBreak(),Paragraph(title,H1)]; ls=open(path,encoding='utf-8').read().split('\n'); i=0; off=False
    while i<len(ls):
        l=ls[i].rstrip(); i+=1
        if l.startswith('## '): off=l[3:] in skip
        if off or not l or l.startswith('# ') or l.startswith('Status:') : continue
        if l.startswith('### '): out.append(Paragraph(inl(l[4:]),H3))
        elif l.startswith('## '):
            if l.startswith(('## Chapter 1','## What the game')): out.append(PageBreak())
            out.append(Paragraph(inl(l[3:]),H2))
        elif l.startswith('|'):
            rows=[l]
            while i<len(ls) and ls[i].startswith('|'): rows.append(ls[i]); i+=1
            rows=[[c.strip() for c in r.strip('|').split('|')] for r in rows if not r.startswith('|--')]
            n=len(rows[0]); cw=[W*.36,W*.64] if n==2 else [W/n]*n
            t=Table([[Paragraph(inl(c),CH if j==0 else C) for c in r] for j,r in enumerate(rows)],colWidths=cw,repeatRows=1)
            t.setStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.5,H('#d8cbb5')),('LEFTPADDING',(0,0),(0,-1),0),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),7)])
            out+=[t,Spacer(1,12)]
        elif l.startswith('>'):
            q=[l]
            while i<len(ls) and ls[i].startswith('>'): q.append(ls[i]); i+=1
            it=[]
            for x in q:
                x=x[1:].strip()
                it.append(Paragraph(inl(x[2:]),QL,bulletText='•') if x.startswith('- ') else Paragraph(inl(x),Q))
            out+=box(it)
        elif l.startswith('- '): out.append(Paragraph(inl(l[2:]),L,bulletText='•'))
        elif re.match(r'\d+\. ',l): a,b=l.split('. ',1); out.append(Paragraph(inl(b),L,bulletText=a+'.'))
        elif l=='**THE LAST MEMORY**': out.append(Paragraph('THE LAST MEMORY',T))
        elif l.startswith('***'): out.append(Paragraph(inl(l),LT))
        elif re.match(r"\*\*[A-Z][A-Z' ]+( \([^)]*\))?:\*\*",l): out.append(Paragraph(inl(l),D))
        else: out.append(Paragraph(inl(l),B))
    return out
d=Doc(root+'/docs/The_Last_Memory.pdf',pagesize=A4,title='The Last Memory',author='',subject='Story and script')
fr=Frame(62,56,A4[0]-124,A4[1]-116,leftPadding=0,rightPadding=0)
d.addPageTemplates([PageTemplate('cover',[fr],onPage=cover),PageTemplate('body',[fr],onPage=page)])
toc=TableOfContents(); toc.dotsMinLevel=9
toc.levelStyles=[S('a',B,fontName='PB',fontSize=13,spaceBefore=10),S('z',B,leftIndent=16,spaceAfter=1)]
st=[NextPageTemplate('body'),Spacer(1,1),PageBreak(),Paragraph('Contents',S('ct',H1)),toc]
st+=conv(root+'/docs/SCRIPT_PROLOGUE_CH1.md','Part One: The Script')+conv(p,'Part Two: The Full Story')
d.multiBuild(st)
print('Saved docs/The_Last_Memory.pdf')
