"""Typeset the four-section guide with ReportLab and Windows Arial fonts."""
from pathlib import Path
import re
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor as color
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

for name,fn in (("A","arial"),("B","arialbd")):
    pdfmetrics.registerFont(TTFont(name,"C:/Windows/Fonts/"+fn+".ttf"))
pdfmetrics.registerFontFamily("A",normal="A",bold="B")
W,H = A4
L = 43
width = W-2*L
navy,teal,ink = "#102D47","#00746C","#243C50"
source = Path("PROJECT_REPORT.md").read_text(encoding="utf-8-sig").split("\n## ")
title,authors = source[0].strip().split("\n\n")
pdf = Canvas("PROJECT_REPORT.pdf",pagesize=A4)
pdf.setTitle(title[2:])
pdf.setAuthor(authors.split("|")[0].strip())


def line(x,y,s,font="A",size=10,c=ink,right=False):
    pdf.setFillColor(color(c))
    pdf.setFont(font,size)
    (pdf.drawRightString if right else pdf.drawString)(x,y,s)


def box(y,h,c):
    pdf.setFillColor(color(c))
    pdf.rect(L,y,width,h,fill=1,stroke=0)


def body(page,section,size,draw):
    heading,*blocks = section.split("\n\n")
    y = H-68
    if page==1:
        if draw:
            line(L,y-21,title[2:],"B",21,navy)
            line(L,y-43,authors,"A",10,teal)
        y -= 65
    if draw:
        line(L,y-19,heading,"B",18 if page==1 else 22,navy)
    y -= 39
    for block in blocks:
        block = block.strip()
        if block.startswith("### "):
            if draw:
                line(L,y-13,block[4:],"B",11.6,teal)
            y -= 22
        elif block.startswith("|"):
            for i,row in enumerate(block.splitlines()):
                if i==1:
                    continue
                cells = [v.strip() for v in row.strip("|").split("|")]
                first = width*(.39 if len(cells)==5 else .48)
                y -= 23
                if draw:
                    box(y,23,navy if i==0 else ("#E9F4F3" if i%2==0 else "#F4F7FA"))
                    for j,v in enumerate(cells):
                        x = L+first+j*(width-first)/(len(cells)-1)-9 if j else L+9
                        line(x,y+7,v,"A" if i and j else "B",9.6,ink if i else "#FFFFFF",bool(j))
            y -= 12
        elif block.startswith("~~~"):
            lines = block.splitlines()[1:-1]
            if draw:
                box(y-53,53,"#E9F4F3")
                for i,v in enumerate(lines):
                    line(L+8,y-15-i*14,v,"Courier-Bold",9)
            y -= 64
        else:
            s = re.sub(r"\*\*(.*?)\*\*",r"<b>\1</b>",block)
            p = Paragraph(s,ParagraphStyle("p",fontName="A",fontSize=size,leading=size*1.38,textColor=color(ink)))
            y -= p.wrap(width,H)[1]
            if draw:
                p.drawOn(pdf,L,y)
            y -= 11
    return y


for page,section in enumerate(source[1:],1):
    line(L,H-37,"ORBITAL DEBRIS     /     RESEARCH REVIEW","B",9,teal)
    line(W-L,H-37,"BTECH     •     S25","B",9,navy,True)
    box(H-49,1.6,teal)
    size = 12.1
    while body(page,section,size,False)<54:
        size -= .1
    assert size>9
    print(page,round(size,1),round(body(page,section,size,True)))
    box(43,1,"#BBCDD2")
    line(L,26,"AYUSH SINGH    /    SARVADNYA KULKARNI","B",8,navy)
    line(W-L,26,f"{page:02}    /    04","B",9,teal,True)
    pdf.showPage()
pdf.save()
