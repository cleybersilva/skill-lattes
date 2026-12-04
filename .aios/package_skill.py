"""Empacota somente fontes e referências da skill, sem dados de atendimento."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


root = Path(__file__).resolve().parents[1]
source = root / 'lattes-atualizar'
output = root / '.work' / 'build' / 'lattes-atualizar.zip'
output.parent.mkdir(parents=True, exist_ok=True)
files = sorted(path for path in source.rglob('*')
               if path.is_file() and path.suffix in {'.md', '.py', '.yaml', '.yml', '.json'}
               and '__pycache__' not in path.parts)
if not (source / 'SKILL.md').is_file() or not files:
    raise SystemExit('Pacote incompleto: SKILL.md ausente.')
with ZipFile(output, 'w', ZIP_DEFLATED) as archive:
    for path in files:
        archive.write(path, path.relative_to(root).as_posix())
with ZipFile(output) as archive:
    if archive.testzip() is not None:
        raise SystemExit('ZIP inválido.')
    if 'lattes-atualizar/SKILL.md' not in archive.namelist():
        raise SystemExit('SKILL.md ausente no pacote.')
print(f'Pacote validado: {output} ({len(files)} arquivos)')
