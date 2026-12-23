"""Experimento controlado com uma pauta, semínimas em clave de sol e sem acidentes."""
import gzip
from pathlib import Path
from xml.etree import ElementTree as ET


def grupos(indices):
    blocos = []
    for x in indices:
        if not blocos or x > blocos[-1][-1]+1:
            blocos.append([])
        blocos[-1].append(x)
    return blocos


def ler(arquivo):
    with gzip.open(arquivo, 'rb') as f:
        if f.readline().strip() != b'P5':
            raise ValueError("Esperado PGM binário")
        w, h = map(int, f.readline().split())
        if f.readline().strip() != b'255':
            raise ValueError("Profundidade inválida")
        mascara = bytes(int(i < 128) for i in range(256))
        rows = [f.read(w).translate(mascara) for _ in range(h)]
    return reconhecer(rows)


def reconhecer(rows):
    w = len(rows[0])
    linhas = grupos(y for y,r in enumerate(rows) if r.count(1) > w*.65)
    if len(linhas) != 5:
        raise ValueError("A demonstração precisa de uma pauta horizontal.")
    base = sum(linhas[-1])/len(linhas[-1])
    esp = (base - sum(linhas[0])/len(linhas[0]))/4
    ignorar = {y for grupo in linhas for y in grupo}
    ys = [y for y in range(round(base-5*esp),round(base+esp*1.5)) if y not in ignorar]
    # Barras e hastes são estreitas. Buscamos regiões largas com massa de tinta.
    xs = grupos(x for x in range(int(.157*w),int(.94*w))
                if sum(rows[y][x] for y in ys) > esp*.38)
    notas = []
    for grupo in xs:
        if not .62*esp < len(grupo) < 1.8*esp:
            continue
        tinta = {y:rows[y][grupo[0]:grupo[-1]+1].count(1) for y in ys}
        corpo = [(y,m) for y,m in tinta.items() if m > esp*.4]
        if not corpo:
            continue
        centro = sum(y*m for y,m in corpo)/sum(m for y,m in corpo)
        indice = round((base-centro)*2/esp)+1
        if not 0 <= indice < 6:
            raise ValueError("Nota fora da faixa do estudo")
        notas.append("DEFGAB"[indice])
    return notas


def escrever(notas, destino):
    doc = ET.Element("score-partwise",version="4.0")
    sub = ET.SubElement
    sub(sub(sub(doc,"part-list"),"score-part",id="P1"),"part-name").text="Selah"
    part = sub(doc,"part",id="P1")
    for i,nota in enumerate(notas):
        if i%4 == 0:
            m = sub(part,"measure",number=str(i//4+1))
        if not i:
            a = sub(m,"attributes")
            sub(a,"divisions").text="1"
            sub(sub(a,"key"),"fifths").text="0"
            t = sub(a,"time")
            sub(t,"beats").text="4"
            sub(t,"beat-type").text="4"
            c = sub(a,"clef")
            sub(c,"sign").text="G"
            sub(c,"line").text="2"
        n = sub(m,"note")
        p = sub(n,"pitch")
        sub(p,"step").text=nota
        sub(p,"octave").text="4"
        sub(n,"duration").text="1"
        sub(n,"type").text="quarter"
    ET.indent(doc)
    ET.ElementTree(doc).write(destino,encoding="utf-8",xml_declaration=True)

