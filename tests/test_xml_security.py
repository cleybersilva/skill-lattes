"""Regressões para entidades XML em arquivos recebidos de terceiros."""
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from defusedxml.common import EntitiesForbidden


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'lattes-atualizar/scripts'
PAYLOADS = (
    '<!DOCTYPE root [<!ENTITY a "texto"><!ENTITY b "&a;&a;">]><root>&b;</root>',
    '<!DOCTYPE root [<!ENTITY a SYSTEM "file:///arquivo-inexistente">]><root>&a;</root>',
    '<!DOCTYPE root [<!ENTITY a SYSTEM "https://example.invalid/entity">]><root>&a;</root>',
)


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class XMLSecurityTests(unittest.TestCase):
    def test_lattes_rejects_entities_in_xml_and_zip(self):
        reader = load('inspect_lattes_xml')
        with tempfile.TemporaryDirectory() as directory:
            for payload in PAYLOADS:
                for encoding in ('utf-8', 'utf-16'):
                    for suffix in ('.xml', '.zip'):
                        with self.subTest(payload=payload, encoding=encoding, suffix=suffix):
                            source = Path(directory) / f'curriculo{suffix}'
                            content = payload.encode(encoding)
                            if suffix == '.zip':
                                with ZipFile(source, 'w') as archive:
                                    archive.writestr('curriculo.xml', content)
                            else:
                                source.write_bytes(content)
                            original = source.read_bytes()
                            with self.assertRaises(EntitiesForbidden):
                                reader.inspect(source)
                            self.assertEqual(source.read_bytes(), original)

    def test_xlsx_rejects_entities_in_each_parsed_part(self):
        reader = load('inspect_xlsx')
        ns = reader.NS['s']
        parts = {
            'xl/sharedStrings.xml': f'<sst xmlns="{ns}"/>',
            'xl/_rels/workbook.xml.rels': '<Relationships><Relationship Id="r1" Target="worksheets/sheet1.xml"/></Relationships>',
            'xl/workbook.xml': f'<workbook xmlns="{ns}" xmlns:r="{reader.REL}"><sheets><sheet name="Teste" r:id="r1"/></sheets></workbook>',
            'xl/worksheets/sheet1.xml': f'<worksheet xmlns="{ns}"><sheetData/></worksheet>',
            'xl/worksheets/_rels/sheet1.xml.rels': '<Relationships/>',
        }
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'input.xlsx'
            for target in parts:
                for payload in PAYLOADS:
                    for encoding in ('utf-8', 'utf-16'):
                        with self.subTest(target=target, payload=payload, encoding=encoding):
                            with ZipFile(source, 'w') as archive:
                                for name, content in parts.items():
                                    archive.writestr(name, (payload if name == target else content).encode(encoding))
                            original = source.read_bytes()
                            with self.assertRaises(EntitiesForbidden):
                                reader.inspect(source)
                            self.assertEqual(source.read_bytes(), original)

    def test_valid_lattes_with_doctype_and_accents_in_xml_and_zip(self):
        reader = load('inspect_lattes_xml')
        content = ('<!DOCTYPE CURRICULO-VITAE SYSTEM "https://example.invalid/lattes.dtd">'
                   '<CURRICULO-VITAE><DADOS-GERAIS NOME-COMPLETO="Pessoa fictícia"/>'
                   '<ARTIGO-PUBLICADO TITULO="Educação &amp; ciência"/></CURRICULO-VITAE>')
        with tempfile.TemporaryDirectory() as directory:
            for suffix in ('.xml', '.zip'):
                source = Path(directory) / f'curriculo{suffix}'
                if suffix == '.zip':
                    with ZipFile(source, 'w') as archive:
                        archive.writestr('curriculo.xml', content.encode('utf-8'))
                else:
                    source.write_text(content, encoding='utf-8')
                result = reader.inspect(source)
                self.assertEqual(result['identity']['NOME-COMPLETO'], 'Pessoa fictícia')
                self.assertEqual(result['productions'][0]['data']['TITULO'], 'Educação & ciência')

    def test_cli_rejects_malicious_input_without_creating_output(self):
        with tempfile.TemporaryDirectory() as directory:
            for script, suffix in (('inspect_lattes_xml', '.xml'), ('inspect_xlsx', '.xlsx')):
                with self.subTest(script=script):
                    source = Path(directory) / f'input{suffix}'
                    output = Path(directory) / f'{script}.json'
                    if suffix == '.xlsx':
                        with ZipFile(source, 'w') as archive:
                            archive.writestr('xl/sharedStrings.xml', PAYLOADS[0])
                    else:
                        source.write_text(PAYLOADS[0], encoding='utf-8')
                    result = subprocess.run([
                        sys.executable, str(SCRIPTS / f'{script}.py'), str(source), '--output', str(output),
                    ], capture_output=True, text=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn('EntitiesForbidden', result.stderr)
                    self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
