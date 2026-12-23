from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
import zipfile
import selah


class Teste(TestCase):
    def test_leitura(self):
        self.assertEqual(''.join(selah.ler(selah.EX/'estudo.pgm.gz')), 'EFGAGFEDFGABAGFE')

    def test_pauta_ausente(self):
        from leitor import reconhecer
        with self.assertRaises(ValueError):
            reconhecer([bytes(100)]*50)

    def test_lote_simulado(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            entrada = base/'entrada'
            entrada.mkdir()
            for nome in ['parte 01.pdf','cópia.pdf']:
                (entrada/nome).write_bytes((selah.EX/'estudo.pdf').read_bytes())

            def exportar(cmd, **kw):
                pasta = Path(cmd[cmd.index('-output')+1])
                with zipfile.ZipFile(pasta/'parte.mxl','w') as z:
                    z.writestr('META-INF/container.xml','<container><rootfiles><rootfile full-path="part.xml"/></rootfiles></container>')
                    z.write(selah.EX/'estudo.musicxml','part.xml')

            with mock.patch.multiple(selah,DADOS=base,ENTRADA=entrada), mock.patch.object(selah,'audiveris',return_value='simulado'), mock.patch.object(selah.subprocess,'run',side_effect=exportar) as run:
                selah.lote()
                self.assertEqual(run.call_count,1)
                self.assertTrue(selah.comparar(next(base.rglob('*.mxl'))))
                self.assertEqual(len(list(entrada.iterdir())),2)

    def test_sem_saida(self):
        with TemporaryDirectory() as tmp, mock.patch.object(selah,'DADOS',Path(tmp)), mock.patch.object(selah.subprocess,'run'):
            with self.assertRaises(ValueError):
                selah.processar(selah.EX/'estudo.pdf','simulado')
            self.assertFalse(list(Path(tmp).rglob('concluido.txt')))


class EstudoDois(TestCase):
    def test_voz_e_tempo(self):
        import estudo2
        from contextlib import redirect_stdout
        from io import StringIO
        from xml.etree import ElementTree as ET
        d = selah.ler_xml(selah.EX/'Selah-Estudo-02-revisado.musicxml')
        m = d.findall('part/measure')[12]
        with redirect_stdout(StringIO()):
            self.assertTrue(estudo2.comparar2(d))
            for n in m.findall('note')[4:]:
                n.find('voice').text='2'
            self.assertFalse(estudo2.comparar2(d))
            for n in m.findall('note'):
                n.find('voice').text='1'
            pos = list(m).index(m.findall('note')[4])
            m.insert(pos, ET.fromstring('<backup><duration>4</duration></backup>'))
            m.insert(pos+1, ET.fromstring('<forward><duration>3</duration></forward>'))
            self.assertFalse(estudo2.comparar2(d))
