"""Testa o instalador real em uma cópia temporária, incluindo uma segunda execução."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


root = Path(__file__).resolve().parents[1]
work = root / '.work'
work.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(prefix='instalacao com espacos ', dir=work) as directory:
    project = Path(directory)
    shutil.copy2(root / 'instalar.py', project / 'instalar.py')
    shutil.copytree(root / 'lattes-atualizar', project / 'lattes-atualizar',
                    ignore=shutil.ignore_patterns('__pycache__'))
    (project / 'examples').mkdir()
    model = project / 'examples/Planilha-Padrao-Zerada-Lattes.xlsx'
    shutil.copy2(root / 'examples' / model.name, model)
    original = model.read_bytes()
    for attempt in (1, 2):
        result = subprocess.run(
            [sys.executable, str(project / 'instalar.py')], cwd=project.parent,
            env={**os.environ, 'PYTHONIOENCODING': 'utf-8'},
            capture_output=True, text=True, encoding='utf-8', check=True,
        )
        if 'INSTALAÇÃO CONCLUÍDA' not in result.stdout:
            raise SystemExit('O instalador não confirmou a conclusão.')
        workbook = project / 'Meu-Lattes/Minhas-atividades.xlsx'
        if attempt == 1:
            if workbook.read_bytes() != original:
                raise SystemExit('Cópia inicial diferente do modelo.')
            workbook.write_bytes(b'atividades preenchidas pelo professor')
        elif workbook.read_bytes() != b'atividades preenchidas pelo professor':
            raise SystemExit('A reinstalação alterou a planilha do usuário.')
        if model.read_bytes() != original:
            raise SystemExit('O modelo original foi alterado.')
        print(f'Instalação {attempt} validada.', flush=True)
    if len(list((project / '.work').glob('inventario-instalacao-*.json'))) != 2:
        raise SystemExit('Os inventários das duas execuções não foram preservados.')
print('Instalador validado com caminhos com espaços, fora da pasta atual e sem sobrescrever dados.')
