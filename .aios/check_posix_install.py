"""Executa o roteiro Linux/macOS do guia detalhado em uma pasta temporária isolada."""
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


root = Path(__file__).resolve().parents[1]
blocks = re.findall(r'```bash\n(.*?)```', (root / 'docs/instalacao-detalhada.md').read_text(encoding='utf-8'), re.S)
steps = {}
for block in blocks:
    match = re.match(r'# lattes-check: (\w+)\n', block)
    if match:
        if match[1] in steps:
            raise SystemExit(f'Etapa duplicada: {match[1]}')
        steps[match[1]] = block
if set(steps) != {'environment', 'install', 'read', 'prepare', 'browser'}:
    raise SystemExit('Etapas verificáveis do guia detalhado ausentes ou inesperadas.')

with tempfile.TemporaryDirectory(prefix='lattes install ') as directory:
    workspace = Path(directory)
    shutil.copytree(root / 'lattes-atualizar', workspace / 'lattes-atualizar',
                    ignore=shutil.ignore_patterns('__pycache__'))
    (workspace / 'examples').mkdir()
    model = workspace / 'examples/Planilha-Padrao-Zerada-Lattes.xlsx'
    shutil.copy2(root / 'examples' / model.name, model)
    original_hash = hashlib.sha256(model.read_bytes()).hexdigest()
    # Substitui apenas o destino documentado, sem alterar HOME nem skills pessoais.
    installed = workspace / 'skills pessoais/lattes-atualizar'
    for name in ('environment', 'install', 'install', 'read', 'read', 'prepare', 'browser'):
        script = workspace / f'{name}.sh'
        script.write_text(steps[name].replace('$HOME/.codex/skills/lattes-atualizar',
                                             str(installed)), encoding='utf-8')
        print(f'Validando etapa do guia detalhado: {name}', flush=True)
        subprocess.run(['bash', '-e', str(script)], cwd=workspace, check=True)
    if (installed / 'lattes-atualizar').exists():
        raise SystemExit('A repetição da instalação criou pasta duplicada.')
    for path in (workspace / 'lattes-atualizar').rglob('*'):
        if path.is_file():
            copy = installed / path.relative_to(workspace / 'lattes-atualizar')
            if copy.read_bytes() != path.read_bytes():
                raise SystemExit(f'Cópia diferente da origem: {path.name}')
    inventories = list((workspace / '.work').glob('inventario-teste-*.json'))
    if len(inventories) != 2:
        raise SystemExit('O teste repetido não preservou dois inventários.')
    for inventory in inventories:
        data = json.loads(inventory.read_text(encoding='utf-8'))
        if len(data['sheets']) != 3 or data['sha256'] != original_hash:
            raise SystemExit('Inventário divergente do modelo.')
    copies = list((workspace / '.work').glob('atendimento-*/Minhas-atividades.xlsx'))
    if len(copies) != 1 or copies[0].read_bytes() != model.read_bytes():
        raise SystemExit('Cópia de atendimento divergente do modelo.')
    if not (copies[0].parent / 'comprovantes').is_dir():
        raise SystemExit('Pasta de comprovantes ausente.')
    if hashlib.sha256(model.read_bytes()).hexdigest() != original_hash:
        raise SystemExit('O modelo original foi alterado.')
print('Roteiro Linux/macOS validado, incluindo caminhos com espaços e Chromium local.')
