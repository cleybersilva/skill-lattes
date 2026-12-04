"""Prepara o primeiro uso da skill localmente, sem alterar arquivos pessoais."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import uuid
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def run(command: list[str]) -> None:
    subprocess.run(command, cwd=ROOT, check=True)


def prepare_workspace(root: Path) -> Path:
    """Cria uma cópia do modelo somente quando ainda não há planilha de trabalho."""
    work = root / 'Meu-Lattes'
    work.mkdir(exist_ok=True)
    (work / 'comprovantes').mkdir(exist_ok=True)
    workbook = work / 'Minhas-atividades.xlsx'
    if not workbook.exists():
        # O modo exclusivo também preserva uma cópia criada por outro processo.
        with workbook.open('xb') as destination:
            with (root / 'examples/Planilha-Padrao-Zerada-Lattes.xlsx').open('rb') as source:
                shutil.copyfileobj(source, destination)
    return workbook


def install(root: Path, browser: bool = False) -> None:
    for relative in ('lattes-atualizar/SKILL.md', 'examples/Planilha-Padrao-Zerada-Lattes.xlsx'):
        if not (root / relative).is_file():
            raise ValueError('Extraia o ZIP completo do projeto antes de instalar.')
    if sys.version_info < (3, 10):
        raise ValueError('Instale Python 3.10 ou superior e execute novamente.')
    environment = root / '.venv'
    python = environment / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    if not environment.exists():
        print('1/3 Preparando o ambiente Python...', flush=True)
        run([sys.executable, '-m', 'venv', str(environment)])
    if not python.is_file():
        raise ValueError('A .venv está incompleta ou veio de outro sistema. Renomeie-a como backup e tente novamente.')
    run([str(python), '-c', 'import sys; assert sys.version_info >= (3, 10), "Python 3.10 ou superior necessário"'])
    print('2/3 Instalando e conferindo as dependências...', flush=True)
    run([str(python), '-m', 'pip', 'install', 'openpyxl==3.1.5', 'defusedxml==0.7.1'])
    if browser:
        run([str(python), '-m', 'pip', 'install', 'playwright==1.60.0'])
        run([str(python), '-m', 'playwright', 'install', 'chromium'])
    run([str(python), '-m', 'pip', 'check'])
    print('3/3 Testando a leitura e preparando sua planilha...', flush=True)
    work = root / '.work'
    work.mkdir(exist_ok=True)
    output = work / f'inventario-instalacao-{uuid.uuid4().hex}.json'
    run([str(python), str(root / 'lattes-atualizar/scripts/inspect_xlsx.py'),
         str(root / 'examples/Planilha-Padrao-Zerada-Lattes.xlsx'), '--output', str(output)])
    inventory = json.loads(output.read_text(encoding='utf-8'))
    if not inventory.get('sheets'):
        raise ValueError('O teste não encontrou abas na planilha modelo.')
    workbook = prepare_workspace(root)
    print('\nINSTALAÇÃO CONCLUÍDA')
    print(f'Abra esta pasta no assistente: {root}')
    print(f'Sua planilha (preservada se já existia): {workbook}')
    print('Agora envie a mensagem do passo 3 do README ao assistente.')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--navegador', action='store_true', help='Também instala Playwright e Chromium (opcional).')
    args = parser.parse_args()
    try:
        install(ROOT, browser=args.navegador)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f'\nInstalação não concluída: {error}', file=sys.stderr)
        print('Confira a mensagem acima e docs/instalacao-detalhada.md. Corrija o problema e execute novamente.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
