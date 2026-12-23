"""Gera o material de teste. Dependências opcionais: reportlab, pypdfium2."""
from reportlab.pdfgen.canvas import Canvas
import gzip
import pypdfium2 as pdf
from xml.etree import ElementTree as ET
from pathlib import Path

root = Path(__file__).parent / "exemplo"
c = Canvas(str(root/"estudo.pdf"), pagesize=(595,842))
c.setTitle("Selah | Estudo 01")
c.setFont("Helvetica-Bold",13)
c.drawString(45,785,"S E L A H    /    ESTUDO 01")
c.setFont("Helvetica",10)
c.drawRightString(550,785,"Clarinete    /    Notas escritas")
c.setLineWidth(.65)
for j in range(5):
    c.line(45,680+j*6,550,680+j*6)
for x in [45,205,320,435,547,550]:
    c.line(x,680,x,704)
c.setLineWidth(1.35)
c.line(550,680,550,704)
p=c.beginPath()
p.moveTo(62,682)
for curve in [(54,686,63,696,67,688),(71,678,53,676,54,688),
              (54,696,70,702,62,713),(56,706,66,680,64,674),(63,669,56,671,59,675)]:
    p.curveTo(*curve)
c.drawPath(p)
c.circle(59,674,1.5,stroke=0,fill=1)
c.setFont("Times-Bold",16)
for y in [681,693]:
    c.drawString(76,y,"4")
for j,step in enumerate(ET.parse(root/"estudo.musicxml").findall(".//pitch/step")):
    x=104+115*(j//4)+27*(j%4)
    y=680+3*"EFGAB".index(step.text) if step.text!="D" else 677
    c.saveState()
    c.translate(x,y)
    c.rotate(20)
    c.ellipse(-4,-2.65,4,2.65,stroke=0,fill=1)
    c.restoreState()
    c.setLineWidth(.78)
    d=1 if y<692 else -1
    c.line(x+d*3.4,y+d,x+d*3.4,y+d*21)
c.setFont("Helvetica",9)
c.drawString(45,605,"4 compassos     /     16 semínimas     /     Clave de sol     /     Sem acidentes")
c.setFont("Helvetica",10)
c.drawString(45,560,"Imprima em A4 no tamanho real. Alinhe o papel no vidro e digitalize a 300 dpi.")
c.drawString(45,544,"Confira no MuseScore a altura de cada nota e a duração de cada compasso.")
c.showPage()
c.save()
page=pdf.PdfDocument(str(root/"estudo.pdf"))[0]
bitmap=page.render(scale=300/72,grayscale=True)
assert bitmap.stride==bitmap.width
(root/"estudo.pgm.gz").write_bytes(gzip.compress(f"P5\n{bitmap.width} {bitmap.height}\n255\n".encode()+bytes(bitmap.buffer),mtime=0))

