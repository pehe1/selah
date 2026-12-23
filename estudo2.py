"""Estudo 02. Cada grupo corresponde a notas unidas por barras ou a um evento."""
COMPASSOS = [
"4E 4G 4A 4B", "2C5 4B 4A", "4G 4R 4A 4F", "2E 2R",
"8EF 8GA 4B 4G", "4A 8BC5 8D5C5 4B", "8AG 4F 8EF 4G", "4A 4G 2E",
"4E 4F# 4G 4A", "4B- 4A 4G 4F", "8EF 8GA 4B 4C5", "2D5 4C5 4R",
"6EFGA 4B 8C5B 4A", "8GF 6EFGA 4G 4E", "4F# 8GA 4B 4R", "1G"]
import re


def grupos(bar):
    for token in bar.split():
        dur = 16 if token[0]=='6' else int(token[0])
        notas = re.findall('[A-GR][#-]?5?',token[1:])
        yield dur,notas


from fractions import Fraction


def eventos(m, div):
    cursor = anterior = Fraction(0)
    notas = []
    for item in m:
        if item.tag == 'attributes':
            div = int(item.findtext('divisions', str(div)))
        if item.tag not in ('note', 'backup', 'forward'):
            continue
        dur = Fraction(int(item.findtext('duration', '0')), div)
        if item.tag != 'note':
            cursor += dur if item.tag == 'forward' else -dur
            continue
        if item.find('chord') is None:
            anterior = cursor
            cursor += dur
        pitch = item.find('pitch')
        nome = 'R' if item.find('rest') is not None else '?'
        if pitch is not None:
            alt = Fraction(pitch.findtext('alter','0'))
            oit = pitch.findtext('octave')
            nome = pitch.findtext('step') + {0:'',1:'#',-1:'-'}.get(alt,'?') + ('' if oit=='4' else oit)
        notas.append((nome, dur, anterior, item.findtext('voice','1')))
    return notas, div


def comparar2(doc):
    barras = doc.findall('part/measure')
    hits = total = extras = certos = 0
    div = 1
    for i,bar in enumerate(COMPASSOS):
        esperado = []
        inicio = Fraction(0)
        for d,ns in grupos(bar):
            for n in ns:
                esperado.append((n, Fraction(4,d), inicio, '1'))
                inicio += Fraction(4,d)
        obtido = []
        if i < len(barras):
            obtido, div = eventos(barras[i], div)
        hits += sum(x==y for x,y in zip(esperado,obtido))
        total += len(esperado)
        extras += max(0,len(obtido)-len(esperado))
        if esperado==obtido:
            certos += 1
        else:
            print('Conferir compasso',i+1,'| Início e duração em semínimas, contando do zero.')
            for j,(a,b) in enumerate(zip(esperado,obtido),1):
                if a!=b:
                    print(f'  Evento {j}: esperado {a[0]} início {a[2]} duração {a[1]} voz {a[3]} | lido {b[0]} início {b[2]} duração {b[1]} voz {b[3]}')
            if len(esperado)!=len(obtido):
                print('  Eventos esperados:',len(esperado),'| lidos:',len(obtido))
    extras += sum(len(m.findall('note')) for m in barras[len(COMPASSOS):])
    print(f'Estudo 02 | Compassos exatos: {certos}/16 | Eventos corretos: {hits}/{total} | Extras: {extras}')
    print('Comparação de altura ou pausa, duração, início e voz. Revise dinâmica, articulações e ligaduras no MuseScore.')
    return certos==16 and len(barras)==16 and len(doc.findall('part'))==1
