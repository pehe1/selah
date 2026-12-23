"""Selah • triagem e reconhecimento de partituras no Windows."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime
from xml.etree import ElementTree as ET
import zipfile
from leitor import ler, escrever

BASE = Path(__file__).resolve().parent
EX = BASE / 'exemplo'
DADOS = Path(os.environ.get('SELAH_DADOS', BASE/'acervo')).resolve()
ENTRADA = DADOS/'entrada'
FORMATOS = {'.pdf','.png','.jpg','.jpeg','.tif','.tiff'}


def audiveris():
    candidatos = [os.getenv('AUDIVERIS_EXE'), shutil.which('Audiveris.exe')]
    for raiz in ('ProgramFiles','LOCALAPPDATA'):
        pasta = Path(os.getenv(raiz, 'C:/Program Files'))
        for local in (pasta, pasta/'Programs'):
            candidatos.extend(local.glob('Audiveris*/Audiveris.exe'))
    for path in candidatos:
        if path and Path(path).is_file():
            return Path(path).resolve()
    raise FileNotFoundError('Instale o Audiveris ou configure AUDIVERIS_EXE. Veja README.md.')


def ler_xml(path):
    if path.suffix.lower() == '.mxl':
        with zipfile.ZipFile(path) as z:
            item = ET.fromstring(z.read('META-INF/container.xml')).find('.//{*}rootfile')
            if item is None:
                raise ValueError('MXL sem partitura principal')
            doc = ET.fromstring(z.read(item.attrib['full-path']))
    else:
        doc = ET.parse(path).getroot()
    if doc.tag != 'score-partwise' or not doc.findall('./part/measure/note/pitch'):
        raise ValueError('Não encontrei notas com altura no MusicXML. Revise a fonte.')
    return doc


def comparar(path):
    def sequencia(doc):
        return [(p.findtext('step'),float(p.findtext('alter','0')),p.findtext('octave'))
                for p in doc.findall('./part/measure/note/pitch')]
    ref = sequencia(ler_xml(EX/'estudo.musicxml'))
    notas = sequencia(ler_xml(path))
    acertos = sum(a==b for a,b in zip(ref,notas))
    print(f'{len(notas)} notas lidas. Alturas na posição correta: {acertos}/{len(ref)}.')
    print(' '.join(n[0]+n[2] for n in notas))
    print('Confira ritmo, pausas e compassos manualmente. Notas extras deslocam a comparação.')
    return notas == ref


def demo():
    notas = ler(EX/'estudo.pgm.gz')
    if len(notas)!=16:
        raise ValueError(f'Esperadas 16 notas, obtidas {len(notas)}')
    pasta = DADOS/'demonstracao'
    pasta.mkdir(parents=True,exist_ok=True)
    dest = pasta/'leitura.musicxml'
    escrever(notas,dest)
    if not comparar(dest):
        raise ValueError('Leitura diferente do gabarito.')
    print('Resultado para abrir no MuseScore:',dest)


def processar(fonte, motor):
    fonte = fonte.resolve(strict=True)
    if fonte.suffix.lower() not in FORMATOS or not fonte.is_file():
        raise ValueError('Selecione um PDF, PNG, JPEG ou TIFF.')
    digest = hashlib.sha256(fonte.read_bytes()).hexdigest()
    raiz = DADOS/'revisao'/digest
    pasta = raiz/datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    pasta.mkdir(parents=True)
    copia = pasta/('original'+fonte.suffix.lower())
    shutil.copyfile(fonte,copia)
    if hashlib.sha256(copia.read_bytes()).hexdigest()!=digest:
        raise ValueError('Arquivo alterado durante a cópia. Aguarde a conclusão do salvamento.')
    (pasta/'origem.txt').write_text(f'{fonte.name}\n{digest}\n',encoding='utf8')
    print('Pasta de revisão:',pasta,flush=True)
    with (pasta/'audiveris.log').open('wb') as log:
        subprocess.run([str(motor),'-batch','-export','-output',
                        str(pasta),'--',str(copia)],stdout=log,stderr=subprocess.STDOUT,
                       check=True,timeout=1800)
    arquivos = [p for p in pasta.rglob('*') if p.suffix.lower() in ('.mxl','.musicxml','.xml')]
    if not arquivos:
        raise ValueError('Sem MusicXML. Confira audiveris.log e a imagem original.')
    for p in arquivos:
        ler_xml(p)
        print('Abrir no MuseScore para revisão:',p)
    (pasta/'concluido.txt').write_text('Exportado. Revisão musical pendente.',encoding='utf8')
    return arquivos


def lote():
    arquivos = sorted(p for p in ENTRADA.iterdir() if p.is_file() and p.suffix.lower() in FORMATOS)
    if not arquivos:
        print('Salve uma parte por arquivo em',ENTRADA)
        return
    motor = audiveris()
    erros = 0
    for p in arquivos:
        try:
            chave = hashlib.sha256(p.read_bytes()).hexdigest()
            if any((DADOS/'revisao'/chave).glob('*/concluido.txt')):
                print('Já convertido:',p.name)
                continue
            print(p.name)
            processar(p,motor)
        except Exception as e:
            print('Falha em',p.name,e)
            erros += 1
    if erros:
        raise RuntimeError(f'{erros} arquivo(s) pendente(s).')


def main():
    ENTRADA.mkdir(parents=True,exist_ok=True)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('acao',nargs='?',choices=['demo','teste','lote','arquivo','pasta','pdf','diagnostico','estudo2','pdf2'])
    parser.add_argument('arquivo',nargs='?',type=Path)
    args = parser.parse_args()
    acao = args.acao
    if not acao:
        print('SELAH  |  Digitalização e OMR\n1  Teste local de 16 notas\n2  Abrir PDF para imprimir\n3  Abrir pasta de entrada\n4  Converter pasta com Audiveris\n5  Testar PDF original com Audiveris\n6  Comparar digitalização do estudo\n7  Verificar instalação\n8  Comparar digitalização do Estudo 02\n9  Abrir Estudo 02 para impressão')
        acao = dict(zip('123456789',['demo','pdf','pasta','lote','teste','arquivo','diagnostico','estudo2','pdf2'])).get(input('Escolha: '))
        if not acao:
            return
    if acao == 'demo':
        demo()
    elif acao in ('pasta','pdf'):
        os.startfile(ENTRADA if acao=='pasta' else EX/'estudo.pdf')
    elif acao == 'pdf2':
        os.startfile(EX/'Selah-Estudo-02.pdf')
    elif acao == 'diagnostico':
        print('Entrada:',ENTRADA)
        print('Audiveris:',audiveris())
    elif acao == 'lote':
        lote()
    else:
        path = EX/'estudo.pdf' if acao=='teste' else args.arquivo
        if not path:
            from tkinter.filedialog import askopenfilename
            escolha = askopenfilename(initialdir=ENTRADA,title='Selecione o estudo digitalizado')
            if not escolha:
                return
            path = Path(escolha)
        for xml in processar(path,audiveris()):
            if acao=='estudo2':
                from estudo2 import comparar2
                comparar2(ler_xml(xml))
            else:
                comparar(xml)


if __name__=='__main__':
    try:
        main()
    except Exception as e:
        print('Não foi possível concluir:',e,file=sys.stderr)
        sys.exit(1)

